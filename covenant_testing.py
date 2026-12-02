"""
Covenant testing under analyst-approved contract terms.

Public filings do not contain every item in the contract definitions, so EBITDA
is tested on two bases:
    conservative = operating profit + D&A + goodwill impairment
    broader      = conservative + share-based compensation + software impairment
If the two bases lead to different statuses, the result is "Unable to determine".

Usage:
    python covenant_testing.py
"""
from datetime import date
from pathlib import Path

import pandas as pd

import covenant_engine as engine
import covenant_extraction as extraction

HERE = Path(__file__).parent
OUT = HERE / "output"
BORROWERS = {"HAS_2026": ("HAS", 46080)}
WATCH_BUFFER = 0.50  # internal monitoring policy, not a contract term
INTEREST_TAGS = ["InterestExpenseNonoperating", "InterestExpense"]
DA_TAGS = ["DepreciationDepletionAndAmortization", "DepreciationAndAmortization"]
ACQUISITION_TAG = "PaymentsToAcquireBusinessesNetOfCashAcquired"
CASH_TAG = "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"
PRINCIPAL_TAG = "DebtInstrumentCarryingAmount"
UNABLE = "Unable to determine"
SEVERITY = {"Compliant": 0, "Close to limit": 1, UNABLE: 2, "Breach": 3}


def leverage_status(ratio: float, limit: float) -> str:
    if pd.isna(ratio):
        return UNABLE
    if ratio > limit:
        return "Breach"
    return "Close to limit" if ratio > limit - WATCH_BUFFER else "Compliant"


def coverage_status(ratio: float, minimum: float) -> str:
    if pd.isna(ratio):
        return UNABLE
    if ratio < minimum:
        return "Breach"
    return "Close to limit" if ratio < minimum + WATCH_BUFFER else "Compliant"


def combined_status(conservative: str, broader: str) -> str:
    return conservative if conservative == broader else UNABLE


def overall_status(*statuses: str) -> str:
    return max(statuses, key=SEVERITY.__getitem__)


def _latest_series(cf, tags):
    options = [(tag, *engine.duration_for_tag(cf, tag)) for tag in tags]
    options = [o for o in options if len(o[1])]
    if not options:
        return pd.Series(dtype=float), "missing"
    tag, series, _ = max(options, key=lambda o: o[1].index.max())
    return series, tag


def _sparse(cf, tag, index):
    series, _ = engine.addback_series(cf, [tag])
    return series.reindex(index).fillna(0.0)


def _instant(cf, tag):
    return pd.Series(engine._instant_by_tag(cf, tag), dtype=float).sort_index()


def _ltm(values: pd.Series, span_ok: pd.Series) -> pd.Series:
    return values.rolling(4).sum().where(span_ok)


def _evaluate(payload: dict) -> pd.DataFrame:
    terms = payload["terms"]
    ticker, cik = BORROWERS[payload["source_key"]]
    effective = payload["source"]["agreement_date"]
    cash_cap = terms["cash_netting_cap_usd"]["value"]
    min_coverage = terms["min_interest_coverage"]["value"]
    pro_forma_threshold = terms["pro_forma_acquisition_threshold_usd"]["value"]

    cf = engine.fetch_companyfacts(cik)
    operating_profit, _ = engine.duration_for_tag(cf, "OperatingIncomeLoss")
    d_and_a, da_tag = _latest_series(cf, DA_TAGS)
    interest, interest_tag = _latest_series(cf, INTEREST_TAGS)
    share_comp, _ = engine.duration_for_tag(cf, "ShareBasedCompensation")

    q = pd.DataFrame({"operating_profit": operating_profit, "d_and_a": d_and_a, "interest": interest}).sort_index()
    q = q[q["operating_profit"].notna()]
    q["goodwill_impairment"] = _sparse(cf, "GoodwillImpairmentLoss", q.index)
    q["software_impairment"] = _sparse(cf, "CapitalizedComputerSoftwareImpairments1", q.index)
    q["share_comp"] = share_comp.reindex(q.index).fillna(0.0)
    q["acquisitions"] = _sparse(cf, ACQUISITION_TAG, q.index)

    ends = pd.to_datetime(q.index)
    span_ok = pd.Series((ends - ends.to_series().shift(3).values).days, index=q.index).between(250, 290)
    q["ltm_ebitda_conservative"] = _ltm(q["operating_profit"] + q["d_and_a"] + q["goodwill_impairment"], span_ok)
    q["ltm_ebitda_broader"] = q["ltm_ebitda_conservative"] + _ltm(q["share_comp"] + q["software_impairment"], span_ok)
    q["ltm_interest"] = _ltm(q["interest"], span_ok)
    q["ltm_acquisitions"] = _ltm(q["acquisitions"], span_ok)
    q["ltm_operating_profit"] = _ltm(q["operating_profit"], span_ok)
    q["ltm_d_and_a"] = _ltm(q["d_and_a"], span_ok)
    q["ltm_goodwill"] = _ltm(q["goodwill_impairment"], span_ok)
    q["ltm_other_noncash"] = _ltm(q["share_comp"] + q["software_impairment"], span_ok)

    principal = _instant(cf, PRINCIPAL_TAG)
    book = _instant(cf, "LongTermDebtNoncurrent").add(_instant(cf, "LongTermDebtCurrent"), fill_value=0)
    q["debt"] = principal.reindex(q.index).combine_first(book.reindex(q.index))
    q["debt_source"] = [PRINCIPAL_TAG if i in principal.index else "LTD noncurrent + current" for i in q.index]
    q["cash_reported"] = _instant(cf, CASH_TAG).reindex(q.index)
    q["cash_netted"] = q["cash_reported"].clip(upper=cash_cap)
    q["net_debt"] = q["debt"] - q["cash_netted"]

    rows = []
    for period, r in q[q.index >= effective].iterrows():
        limit = extraction.leverage_limit(payload, period)
        lev_cons = r["net_debt"] / r["ltm_ebitda_conservative"] if r["ltm_ebitda_conservative"] > 0 else float("nan")
        lev_broad = r["net_debt"] / r["ltm_ebitda_broader"] if r["ltm_ebitda_broader"] > 0 else float("nan")
        cov_cons = r["ltm_ebitda_conservative"] / r["ltm_interest"] if r["ltm_interest"] > 0 else float("nan")
        cov_broad = r["ltm_ebitda_broader"] / r["ltm_interest"] if r["ltm_interest"] > 0 else float("nan")
        lev = combined_status(leverage_status(lev_cons, limit), leverage_status(lev_broad, limit))
        cov = combined_status(coverage_status(cov_cons, min_coverage), coverage_status(cov_broad, min_coverage))
        pro_forma_needed = bool(r["ltm_acquisitions"] > pro_forma_threshold)
        status = UNABLE if pro_forma_needed else overall_status(lev, cov)
        rows.append({
            "ticker": ticker, "period_end": period, "ltm_operating_profit": r["ltm_operating_profit"],
            "ltm_d_and_a": r["ltm_d_and_a"], "ltm_goodwill": r["ltm_goodwill"],
            "ltm_other_noncash": r["ltm_other_noncash"], "ltm_ebitda_conservative": r["ltm_ebitda_conservative"],
            "ltm_ebitda_broader": r["ltm_ebitda_broader"], "ltm_interest": r["ltm_interest"], "debt": r["debt"],
            "cash_reported": r["cash_reported"], "cash_netted": r["cash_netted"], "net_debt": r["net_debt"],
            "leverage_limit": limit, "leverage_conservative": lev_cons, "leverage_broader": lev_broad,
            "leverage_status": lev, "min_coverage": min_coverage, "coverage_conservative": cov_cons,
            "coverage_broader": cov_broad, "coverage_status": cov, "pro_forma_needed": pro_forma_needed,
            "status": status,
            "ebitda_headroom_pct": 1 - r["net_debt"] / (limit * r["ltm_ebitda_conservative"]),
            "additional_debt_capacity": limit * r["ltm_ebitda_conservative"] - r["net_debt"],
            "provenance": f"OI: OperatingIncomeLoss; D&A: {da_tag}; Interest: {interest_tag}; "
                          f"Debt: {r['debt_source']}; Cash: {CASH_TAG}; terms approved by {payload['approved_by']}",
        })
    return pd.DataFrame(rows)


def evaluate_approved(path, doc=None) -> pd.DataFrame:
    """The only public route: terms must load from an intact approved file."""
    return _evaluate(extraction.load_approved_terms(path, doc))


def main():
    key = "HAS_2026"
    path = extraction.OUT / f"{key}_approved_terms.json"
    if not path.exists():
        raise SystemExit("No approved terms found. Run the approve command first.")
    result = evaluate_approved(path, extraction.load_document(key))
    OUT.mkdir(exist_ok=True)
    result.to_csv(OUT / "hasbro_covenant_test.csv", index=False)
    cols = ["period_end", "leverage_conservative", "leverage_broader", "leverage_limit", "coverage_conservative",
            "coverage_broader", "min_coverage", "ebitda_headroom_pct", "status"]
    print(result[cols].to_markdown(index=False, floatfmt=".2f"))
    print(f"\nRun date: {date.today()}. Results written to {OUT / 'hasbro_covenant_test.csv'}")


if __name__ == "__main__":
    main()
