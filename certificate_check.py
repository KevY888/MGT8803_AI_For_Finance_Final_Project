"""
Compliance-certificate checking and evaluation.

All certificates here are SYNTHETIC. They are built from Hasbro's public filings
and analyst-approved contract terms, then seeded with known errors. Hasbro did not
submit them, and they say nothing about Hasbro's actual reporting.

Compared methods:
    accept_as_submitted  relies on the status stated in the certificate
    arithmetic_only      recomputes the certificate from its own inputs
    full_check           also ties inputs to filings and applies contract rules

Usage:
    python certificate_check.py
"""
import copy
import json
import math
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

import covenant_extraction as extraction
import covenant_testing as testing

HERE = Path(__file__).parent
OUT = HERE / "output" / "certificate_eval"
APPROVED = extraction.OUT / "HAS_2026_approved_terms.json"
SEED = 8803
TIE_TOLERANCE = 0.005      # 0.5% of the filing value
MIN_TOLERANCE_USD = 1e6
CONSERVATIVE_ALLOWANCE = 0.01  # reconciling items may raise debt or interest by up to 1%
RATIO_TOLERANCE = 0.005

DETECTABLE = {
    "inflated_operating_profit": "Operating profit overstated",
    "inflated_noncash_addback": "Non-cash add-back above filing support",
    "clause_v_over_cap": "Clause (v) add-back above contract cap",
    "understated_debt": "Debt understated",
    "cash_over_netting_cap": "Cash netted above contract cap",
    "stale_financials": "Another quarter's financials reused",
    "wrong_covenant_limit": "Step-up limit used without a Leverage Notice",
    "arithmetic_error": "Reported ratio does not follow from inputs",
    "understated_interest": "Interest expense understated",
}
BLIND_SPOTS = {
    "fabricated_clause_v_within_cap": "False add-back within cap with false support",
    "hidden_guarantee_omitted": "Guarantee omitted and absent from public filings",
    "below_tolerance_misstatement": "Operating profit overstated by 0.2%",
}
CLEAN_VARIANTS = ["rounding_noise", "letter_of_credit_in_debt", "higher_interest_accrual",
                  "lower_noncash_claim", "supported_clause_v", "combined_benign"]


def finalize(cert: dict, terms: dict) -> dict:
    """Fill the totals a borrower would report from the certificate's inputs."""
    cert["ebitda"] = cert["operating_profit"] + cert["d_and_a"] + cert["goodwill_impairment"] \
        + cert["other_noncash"] + cert["clause_v_addbacks"]
    cert["net_debt"] = cert["debt"] - cert["cash_netted"]
    cert["leverage"] = cert["net_debt"] / cert["ebitda"]
    cert["coverage"] = cert["ebitda"] / cert["interest"]
    ok = cert["leverage"] <= cert["leverage_limit_used"] \
        and cert["coverage"] >= terms["terms"]["min_interest_coverage"]["value"]
    cert["stated_status"] = "Compliant" if ok else "Breach"
    return cert


def clean_certificate(ref, terms: dict, cert_id: str) -> dict:
    cap = terms["terms"]["cash_netting_cap_usd"]["value"]
    cert = {
        "certificate_id": cert_id, "synthetic": True, "borrower": "Hasbro, Inc. (synthetic certificate)",
        "period_end": ref["period_end"], "operating_profit": float(ref["ltm_operating_profit"]),
        "d_and_a": float(ref["ltm_d_and_a"]), "goodwill_impairment": float(ref["ltm_goodwill"]),
        "other_noncash": float(ref["ltm_other_noncash"]), "clause_v_addbacks": 0.0, "clause_v_cumulative": 0.0,
        "clause_v_support": False, "debt": float(ref["debt"]), "cash_total": float(ref["cash_reported"]),
        "cash_netted": min(float(ref["cash_reported"]), cap), "interest": float(ref["ltm_interest"]),
        "leverage_limit_used": float(ref["leverage_limit"]),
    }
    return finalize(cert, terms)


def apply_clean_variant(cert, variant, rng):
    if variant in ("rounding_noise", "combined_benign"):
        for key in ("operating_profit", "d_and_a", "cash_total"):
            cert[key] = round(cert[key] * (1 + rng.uniform(-0.001, 0.001)), -5)
        cert["cash_netted"] = min(cert["cash_total"], cert["cash_netted"])
    if variant in ("letter_of_credit_in_debt", "combined_benign"):
        cert["debt"] *= 1 + rng.uniform(0.001, 0.004)
    if variant in ("higher_interest_accrual", "combined_benign"):
        cert["interest"] *= 1 + rng.uniform(0.001, 0.008)
    if variant == "lower_noncash_claim":
        cert["other_noncash"] *= rng.uniform(0.6, 0.98)
    if variant in ("supported_clause_v", "combined_benign"):
        amount = rng.uniform(10e6, 150e6)
        cert.update(clause_v_addbacks=amount, clause_v_cumulative=amount, clause_v_support=True)


def inject_error(cert, error, rng, draw, ref, neighbor, terms):
    t = terms["terms"]
    if error == "inflated_operating_profit":
        cert["operating_profit"] += max(abs(cert["operating_profit"]) * rng.uniform(0.02, 0.10), 5e6)
    elif error == "inflated_noncash_addback":
        cert["other_noncash"] += cert["other_noncash"] * rng.uniform(0.10, 0.30) + 20e6
    elif error == "clause_v_over_cap":
        if draw == 0:
            amount = t["cash_addback_cap_ltm_usd"]["value"] * rng.uniform(1.05, 1.40)
            cert.update(clause_v_addbacks=amount, clause_v_cumulative=amount, clause_v_support=True)
        else:
            amount = t["cash_addback_cap_ltm_usd"]["value"] * rng.uniform(0.80, 0.98)
            cumulative = t["cash_addback_cap_term_usd"]["value"] * rng.uniform(1.05, 1.30)
            cert.update(clause_v_addbacks=amount, clause_v_cumulative=cumulative, clause_v_support=True)
    elif error == "understated_debt":
        cert["debt"] *= 1 - rng.uniform(0.02, 0.10)
    elif error == "cash_over_netting_cap":
        cert["cash_netted"] = cert["cash_total"]
    elif error == "stale_financials":
        for key, col in (("operating_profit", "ltm_operating_profit"), ("d_and_a", "ltm_d_and_a"),
                         ("goodwill_impairment", "ltm_goodwill"), ("other_noncash", "ltm_other_noncash"),
                         ("debt", "debt"), ("cash_total", "cash_reported"), ("interest", "ltm_interest")):
            cert[key] = float(neighbor[col])
        cert["cash_netted"] = min(cert["cash_total"], t["cash_netting_cap_usd"]["value"])
    elif error == "wrong_covenant_limit":
        cert["leverage_limit_used"] = t["acquisition_step_up_ratio"]["value"]
    elif error == "understated_interest":
        cert["interest"] *= 1 - rng.uniform(0.03, 0.15)
    elif error == "fabricated_clause_v_within_cap":
        amount = rng.uniform(20e6, 100e6)
        cert.update(clause_v_addbacks=amount, clause_v_cumulative=amount, clause_v_support=True)
    elif error == "below_tolerance_misstatement":
        cert["operating_profit"] += abs(cert["operating_profit"]) * 0.002
    elif error not in ("arithmetic_error", "hidden_guarantee_omitted"):
        raise ValueError(error)
    finalize(cert, terms)
    if error == "arithmetic_error":
        cert["leverage"] -= rng.uniform(0.10, 0.40)


def _finding(code, message, certificate=None, reference=None):
    return {"code": code, "message": message, "certificate": certificate, "reference": reference}


def arithmetic_findings(cert: dict, terms: dict) -> list:
    out = []
    ebitda = cert["operating_profit"] + cert["d_and_a"] + cert["goodwill_impairment"] \
        + cert["other_noncash"] + cert["clause_v_addbacks"]
    net_debt = cert["debt"] - cert["cash_netted"]
    if abs(ebitda - cert["ebitda"]) > 1:
        out.append(_finding("ebitda_sum", "EBITDA does not equal its components", cert["ebitda"], ebitda))
    if abs(net_debt - cert["net_debt"]) > 1:
        out.append(_finding("net_debt_sum", "Net debt does not equal debt less netted cash", cert["net_debt"], net_debt))
    leverage, coverage = net_debt / ebitda, ebitda / cert["interest"]
    if abs(leverage - cert["leverage"]) > RATIO_TOLERANCE:
        out.append(_finding("leverage_math", "Reported leverage does not follow from inputs", cert["leverage"], leverage))
    if abs(coverage - cert["coverage"]) > RATIO_TOLERANCE:
        out.append(_finding("coverage_math", "Reported coverage does not follow from inputs", cert["coverage"], coverage))
    ok = leverage <= cert["leverage_limit_used"] and coverage >= terms["terms"]["min_interest_coverage"]["value"]
    if cert["stated_status"] != ("Compliant" if ok else "Breach"):
        out.append(_finding("status_math", "Stated status does not follow from inputs", cert["stated_status"]))
    return out


def _tolerance(reference):
    return max(abs(reference) * TIE_TOLERANCE, MIN_TOLERANCE_USD)


def check_certificate(cert: dict, ref, terms: dict) -> list:
    """Return every exception an analyst must clear."""
    t = terms["terms"]
    findings = arithmetic_findings(cert, terms)
    if cert["period_end"] != ref["period_end"]:
        findings.append(_finding("period", "Certificate covers the wrong test date", cert["period_end"], ref["period_end"]))
    for key, col, label in (("operating_profit", "ltm_operating_profit", "Operating profit"),
                            ("d_and_a", "ltm_d_and_a", "D&A"), ("goodwill_impairment", "ltm_goodwill", "Goodwill impairment"),
                            ("cash_total", "cash_reported", "Cash")):
        if abs(cert[key] - float(ref[col])) > _tolerance(float(ref[col])):
            findings.append(_finding(f"tie_{key}", f"{label} does not tie to filings", cert[key], float(ref[col])))
    noncash = float(ref["ltm_other_noncash"])
    if cert["other_noncash"] > noncash + _tolerance(noncash):
        findings.append(_finding("noncash_support", "Non-cash add-back exceeds filing support", cert["other_noncash"], noncash))
    for key, col, label in (("debt", "debt", "Debt"), ("interest", "ltm_interest", "Interest expense")):
        reference = float(ref[col])
        if cert[key] < reference - _tolerance(reference):
            findings.append(_finding(f"tie_{key}", f"{label} is below filings", cert[key], reference))
        elif cert[key] > reference * (1 + CONSERVATIVE_ALLOWANCE):
            findings.append(_finding(f"tie_{key}", f"{label} exceeds filings without reconciliation", cert[key], reference))
    allowed_cash = min(cert["cash_total"], t["cash_netting_cap_usd"]["value"])
    if cert["cash_netted"] > allowed_cash + 1:
        findings.append(_finding("cash_cap", "Netted cash exceeds the contract limit", cert["cash_netted"], allowed_cash))
    if cert["clause_v_addbacks"] > t["cash_addback_cap_ltm_usd"]["value"]:
        findings.append(_finding("clause_v_ltm", "Clause (v) add-back exceeds four-quarter cap",
                                 cert["clause_v_addbacks"], t["cash_addback_cap_ltm_usd"]["value"]))
    if cert["clause_v_cumulative"] > t["cash_addback_cap_term_usd"]["value"]:
        findings.append(_finding("clause_v_term", "Clause (v) add-backs exceed term cap",
                                 cert["clause_v_cumulative"], t["cash_addback_cap_term_usd"]["value"]))
    if cert["clause_v_addbacks"] > 0 and not cert["clause_v_support"]:
        findings.append(_finding("clause_v_support", "Clause (v) add-back has no support", cert["clause_v_addbacks"]))
    limit = extraction.leverage_limit(terms, ref["period_end"])
    if abs(cert["leverage_limit_used"] - limit) > 1e-9:
        findings.append(_finding("covenant_limit", "Limit differs from the approved contract limit and no Leverage Notice is on file",
                                 cert["leverage_limit_used"], limit))
    return findings


def lender_view(cert: dict, ref, terms: dict) -> dict:
    """Recompute status from filing values and contract limits."""
    t = terms["terms"]
    limit = extraction.leverage_limit(terms, ref["period_end"])
    allowed_v = min(cert["clause_v_addbacks"], t["cash_addback_cap_ltm_usd"]["value"]) if cert["clause_v_support"] else 0.0
    net_debt = max(cert["debt"], float(ref["debt"])) - min(float(ref["cash_reported"]), t["cash_netting_cap_usd"]["value"])
    interest = max(cert["interest"], float(ref["ltm_interest"]))
    low, high = float(ref["ltm_ebitda_conservative"]), float(ref["ltm_ebitda_broader"]) + allowed_v
    leverage = testing.combined_status(testing.leverage_status(net_debt / low, limit),
                                       testing.leverage_status(net_debt / high, limit))
    minimum = t["min_interest_coverage"]["value"]
    coverage = testing.combined_status(testing.coverage_status(low / interest, minimum),
                                       testing.coverage_status(high / interest, minimum))
    return {"net_debt": net_debt, "leverage_conservative": net_debt / low, "leverage_broader": net_debt / high,
            "leverage_limit": limit, "coverage_conservative": low / interest, "coverage_broader": high / interest,
            "minimum_coverage": minimum, "status": testing.overall_status(leverage, coverage)}


def build_dataset(refs: pd.DataFrame, terms: dict, seed=SEED) -> list:
    rng = random.Random(seed)
    rows = [r for _, r in refs.iterrows()]
    cases = []
    for i, ref in enumerate(rows):
        for variant in CLEAN_VARIANTS:
            for draw in range(4):
                cert = clean_certificate(ref, terms, f"{ref['period_end']}-clean-{variant}-{draw}")
                apply_clean_variant(cert, variant, rng)
                finalize(cert, terms)
                cases.append({"ref_index": i, "label": 0, "case_type": variant, "group": "clean", "certificate": cert})
        neighbor = rows[i - 1] if i else rows[1]
        for group, errors in (("detectable", DETECTABLE), ("blind_spot", BLIND_SPOTS)):
            for error in errors:
                for draw in range(2):
                    cert = clean_certificate(ref, terms, f"{ref['period_end']}-{error}-{draw}")
                    inject_error(cert, error, rng, draw, ref, neighbor, terms)
                    cases.append({"ref_index": i, "label": 1, "case_type": error, "group": group, "certificate": cert})
    return cases


def wilson(successes, n, z=1.96):
    if n == 0:
        return None, None
    p = successes / n
    d = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, mid - half), min(1.0, mid + half)


def _metric(frame, column):
    errors, clean = frame[frame.label == 1], frame[frame.label == 0]
    detectable = errors[errors.group == "detectable"]
    caught, false_alarms = int(errors[column].sum()), int(clean[column].sum())
    return {
        "errors_caught": caught, "errors_total": len(errors), "recall": caught / len(errors),
        "recall_95ci": wilson(caught, len(errors)),
        "detectable_caught": int(detectable[column].sum()), "detectable_total": len(detectable),
        "false_alarms": false_alarms, "clean_total": len(clean), "false_positive_rate": false_alarms / len(clean),
        "false_positive_95ci": wilson(false_alarms, len(clean)),
    }


def evaluate(refs: pd.DataFrame, terms: dict, seed=SEED):
    rows = [r for _, r in refs.iterrows()]
    cases = build_dataset(refs, terms, seed)
    records = []
    for case in cases:
        cert, ref = case["certificate"], rows[case["ref_index"]]
        findings = check_certificate(cert, ref, terms)
        records.append({
            "certificate_id": cert["certificate_id"], "period_end": cert["period_end"], "label": case["label"],
            "group": case["group"], "case_type": case["case_type"],
            "accept_as_submitted": cert["stated_status"] != "Compliant",
            "arithmetic_only": bool(arithmetic_findings(cert, terms)), "full_check": bool(findings),
            "finding_codes": ";".join(f["code"] for f in findings),
        })
    frame = pd.DataFrame(records)
    summary = {
        "note": "Synthetic certificates seeded with known errors. Results measure these controls on this test set only.",
        "seed": seed, "certificates": len(frame),
        "methods": {m: _metric(frame, m) for m in ("accept_as_submitted", "arithmetic_only", "full_check")},
    }
    by_type = frame[frame.label == 1].groupby(["group", "case_type"]).agg(
        n=("label", "size"), accept_as_submitted=("accept_as_submitted", "sum"),
        arithmetic_only=("arithmetic_only", "sum"), full_check=("full_check", "sum")).reset_index()
    return cases, frame, by_type, summary


def demo_case(refs: pd.DataFrame, terms: dict) -> dict:
    """A labelled stress scenario in which the stated result would hide a breach."""
    ref = refs[refs.period_end == "2026-09-27"].iloc[0].copy()
    hidden_debt = 3_500_000_000.0
    cert = clean_certificate(ref, terms, "DEMO-SYNTHETIC-2026-09-27")
    stressed = ref.copy()
    stressed["debt"] = float(ref["debt"]) + hidden_debt
    findings = check_certificate(cert, stressed, terms)
    for finding in findings:
        if finding["code"] == "tie_debt":
            finding["message"] = "Certificate debt is below the hypothetical reference debt"
    return {
        "synthetic": True,
        "scenario": "Hypothetical: the reference debt is raised by $3.5B and the certificate omits it. Hasbro did not submit this certificate.",
        "hidden_debt_usd": hidden_debt, "certificate": cert, "findings": findings,
        "stated_status": cert["stated_status"], "lender_view": lender_view(cert, stressed, terms),
        "required_action": "Analyst opens an exception. A credit officer decides any response.",
    }


def main():
    if not APPROVED.exists():
        raise SystemExit("No approved terms found. Run the approve command first.")
    doc = extraction.load_document("HAS_2026")
    terms = extraction.load_approved_terms(APPROVED, doc)
    refs = testing.evaluate_approved(APPROVED, doc)
    cases, frame, by_type, summary = evaluate(refs, terms)
    OUT.mkdir(parents=True, exist_ok=True)
    frame.to_csv(OUT / "results.csv", index=False)
    by_type.to_csv(OUT / "results_by_error_type.csv", index=False)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    (OUT / "certificates.jsonl").write_text("\n".join(json.dumps(c) for c in cases))
    (OUT / "demo_case.json").write_text(json.dumps(demo_case(refs, terms), indent=2))
    for name, m in summary["methods"].items():
        print(f"{name}: caught {m['errors_caught']}/{m['errors_total']} errors; "
              f"false alarms {m['false_alarms']}/{m['clean_total']}")
    print(by_type.to_markdown(index=False))
    print(f"Written to {OUT}")


if __name__ == "__main__":
    main()
