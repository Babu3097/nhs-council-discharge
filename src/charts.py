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
OK = "pct_discharges_acceptable > 0.8 AND discharges >= 1000 AND NOT spend_anomaly"  # 12 months of data
BLUE, GREY, RED = "#2a6f97", "#b8b8b8", "#c8553d"


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


# 1. Data coverage: which councils are usable
d = con.execute(f"SELECT discharges, pct_discharges_acceptable, ({OK}) AS ok FROM council_summary").df()
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.scatter(d[~d.ok].discharges, d[~d.ok].pct_discharges_acceptable * 100, c=RED, label=f"Excluded ({(~d.ok).sum()})")
ax.scatter(d[d.ok].discharges, d[d.ok].pct_discharges_acceptable * 100, c=BLUE, alpha=.6, label=f"Used ({d.ok.sum()})")
ax.set_xscale("log"); ax.set_xlabel("Discharges, April 2024 to March 2025 (log scale)")
ax.set_ylabel("Average % of discharges from trusts with acceptable data")
ax.set_title(f"{(~d.ok).sum()} councils have too little reliable discharge data", loc="left", fontsize=11)
ax.legend(frameon=False); style(ax); fig.tight_layout(); fig.savefig(OUT / "01_data_coverage.png", dpi=150); plt.close(fig)

# 2. Spend vs delay
c = con.execute(f"SELECT council_name, la_class, asc_spend_per_person_gbp x, bed_days_lost_per_discharge y FROM council_summary WHERE {OK}").df()
r = np.corrcoef(c.x, c.y)[0, 1]
m, b = np.polyfit(c.x, c.y, 1)
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.scatter(c.x, c.y, c=BLUE, alpha=.6)
xs = np.array([c.x.min(), c.x.max()]); ax.plot(xs, m * xs + b, c=RED, lw=1.5)
ax.set_xlabel("Adult social care spend per person, 2024-25 (£)")
ax.set_ylabel("Bed days lost per discharge, Apr 2024 to Mar 2025")
ax.set_title(f"Spending and delays: a weak link (r = {r:.2f}, {len(c)} councils)", loc="left", fontsize=11)
style(ax); fig.tight_layout(); fig.savefig(OUT / "02_spend_vs_delay.png", dpi=150); plt.close(fig)

# 3. Delay by council type
g = con.execute(f"SELECT la_class, bed_days_lost_per_discharge v FROM council_summary WHERE {OK}").df()
order = g.groupby("la_class").v.median().sort_values().index
fig, ax = plt.subplots(figsize=(7, 4))
ax.boxplot([g[g.la_class == k].v for k in order], vert=False, tick_labels=[f"{k} ({(g.la_class == k).sum()})" for k in order])
ax.set_xlabel("Bed days lost per discharge"); ax.set_title("Delays vary more within a council type than between types", loc="left", fontsize=11)
style(ax); fig.tight_layout(); fig.savefig(OUT / "03_delay_by_type.png", dpi=150); plt.close(fig)

# 4. Spend per person by council type (how much do similar councils differ?)
s = con.execute(f"SELECT la_class, asc_spend_per_person_gbp v FROM council_summary WHERE {OK}").df()
order = s.groupby("la_class").v.median().sort_values().index
fig, ax = plt.subplots(figsize=(7, 4))
ax.boxplot([s[s.la_class == k].v for k in order], vert=False, tick_labels=[f"{k} ({(s.la_class == k).sum()})" for k in order])
ax.set_xlabel("Adult social care spend per person (£)"); ax.set_title("Spend per person varies widely within each council type", loc="left", fontsize=11)
style(ax); fig.tight_layout(); fig.savefig(OUT / "04_spend_by_type.png", dpi=150); plt.close(fig)
print("r =", round(r, 3), "n =", len(c))

# 5. Does need explain delays? Delay against deprivation and against share aged 65+
n = con.execute(f"SELECT imd_avg_score i, pct_65_plus*100 a, bed_days_lost_per_discharge y FROM council_summary WHERE {OK}").df()
fig, axes = plt.subplots(1, 2, figsize=(9, 4), sharey=True)
for ax, col, lab in ((axes[0], "i", "Deprivation (IMD 2025 average score, higher = more deprived)"), (axes[1], "a", "Share of population aged 65+ (%)")):
    ax.scatter(n[col], n.y, c=BLUE, alpha=.6)
    m2, b2 = np.polyfit(n[col], n.y, 1); xs = np.array([n[col].min(), n[col].max()]); ax.plot(xs, m2 * xs + b2, c=RED)
    ax.set_xlabel(lab, fontsize=8); ax.set_title(f"r = {np.corrcoef(n[col], n.y)[0, 1]:.2f}", loc="left", fontsize=10); style(ax)
axes[0].set_ylabel("Bed days lost per discharge")
fig.suptitle("Neither deprivation nor age explains much of the variation in delays", x=0.06, ha="left", fontsize=11)
fig.tight_layout(); fig.savefig(OUT / "05_delay_vs_need.png", dpi=150); plt.close(fig)

# 6. Actual delay vs delay expected from the trusts a council's patients use
t = con.execute(f"""SELECT s.bed_days_lost_per_discharge y, e.expected_bed_days_per_discharge x
                    FROM council_summary s JOIN council_expected e USING (ons_code) WHERE {OK.replace('pct_', 's.pct_').replace('discharges >=', 's.discharges >=').replace('NOT spend', 'NOT s.spend')}""").df()
fig, ax = plt.subplots(figsize=(6, 5))
ax.scatter(t.x, t.y, c=BLUE, alpha=.6)
lim = [0, max(t.x.max(), t.y.max()) * 1.05]; ax.plot(lim, lim, c=GREY, ls="--", lw=1)
ax.set_xlim(lim); ax.set_ylim(lim); ax.set_aspect("equal")
ax.set_xlabel("Delay expected from the trusts its patients use\n(bed days lost per discharge)"); ax.set_ylabel("Council's actual delay")
ax.set_title(f"Which hospitals a council's patients use explains most of its delay (r = {np.corrcoef(t.x, t.y)[0, 1]:.2f})", loc="left", fontsize=9)
style(ax); fig.tight_layout(); fig.savefig(OUT / "06_trust_effect.png", dpi=150); plt.close(fig)
