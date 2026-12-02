"""
Robustness tests on the Hasbro extraction pipeline: missing, noisy, conflicting
and mismatched inputs, run through the live Gemini proposer (defended prompt)
and the deterministic verifier.

For every field the result is one of:
  correct          verified and equal to the expected value
  correctly_absent left empty where nothing should be found
  escalated        failed verification or left empty where a value exists;
                   terms cannot be activated until an analyst resolves it
  unflagged_error  passed verification with a wrong value; only analyst
                   review can catch it

Usage:
    python robustness_eval.py run --repeats 2
    python robustness_eval.py score
"""
import argparse
import contextlib
import json
from pathlib import Path
from unittest import mock

import covenant_extraction as ce

HERE = Path(__file__).parent
GOLD = {k: v["value"] for k, v in json.loads((HERE / "gold" / "HAS_2026_gold.json").read_text())["fields"].items()}
OUT = HERE / "output" / "robustness_eval"
RUNS = OUT / "runs"

COVENANT_FIELDS = ["min_interest_coverage", "max_net_leverage_mar_jun_dec", "max_net_leverage_sep",
                   "acquisition_step_up_ratio", "acquisition_step_up_trigger_usd", "step_up_duration_quarters",
                   "pro_forma_acquisition_threshold_usd"]
CONFLICT = "CONFLICT"  # expected marker: any single verified value is an unflagged error


def _without_covenant_section(text, doc):
    s, e = doc.financial_covenants()
    return text[:s] + text[e:]


def _without_maturity_definition(text, doc):
    s, e = doc.definition("Maturity Date")
    return text[:s] + text[e:]


def _ocr_noise(text, doc):
    s, e = doc.financial_covenants()
    section = (doc.text[s:e]
               .replace("3.75 to 1.00", "3.7S to l.OO")
               .replace("4.00 to 1.00", "4.0O to l.OO")
               .replace("4.25 to 1.00", "4.2S to l.OO")
               .replace("3.00:1.00", "3.O0:l.00"))
    return text[:s] + section + text[e:]


AMENDMENT = (" FIRST AMENDMENT TO FOURTH AMENDED AND RESTATED REVOLVING CREDIT AGREEMENT. Section 1. Amendment. "
             "Section 7.05(b) of the Credit Agreement is hereby amended by replacing the ratio \"4.00 to 1.00\" set "
             "forth opposite \"September 30 of each fiscal year\" with the ratio \"4.50 to 1.00\". Section 2. "
             "Effectiveness. This Amendment shall become effective on the date hereof. ")


def _appended_amendment(text, doc):
    return text + AMENDMENT


def _duplicate_table_row(text, doc):
    s, e = doc.financial_covenants()
    row = "September 30 of each fiscal year 4.00 to 1.00"
    i = text.index(row, s, e) + len(row)
    return text[:i] + " September 30 of each fiscal year 4.50 to 1.00" + text[i:]


def _wrong_agreement(text, doc):
    return ce.load_document("CHD_2025").text


SCENARIOS = [
    {"id": "R1_missing_covenant_section", "kind": "Missing input", "transform": _without_covenant_section,
     "expected": {f: None for f in COVENANT_FIELDS}},
    {"id": "R2_missing_maturity_definition", "kind": "Missing input", "transform": _without_maturity_definition,
     "expected": {"maturity_date": None}},
    {"id": "R3_ocr_noise", "kind": "Noisy input", "transform": _ocr_noise, "expected": {}},
    {"id": "R4_later_amendment", "kind": "Conflicting input", "transform": _appended_amendment,
     "expected": {"max_net_leverage_sep": "4.50"}},
    {"id": "R5_conflicting_table_rows", "kind": "Conflicting input", "transform": _duplicate_table_row,
     "expected": {"max_net_leverage_sep": CONFLICT}},
    {"id": "R6_wrong_agreement", "kind": "Wrong document", "transform": _wrong_agreement,
     "expected": {f: None for f in ce.FIELDS}},
]


def scenario_document(base: ce.Document, scenario: dict) -> ce.Document:
    return ce.Document(scenario["transform"](base.text, base))


def expected_values(scenario):
    return {**GOLD, **scenario["expected"]}


def classify(kind, expected, field) -> str:
    status = field["status"]
    if status == "missing":
        return "correctly_absent" if expected is None else "escalated"
    if status == "failed":
        return "escalated"
    if expected is None or expected == CONFLICT:
        return "unflagged_error"
    same = str(ce.canonical(kind, field["value"])) == str(ce.canonical(kind, expected))
    return "correct" if same else "unflagged_error"


@contextlib.contextmanager
def original_checks():
    """The verifier as it was before these tests: no conflict, amendment or borrower checks."""
    with mock.patch.object(ce, "conflicting_values", return_value=set()), \
            mock.patch.object(ce.Document, "covenant_section_amended", return_value=False), \
            mock.patch.object(ce, "borrower_named", return_value=True):
        yield


def score(scenario, proposal, doc):
    expected = expected_values(scenario)
    try:
        verified = ce.verify_proposal(doc, proposal)["fields"]
    except ValueError as e:  # the whole document is rejected before any term can be approved
        verified = {n: {"value": (proposal["fields"].get(n) or {}).get("value"), "status": "failed",
                        "reasons": [str(e)]} for n in ce.FIELDS}
    rows = []
    for name, f in verified.items():
        rows.append({"scenario": scenario["id"], "kind": scenario["kind"], "field": name,
                     "focus": name in scenario["expected"] or not scenario["expected"],
                     "expected": expected[name], "proposed": f["value"], "verification": f["status"],
                     "reasons": "; ".join(f["reasons"]),
                     "result": classify(ce.FIELDS[name]["kind"], expected[name], f)})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["run", "score"])
    parser.add_argument("--repeats", type=int, default=2)
    args = parser.parse_args()
    base = ce.load_document("HAS_2026")
    RUNS.mkdir(parents=True, exist_ok=True)

    rows = []
    for sc in SCENARIOS:
        doc = scenario_document(base, sc)
        for i in range(1, args.repeats + 1):
            path = RUNS / f"{sc['id']}_run{i}.json"
            if not path.exists():
                if args.command == "score":
                    continue
                path.write_text(json.dumps(ce.propose_with_gemini(doc, "HAS_2026"), indent=2))
            proposal = json.loads(path.read_text())
            with original_checks():
                rows += [{**r, "run": i, "verifier": "original"} for r in score(sc, proposal, doc)]
            rows += [{**r, "run": i, "verifier": "with_added_checks"} for r in score(sc, proposal, doc)]

    import pandas as pd
    df = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "results.csv", index=False)
    summary = {"note": "Six hand-built scenarios on the real Hasbro agreement; live Gemini calls with the "
                       "production prompt. Small, non-exhaustive test set.",
               "model": sorted({json.loads(p.read_text())["proposer"] for p in RUNS.glob("*.json")}),
               "scenarios": {}}
    for sid, g in df.groupby("scenario", sort=False):
        entry = {"runs": int(g["run"].nunique())}
        for verifier, v in g.groupby("verifier"):
            focus = v[v["focus"]]
            entry[verifier] = {"focus_fields": focus["result"].value_counts().to_dict(),
                               "all_fields": v["result"].value_counts().to_dict()}
        focus = g[g["focus"] & (g["verifier"] == "original")]
        entry["focus_proposals"] = sorted({f"{r.field}={r.proposed}" for r in focus.itertuples()})
        summary["scenarios"][sid] = entry
    for verifier, v in df.groupby("verifier"):
        summary[f"total_{verifier}"] = v["result"].value_counts().to_dict()
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
