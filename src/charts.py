"""Make the charts in outputs/ from data/clean/discharge.duckdb."""
from pathlib import Path

import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
con = duckdb.connect(str(ROOT / "data" / "clean" / "discharge.duckdb"), read_only=True)
OK = "pct_discharges_acceptable > 0.8 AND discharges >= 100"
BLUE, GREY, RED = "#2a6f97", "#b8b8b8", "#c8553d"


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


# 1. Data coverage: which councils are usable
d = con.execute(f"SELECT discharges, pct_discharges_acceptable, ({OK}) AS ok FROM council_summary").df()
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.scatter(d[~d.ok].discharges, d[~d.ok].pct_discharges_acceptable * 100, c=RED, label=f"Excluded ({(~d.ok).sum()})")
ax.scatter(d[d.ok].discharges, d[d.ok].pct_discharges_acceptable * 100, c=BLUE, alpha=.6, label=f"Used ({d.ok.sum()})")
ax.set_xscale("log"); ax.set_xlabel("Discharges in September 2026 (log scale)")
ax.set_ylabel("% of discharges from trusts with acceptable data")
ax.set_title("Seventeen councils have too little reliable discharge data", loc="left", fontsize=11)
ax.legend(frameon=False); style(ax); fig.tight_layout(); fig.savefig(OUT / "01_data_coverage.png", dpi=150); plt.close(fig)

# 2. Spend vs delay
c = con.execute(f"SELECT council_name, la_class, asc_spend_per_person_gbp x, bed_days_lost_per_discharge y FROM council_summary WHERE {OK}").df()
r = np.corrcoef(c.x, c.y)[0, 1]
m, b = np.polyfit(c.x, c.y, 1)
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.scatter(c.x, c.y, c=BLUE, alpha=.6)
xs = np.array([c.x.min(), c.x.max()]); ax.plot(xs, m * xs + b, c=RED, lw=1.5)
ax.set_xlabel("Adult social care spend per person, 2024-25 (£)")
ax.set_ylabel("Bed days lost per discharge, Sept 2026")
ax.set_title(f"Spending and delays: a weak link (r = {r:.2f}, {len(c)} councils)", loc="left", fontsize=11)
style(ax); fig.tight_layout(); fig.savefig(OUT / "02_spend_vs_delay.png", dpi=150); plt.close(fig)

# 3. Delay by council type
g = con.execute(f"SELECT la_class, bed_days_lost_per_discharge v FROM council_summary WHERE {OK}").df()
order = g.groupby("la_class").v.median().sort_values().index
fig, ax = plt.subplots(figsize=(7, 4))
ax.boxplot([g[g.la_class == k].v for k in order], vert=False, labels=[f"{k} ({(g.la_class == k).sum()})" for k in order])
ax.set_xlabel("Bed days lost per discharge"); ax.set_title("Delays vary more within a council type than between types", loc="left", fontsize=11)
style(ax); fig.tight_layout(); fig.savefig(OUT / "03_delay_by_type.png", dpi=150); plt.close(fig)

# 4. Spend per person by council type (how much do similar councils differ?)
s = con.execute(f"SELECT la_class, asc_spend_per_person_gbp v FROM council_summary WHERE {OK}").df()
order = s.groupby("la_class").v.median().sort_values().index
fig, ax = plt.subplots(figsize=(7, 4))
ax.boxplot([s[s.la_class == k].v for k in order], vert=False, labels=[f"{k} ({(s.la_class == k).sum()})" for k in order])
ax.set_xlabel("Adult social care spend per person (£)"); ax.set_title("Spend per person varies widely within each council type", loc="left", fontsize=11)
style(ax); fig.tight_layout(); fig.savefig(OUT / "04_spend_by_type.png", dpi=150); plt.close(fig)
print("r =", round(r, 3), "n =", len(c))
