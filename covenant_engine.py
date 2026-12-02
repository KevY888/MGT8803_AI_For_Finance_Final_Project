"""
Deterministic covenant computation engine (midpoint prototype).

Pulls quarterly financials from SEC XBRL (companyfacts API), builds LTM EBITDA
and net debt, computes Total Net Leverage, tests it against a covenant threshold,
and records the provenance (XBRL tag, form, filing date) of every input.

No LLM is used here on purpose: covenant arithmetic must be reproducible.
"""
import json
import time
from datetime import date
from pathlib import Path

import pandas as pd
import requests

HERE = Path(__file__).parent
DATA = HERE / "data"
UA = {"User-Agent": "MGT8803 course project research-bot@example.com"}

# Tag fallbacks: first tag found with data wins (documented in provenance).
TAGS = {
    "operating_income": ["OperatingIncomeLoss"],
    "d_and_a": ["DepreciationDepletionAndAmortization", "DepreciationAndAmortization",
                "DepreciationAmortizationAndAccretionNet"],
    "interest_expense": ["InterestExpense", "InterestExpenseNonoperating", "InterestExpenseDebt"],
    "debt_total": ["LongTermDebt", "DebtLongtermAndShorttermCombinedAmount"],
    "debt_noncurrent": ["LongTermDebtNoncurrent"],
    "debt_current": ["LongTermDebtCurrent"],
    "short_term_borrowings": ["ShortTermBorrowings", "CommercialPaper"],
    "cash": ["CashAndCashEquivalentsAtCarryingValue"],
}

# ---- Covenant definition (ASSUMED, typical for BB-rated corporate loans) ----
COVENANT = {
    "name": "Maximum Total Net Leverage Ratio",
    "formula": "(Total Debt - Unrestricted Cash) / LTM EBITDA",
    "max_ratio": 4.50,
    "watch_buffer": 0.50,  # within 0.50x of the limit -> "Close to limit"
}


def fetch_companyfacts(cik: int) -> dict:
    DATA.mkdir(exist_ok=True)
    path = DATA / f"companyfacts_{cik}.json"
    if not path.exists():
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
        r = requests.get(url, headers=UA, timeout=30)
        r.raise_for_status()
        path.write_text(r.text)
        time.sleep(0.2)  # SEC fair-access
    return json.loads(path.read_text())


def _facts(cf: dict, tag: str) -> list:
    node = cf["facts"].get("us-gaap", {}).get(tag)
    if not node:
        return []
    return node["units"].get("USD", [])


def _days(s, e):
    return (date.fromisoformat(e) - date.fromisoformat(s)).days


def duration_for_tag(cf: dict, tag: str) -> tuple[pd.Series, dict]:
    """Standalone quarterly values for one XBRL tag; Q4 derived as FY - Q1..Q3."""
    rows = [f for f in _facts(cf, tag) if f.get("form") in ("10-Q", "10-K") and "start" in f]
    if not rows:
        return pd.Series(dtype=float), {}
    # latest filing wins for restated periods
    best = {}
    for f in sorted(rows, key=lambda x: x["filed"]):
        best[(f["start"], f["end"])] = f
    q, prov = {}, {}
    for (s, e), f in best.items():
        if 80 <= _days(s, e) <= 100:
            q[e] = f["val"]
            prov[e] = f"{tag} | {f['form']} filed {f['filed']} (reported 3M)"
    # Cash-flow items (e.g. D&A) are year-to-date in 10-Qs: difference
    # consecutive cumulative values that share the same fiscal-year start.
    by_start = {}
    for (s, e), f in best.items():
        by_start.setdefault(s, []).append((e, f))
    for s, items in by_start.items():
        items.sort()
        for (e0, f0), (e1, f1) in zip(items, items[1:]):
            if 80 <= _days(e0, e1) <= 100 and e1 not in q:
                q[e1] = f1["val"] - f0["val"]
                prov[e1] = f"{tag} | {f1['form']} filed {f1['filed']} YTD minus prior YTD (derived)"
    return pd.Series(q, dtype=float).sort_index(), prov


def duration_series(cf: dict, field: str) -> tuple[pd.Series, dict]:
    """First configured tag with at least eight usable quarters."""
    for tag in TAGS[field]:
        q, prov = duration_for_tag(cf, tag)
        if len(q) >= 8:
            return q, prov
    return pd.Series(dtype=float), {}


# Non-cash / non-recurring add-backs commonly permitted in covenant EBITDA
# definitions (ASSUMED; a real agreement's definition must be confirmed by an analyst).
ADDBACKS = {
    "impairments": ["GoodwillAndIntangibleAssetImpairment", "ImpairmentOfIntangibleAssetsIndefinitelivedExcludingGoodwill",
                    "AssetImpairmentCharges", "GoodwillImpairmentLoss"],
    "restructuring": ["RestructuringCharges", "RestructuringCosts"],
}


def addback_series(cf: dict, tags: list) -> tuple[pd.Series, str]:
    """Quarterly add-back. Sparse tags: unreported quarter = 0; any FY residual is put in Q4."""
    for tag in tags:
        rows = [f for f in _facts(cf, tag) if f.get("form") in ("10-Q", "10-K") and "start" in f]
        if not rows:
            continue
        best = {}
        for f in sorted(rows, key=lambda x: x["filed"]):
            best[(f["start"], f["end"])] = f["val"]
        q = {}
        by_start = {}
        for (s, e), v in best.items():
            if 80 <= _days(s, e) <= 100:
                q[e] = v
            by_start.setdefault(s, []).append((e, v))
        for s, items in by_start.items():
            items.sort()
            prev_e, prev_v = s, 0.0
            for e, v in items:
                if e not in q:
                    q[e] = v - prev_v  # residual since last cumulative point
                prev_e, prev_v = e, v
        return pd.Series(q).sort_index(), tag
    return pd.Series(dtype=float), "none"


def instant_series(cf: dict, field: str) -> tuple[pd.Series, dict]:
    for tag in TAGS[field]:
        rows = [f for f in _facts(cf, tag) if f.get("form") in ("10-Q", "10-K") and "start" not in f]
        if len(rows) < 8:
            continue
        v, prov = {}, {}
        for f in sorted(rows, key=lambda x: x["filed"]):
            v[f["end"]] = f["val"]
            prov[f["end"]] = f"{tag} | {f['form']} filed {f['filed']}"
        return pd.Series(v).sort_index(), prov
    return pd.Series(dtype=float), {}


def _instant_by_tag(cf, tag):
    v = {}
    for f in sorted((f for f in _facts(cf, tag) if f.get("form") in ("10-Q", "10-K") and "start" not in f),
                    key=lambda x: x["filed"]):
        v[f["end"]] = f["val"]
    return v


# Per-period debt build-up, in priority order. Each recipe: (tags summed, label).
DEBT_RECIPES = [
    (["DebtLongtermAndShorttermCombinedAmount"], "combined debt"),
    (["LongTermDebt", "ShortTermBorrowings"], "LTD (incl. current) + ST borrowings"),
    (["LongTermDebtNoncurrent", "LongTermDebtCurrent", "ShortTermBorrowings"], "LTD noncurrent + current + ST borrowings"),
    (["LongTermDebtAndCapitalLeaseObligations", "LongTermDebtAndCapitalLeaseObligationsCurrent", "ShortTermBorrowings"],
     "LTD & finance leases noncurrent + current + ST borrowings"),
    (["LongTermDebtNoncurrent", "DebtCurrent"], "LTD noncurrent + debt current"),
]


def total_debt(cf):
    """For each period, use the first recipe whose *first* tag is reported; optional add-ons default to 0."""
    tag_data = {t: _instant_by_tag(cf, t) for r, _ in DEBT_RECIPES for t in r}
    periods = sorted({e for d in tag_data.values() for e in d})
    d, p = {}, {}
    for e in periods:
        for tags, label in DEBT_RECIPES:
            if e in tag_data[tags[0]]:
                d[e] = sum(tag_data[t].get(e, 0) for t in tags)
                p[e] = label
                break
    return pd.Series(d, dtype=float).sort_index(), p


def classify(ratio: float) -> str:
    if pd.isna(ratio):
        return "Unable to determine"
    if ratio > COVENANT["max_ratio"]:
        return "Breach"
    if ratio > COVENANT["max_ratio"] - COVENANT["watch_buffer"]:
        return "Close to limit"
    return "Compliant"


def compute(ticker: str, cik: int, start="2021-01-01") -> pd.DataFrame:
    return compute_from_facts(ticker, fetch_companyfacts(cik), start)


def compute_from_facts(ticker: str, cf: dict, start="2021-01-01") -> pd.DataFrame:
    oi, p_oi = duration_series(cf, "operating_income")
    da, p_da = duration_series(cf, "d_and_a")
    debt, p_debt = total_debt(cf)
    cash, p_cash = instant_series(cf, "cash")

    imp, imp_tag = addback_series(cf, ADDBACKS["impairments"])
    rst, rst_tag = addback_series(cf, ADDBACKS["restructuring"])

    q = pd.DataFrame({"operating_income": oi, "d_and_a": da}).sort_index()
    q = q.dropna()
    q["impairments"] = imp.reindex(q.index).fillna(0)
    q["restructuring"] = rst.reindex(q.index).fillna(0)
    q["ebitda_q"] = q["operating_income"] + q["d_and_a"]
    q["adj_ebitda_q"] = q["ebitda_q"] + q["impairments"] + q["restructuring"]
    # LTM only where the 4 trailing quarters are consecutive (~1 year span)
    ends = pd.to_datetime(q.index)
    span_ok = pd.Series((ends - ends.to_series().shift(3).values).days, index=q.index).between(250, 290)
    q["ltm_ebitda"] = q["ebitda_q"].rolling(4).sum().where(span_ok)
    q["ltm_adj_ebitda"] = q["adj_ebitda_q"].rolling(4).sum().where(span_ok)

    df = q.join(pd.DataFrame({"total_debt": debt, "cash": cash}), how="left")
    df["net_debt"] = df["total_debt"] - df["cash"]
    for col, e in (("lev_gaap", "ltm_ebitda"), ("net_leverage", "ltm_adj_ebitda")):
        df[col] = df["net_debt"] / df[e]
        df.loc[df[e] <= 0, col] = float("nan")  # negative EBITDA -> undefined
    # Covenant test uses the covenant-style (adjusted) EBITDA
    df["status"] = df["net_leverage"].apply(classify)
    # Headroom: % EBITDA could fall before breach, holding net debt constant
    df["ebitda_headroom_pct"] = 1 - df["net_debt"] / (COVENANT["max_ratio"] * df["ltm_adj_ebitda"])
    df["provenance"] = [
        f"OI: {p_oi.get(i,'?')}; D&A: {p_da.get(i,'?')}; Debt: {p_debt.get(i,'?')}; "
        f"Cash: {p_cash.get(i,'?')}; Add-backs: {imp_tag}, {rst_tag}"
        for i in df.index
    ]
    df.insert(0, "ticker", ticker)
    df = df[df.index >= start].dropna(subset=["ltm_ebitda"])
    return df


if __name__ == "__main__":
    import sys
    cands = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {"NWL": 814453, "HSY": 47111}
    for t, c in cands.items():
        try:
            d = compute(t, c)
            print(t, " ".join(f"{i[2:7]}:{v:.2f}" for i, v in d["net_leverage"].items()))
        except Exception as e:
            print(t, "ERR", e)
