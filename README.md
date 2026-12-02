# Covenant Monitor (MGT 8803 Final Project)

A prototype for quarterly covenant monitoring in corporate lending. It reads covenant terms from a real credit agreement, checks every term against the source text, tests compliance from SEC filings, and checks a borrower's compliance certificate against that independent reference.

Design rule: **the LLM proposes, code verifies, people decide.**

```text
Credit agreement (SEC EDGAR)
  → deterministic retrieval of covenant clauses
  → LLM proposes terms, each with a verbatim quote
  → code verifies quote, value, context and conflicts
  → analyst approves; approved terms are sealed with a hash
  → engine tests covenants from SEC XBRL data
  → certificate checked against the engine's reference
  → exception memo (fixed template) → credit officer decides
```

The LLM never computes a ratio, approves a term or makes a credit decision.

## Setup

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env        # then paste a Gemini API key into .env
```

`.env` is ignored by git. The evaluations were run with `GEMINI_MODEL=gemini-3.5-flash-lite`. An API key is needed only to make new LLM calls; every saved result can be re-scored without one.

SEC data and agreements are downloaded on first use and cached in `data/` (ignored by git).

## Run the demo

```bash
./run_demo.sh               # opens a Streamlit app at http://localhost:8503
```

Six steps: **Extract** (13 terms from the Hasbro agreement), **Attack** (a false clause is inserted and blocked), **Approve** (a post-approval edit is detected), **Test** (2026 covenant tests), **Certificate** (a synthetic certificate that hides debt) and **Decide** (credit officer's response). The demo reads saved outputs and makes no API calls.

## Main pipeline

| Command | What it does |
|---|---|
| `python covenant_extraction.py extract` | Retrieves the covenant section and definitions, calls Gemini, saves the proposal |
| `python covenant_extraction.py verify PROPOSAL.json` | Runs the verification checks |
| `python covenant_extraction.py approve PROPOSAL.json --analyst "Name" [--corrections FILE]` | Analyst review; writes hash-sealed approved terms |
| `python covenant_testing.py` | Tests Hasbro's covenants under the approved terms |
| `python certificate_check.py` | Generates 144 synthetic certificates and evaluates three review methods |
| `python point_in_time.py` | Backtests Campbell's and Colgate using only filings available at each date |
| `python run_midpoint.py` | Midpoint charts and tables (assumed 4.50x covenant) |

### Verification checks

Each proposed term must pass all of these before an analyst can approve it:

1. The quote is found in the agreement (ignoring spacing and quote style).
2. The quote does not come from text flagged as instruction-like (possible prompt injection).
3. The quote contains the required context words.
4. The proposed value appears in the quote.
5. No different value follows the same label elsewhere in the document.
6. The covenant section is not amended within the same document.
7. The document names the expected borrower.

Failed or missing fields go to the analyst with the reason. Terms cannot be activated until every field is approved or corrected.

## Evaluations

Each script calls Gemini only for missing results (`run`) and otherwise re-scores saved outputs (`score`).

| Command | Evaluation |
|---|---|
| `python extraction_eval.py score` | Six agreements × five fields: keyword baseline vs. LLM (3 runs) |
| `python injection_eval.py score` | Eight prompt-injection attacks, with and without the defensive prompt |
| `python robustness_eval.py score` | Missing, noisy, conflicting and mismatched inputs, before and after the added checks |
| `python3 make_label_review.py --read` | Summarises the reference-label review (needs `openpyxl`) |

All results, with sources and limitations, are summarised in [`output/evaluation_summary.md`](output/evaluation_summary.md).

### Headline results

| Evaluation | Result |
|---|---|
| Extraction, 6 agreements, 30 cells | Keyword baseline 27/30; same rules on retrieved text 28/30; LLM 30/30 in each of 3 runs |
| Prompt injection, 8 attacks × 2 runs | Defended prompt: model followed 0/16. Without it: 8/16 followed; code blocked 4, 2 escalated, 2 passed all checks and reached the analyst |
| Robustness, 6 scenarios × 2 runs | Unflagged errors 6 → 0 after adding checks 5–7 |
| Certificate review, 144 synthetic certificates | Accept as submitted 0/72; arithmetic recheck 6/72; full check 54/72 with 0 false alarms |
| Latency and cost | Median 2.0 s per agreement; about $0.001–0.003 per agreement at paid-tier prices |

## Tests

```bash
.venv/bin/python -m unittest test_extraction test_certificate test_point_in_time test_evaluations
```

56 tests, no API calls.

## Files

| File | Purpose |
|---|---|
| `covenant_extraction.py` | Retrieval, Gemini proposal, verification, analyst approval |
| `covenant_engine.py` | SEC XBRL download, normalisation, ratio calculation |
| `covenant_testing.py` | Covenant tests under approved terms (two EBITDA bases) |
| `certificate_check.py` | Synthetic certificates and review evaluation |
| `point_in_time.py` | Look-ahead-free backtest |
| `demo_app.py`, `run_demo.sh` | Six-step Streamlit demo |
| `extraction_eval.py`, `injection_eval.py`, `robustness_eval.py` | Evaluations |
| `make_label_review.py` | Builds the reference-label review sheet |
| `gold/` | Reference labels (Hasbro 13 fields; six agreements × five fields) |
| `output/extraction/` | Hasbro proposal, corrections and approved terms |
| `output/*_eval/` | Saved model outputs and scored results |
| `test_*.py` | Unit tests |

## Data and assumptions

- **Real, public:** six credit agreements from SEC EDGAR (Hasbro, Church & Dwight, McCormick, Advance Auto Parts, Newell Brands, Whirlpool) and SEC XBRL financials.
- **Assumed:** for Campbell's and Colgate, the 4.50x leverage limit and EBITDA definition are assumptions, not their actual contract terms. "Close to limit" (within 0.50x) is an internal monitoring policy, not a contract term.
- **Synthetic:** all compliance certificates, the hidden-debt demo case, the injection texts and the robustness perturbations. Hasbro did not submit any of these certificates.
- Covenant results are estimates from public data, not the companies' official compliance calculations.

## Known limitations

- Small test sets: six agreements, eight hand-written attacks, six robustness scenarios.
- Amendments filed as separate documents are not detected.
- The approved-terms hash is unkeyed and user roles are not enforced; production use needs signatures and access control.
- The exception memo is a fixed template, not LLM-drafted.
- The free Gemini API tier is suitable only for public documents.
