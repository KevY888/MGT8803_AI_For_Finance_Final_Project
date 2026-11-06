"""Midpoint deliverables: covenant test chart, definition-sensitivity chart, results tables."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

import covenant_engine as ce

OUT = Path(__file__).parent / "output"
OUT.mkdir(exist_ok=True)
BORROWERS = {"CPB": (16732, "Campbell's (CPB)"), "CL": (21665, "Colgate-Palmolive (CL)")}
LIMIT = ce.COVENANT["max_ratio"]

data = {t: ce.compute(t, cik) for t, (cik, _) in BORROWERS.items()}
for d in data.values():
    d.index = pd.to_datetime(d.index)

# ---------- Figure 1: net leverage vs. covenant limit (default matplotlib style) ----------
fig, ax = plt.subplots(figsize=(9, 5), dpi=150)
for t, (_, name) in BORROWERS.items():
    ax.plot(data[t].index, data[t]["net_leverage"], marker="o", label=name)
ax.axhline(LIMIT, color="red", linestyle="--", label=f"Covenant limit {LIMIT:.2f}x (assumed)")
# Label the first warning and first breach that the tool flagged for Campbell's
cpb = data["CPB"]
warn = cpb[cpb["status"] == "Close to limit"].index[0]
breach = cpb[cpb["status"] == "Breach"].index[0]
ax.annotate(f"Warning: Close to limit\n{warn:%b %Y}, {cpb.loc[warn, 'net_leverage']:.2f}x",
            xy=(warn, cpb.loc[warn, "net_leverage"]), xytext=(pd.Timestamp("2022-06-01"), 3.9),
            arrowprops=dict(arrowstyle="->"))
ax.annotate(f"Breach\n{breach:%b %Y}, {cpb.loc[breach, 'net_leverage']:.2f}x",
            xy=(breach, cpb.loc[breach, "net_leverage"]), xytext=(pd.Timestamp("2024-09-01"), 5.6),
            arrowprops=dict(arrowstyle="->"))
ax.set_title("Net Leverage vs. Covenant Limit")
ax.set_xlabel("Quarter end")
ax.set_ylabel("Net Debt / LTM EBITDA (x)")
ax.set_ylim(0, 6)
ax.legend()
ax.grid(True)
fig.tight_layout()
fig.savefig(OUT / "fig1_covenant_test.png")

# ---------- Figure 2: unadjusted vs adjusted EBITDA leverage ----------
fig, axes = plt.subplots(1, 2, figsize=(10, 4), dpi=150)
for ax, (t, (_, name)) in zip(axes, BORROWERS.items()):
    ax.plot(data[t].index, data[t]["lev_gaap"], label="Unadjusted EBITDA (OI + D&A)")
    ax.plot(data[t].index, data[t]["net_leverage"], label="Adjusted EBITDA")
    ax.axhline(LIMIT, color="red", linestyle="--", label="Covenant limit")
    ax.set_title(name)
    ax.set_ylabel("Net leverage (x)")
    ax.set_ylim(0, 6)
    ax.legend()
    ax.grid(True)
fig.tight_layout()
fig.savefig(OUT / "fig2_definition_sensitivity.png")

# ---------- Tables ----------
all_df = pd.concat(data.values())
all_df.to_csv(OUT / "covenant_results_full.csv")

rows = []
for t, d in data.items():
    for idx, r in d.tail(8).iterrows():
        rows.append([t, idx.date(), f"{r['net_debt']/1e6:,.0f}", f"{r['ltm_ebitda']/1e6:,.0f}",
                     f"{r['ltm_adj_ebitda']/1e6:,.0f}", f"{r['lev_gaap']:.2f}x", f"{r['net_leverage']:.2f}x",
                     f"{r['ebitda_headroom_pct']:.0%}", r["status"]])
tbl = pd.DataFrame(rows, columns=["Ticker", "Period end", "Net debt ($M)", "LTM Unadj. EBITDA ($M)",
                                  "LTM Adj. EBITDA ($M)", "Leverage (Unadj.)", "Leverage (Adj.)",
                                  "EBITDA headroom", "Status"])
(OUT / "results_table.md").write_text(tbl.to_markdown(index=False))

# Status-change log = what an analyst would review
log = []
for t, d in data.items():
    prev = None
    for idx, r in d.iterrows():
        if r["status"] != prev:
            log.append(f"{t} {idx.date()}: {prev} -> {r['status']} ({r['net_leverage']:.2f}x)\n    provenance: {r['provenance']}")
        prev = r["status"]
(OUT / "status_change_log.txt").write_text("\n".join(log))
print(tbl.to_markdown(index=False))
print("\n".join(log))
