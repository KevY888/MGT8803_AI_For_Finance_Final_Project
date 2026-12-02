"""
Point-in-time covenant backtest.

Each quarter is computed only from 10-Q and 10-K facts filed on or before the date
that quarter's required inputs were first available. Later restatements and
reclassifications are excluded. The 4.50x covenant remains an assumed term.

Usage:
    python point_in_time.py
"""
import json
from pathlib import Path

import pandas as pd

import covenant_engine as engine

OUT = Path(__file__).parent / "output" / "point_in_time"
BORROWERS = {"CPB": 16732, "CL": 21665}
FORMS = ("10-Q", "10-K")
INPUT_GROUPS = {
    "operating_income": engine.TAGS["operating_income"],
    "d_and_a": engine.TAGS["d_and_a"],
    "debt": sorted({tag for tags, _ in engine.DEBT_RECIPES for tag in tags}),
    "cash": engine.TAGS["cash"],
}
USED_TAGS = sorted({tag for tags in engine.TAGS.values() for tag in tags}
                   | {tag for tags, _ in engine.DEBT_RECIPES for tag in tags}
                   | {tag for tags in engine.ADDBACKS.values() for tag in tags})


def first_filed(cf: dict, tags: list, period: str):
    dates = [f["filed"] for tag in tags for f in engine._facts(cf, tag)
             if f.get("form") in FORMS and f["end"] == period]
    return min(dates) if dates else None


def knowledge_date(cf: dict, period: str):
    """Date when every required input for the period had been filed."""
    dates = [first_filed(cf, tags, period) for tags in INPUT_GROUPS.values()]
    return None if any(d is None for d in dates) else max(dates)


def facts_as_of(cf: dict, as_of: str) -> dict:
    gaap = {}
    for tag in USED_TAGS:
        rows = [f for f in engine._facts(cf, tag) if f["filed"] <= as_of]
        if rows:
            gaap[tag] = {"units": {"USD": rows}}
    return {"facts": {"us-gaap": gaap}}


def backtest(ticker: str, cf: dict, start="2021-01-01") -> pd.DataFrame:
    restated = engine.compute_from_facts(ticker, cf, start)
    rows = []
    for period, later in restated.iterrows():
        as_of = knowledge_date(cf, period)
        current = None
        if as_of:
            known = engine.compute_from_facts(ticker, facts_as_of(cf, as_of), start)
            current = known.loc[period] if period in known.index else None
        rows.append({
            "ticker": ticker, "period_end": period, "knowledge_date": as_of,
            "leverage_restated": later["net_leverage"], "status_restated": later["status"],
            "leverage_pit": None if current is None else current["net_leverage"],
            "status_pit": engine.classify(float("nan")) if current is None else current["status"],
            "headroom_pit": None if current is None else current["ebitda_headroom_pct"],
            "net_debt_pit": None if current is None else current["net_debt"],
            "ltm_adj_ebitda_pit": None if current is None else current["ltm_adj_ebitda"],
        })
    frame = pd.DataFrame(rows)
    for col in ("leverage_pit", "headroom_pit", "net_debt_pit", "ltm_adj_ebitda_pit"):
        frame[col] = pd.to_numeric(frame[col])
    frame["leverage_change"] = frame["leverage_pit"] - frame["leverage_restated"]
    frame["status_changed"] = frame["status_pit"] != frame["status_restated"]
    return frame


def first_event(frame, status_col, status):
    hits = frame[frame[status_col] == status]
    return None if hits.empty else hits.iloc[0]


def summarize(frame: pd.DataFrame) -> dict:
    breach = first_event(frame, "status_pit", "Breach")
    prior = frame if breach is None else frame[frame["period_end"] < breach["period_end"]]
    warning = first_event(prior, "status_pit", "Close to limit")
    restated_breach = first_event(frame, "status_restated", "Breach")
    restated_prior = frame if restated_breach is None else frame[frame["period_end"] < restated_breach["period_end"]]
    restated_warning = first_event(restated_prior, "status_restated", "Close to limit")
    lead_days = None
    if warning is not None and breach is not None:
        lead_days = (pd.Timestamp(breach["knowledge_date"]) - pd.Timestamp(warning["knowledge_date"])).days
    event = lambda r, col: None if r is None else {
        "period_end": r["period_end"], "knowledge_date": r["knowledge_date"], "leverage": round(float(r[col]), 4)}
    return {
        "quarters": len(frame), "usable_pit_quarters": int(frame["leverage_pit"].notna().sum()),
        "status_changes_vs_restated": int(frame["status_changed"].sum()),
        "max_abs_leverage_change": round(float(frame["leverage_change"].abs().max()), 4),
        "pit_first_warning_before_breach": event(warning, "leverage_pit"),
        "pit_first_breach": event(breach, "leverage_pit"),
        "warning_lead_days_by_filing_date": lead_days,
        "restated_first_warning_before_breach": event(restated_warning, "leverage_restated"),
        "restated_first_breach": event(restated_breach, "leverage_restated"),
        "pit_status_counts": frame["status_pit"].value_counts().to_dict(),
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    frames, summary = [], {}
    for ticker, cik in BORROWERS.items():
        frame = backtest(ticker, engine.fetch_companyfacts(cik))
        frames.append(frame)
        summary[ticker] = summarize(frame)
    result = pd.concat(frames, ignore_index=True)
    result.to_csv(OUT / "point_in_time_results.csv", index=False)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    changed = result[result["status_changed"] | (result["leverage_change"].abs() > 0.05)]
    print(changed[["ticker", "period_end", "knowledge_date", "leverage_restated", "leverage_pit", "status_restated", "status_pit"]]
          .to_markdown(index=False, floatfmt=".2f"))


if __name__ == "__main__":
    main()
