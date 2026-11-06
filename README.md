# Covenant Monitoring Prototype (MGT 8803 Final Project)

A Python tool that calculates loan covenant ratios from public SEC filings and flags borrowers that are approaching or breaching a covenant limit.

This is the **calculation part** of our covenant analysis and monitoring project. The ratios are calculated in code, not by an LLM, so that results are exact, reproducible and auditable. The other parts of the system (LLM covenant extraction, human review and memo drafting) will build on this tool.

## What it does

1. **Collects data:** downloads quarterly and annual financials from the SEC XBRL API and caches them in `data/`.
2. **Cleans data:** maps the different XBRL tags that companies use for the same item, turns year-to-date figures into single quarters, and derives Q4 from the annual report.
3. **Calculates ratios:** LTM EBITDA (unadjusted, and adjusted for impairments and restructuring), net debt, and net leverage.
4. **Checks compliance:** labels each quarter *Compliant*, *Close to limit*, *Breach* or *Unable to determine*, and measures headroom (how much EBITDA could fall before a breach).
5. **Keeps a record:** links every number to the filing it came from, and logs each change in status.

## How to run

```bash
pip install -r requirements.txt
python run_midpoint.py
```

On the first run, the tool downloads the SEC data, which takes a few seconds. The results are written to `output/`.

## Files

| File | Purpose |
|---|---|
| `covenant_engine.py` | Data collection, cleaning, ratio calculation, compliance check |
| `run_midpoint.py` | Runs the tool for Campbell's and Colgate and produces the charts and tables |
| `output/fig1_covenant_test.png` | Net leverage vs. covenant limit, with warning and breach labels |
| `output/fig2_definition_sensitivity.png` | Leverage using unadjusted vs. adjusted EBITDA |
| `output/results_table.md` | Last 8 quarters for each company |
| `output/covenant_results_full.csv` | All quarters, with the source filing for each number |
| `output/status_change_log.txt` | Quarters where a company's status changed |

## Assumptions

The covenant terms are **assumed**. They are not taken from either company's actual credit agreement.
- Maximum Total Net Leverage of **4.50x**, defined as (Total Debt − Cash) / LTM Adjusted EBITDA.
- Adjusted EBITDA = operating income + D&A + impairments + restructuring charges.
- *Close to limit* means within 0.50x of the maximum.

These settings are in the `COVENANT` and `ADDBACKS` dictionaries at the top of `covenant_engine.py`. To use real terms extracted from a credit agreement, edit those values. The calculation code does not need to change.

## Changing the companies

Edit `BORROWERS` in `run_midpoint.py`. Each entry needs a ticker and the company's SEC CIK number, which you can look up at <https://www.sec.gov/cgi-bin/browse-edgar>.
