#!/usr/bin/env python3
"""Figures for the gate-placement readout. Light, print-friendly, SVG out."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

INK = "#1f2328"
MUTED = "#5b6570"
GRID = "#e3e6ea"
CONTROL = "#5f8a95"
VARIANT = "#c69b7b"

plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white",
    "font.family": "DejaVu Sans", "font.size": 9,
    "axes.edgecolor": GRID, "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False,
})

m = pd.read_csv("analysis/results/metrics.csv")
df = pd.read_csv("data/cookie_cats.csv")

# 1. retention by arm with 95% Wilson intervals
fig, ax = plt.subplots(figsize=(6.4, 3.6))
x = np.arange(2)
w = 0.34
for i, (arm, colour, label) in enumerate([
        ("control", CONTROL, "Gate at level 30 (control)"),
        ("variant", VARIANT, "Gate at level 40 (variant)")]):
    rate = m[f"{arm}_rate"] * 100
    lo = m[f"{arm}_ci_lo"] * 100
    hi = m[f"{arm}_ci_hi"] * 100
    bars = ax.bar(x + (i - 0.5) * w, rate, w, color=colour, label=label, zorder=3)
    ax.errorbar(x + (i - 0.5) * w, rate, yerr=[rate - lo, hi - rate], fmt="none",
                ecolor=INK, elinewidth=1, capsize=3, zorder=4)
    for b, r in zip(bars, rate):
        ax.text(b.get_x() + b.get_width() / 2, r + 1.9, f"{r:.2f}%", ha="center",
                fontsize=9, color=INK)
ax.set_xticks(x, ["Day-1 retention", "Day-7 retention"])
ax.set_ylim(0, 55)
ax.set_ylabel("Share of players who returned")
ax.yaxis.grid(True, color=GRID, linewidth=0.8, zorder=0)
ax.set_axisbelow(True)
ax.legend(frameon=False, loc="upper right", fontsize=8)
ax.set_title("Retention by arm, with 95% Wilson intervals", loc="left", color=INK, fontsize=11)
fig.tight_layout()
for ext in ("svg", "png"):
    fig.savefig(f"figures/retention_by_arm.{ext}", dpi=200)
plt.close(fig)

# 2. the difference, with its 95% interval
fig, ax = plt.subplots(figsize=(6.4, 2.9))
labels = ["Day-7 retention", "Day-1 retention"]
rows = m.set_index("metric_key").loc[["retention_7", "retention_1"]]
y = np.arange(len(rows))
ax.axvline(0, color=MUTED, linewidth=1, zorder=2)
for i, (_, r) in enumerate(rows.iterrows()):
    colour = CONTROL if r.p_value < 0.05 else VARIANT
    ax.plot([r.diff_ci_lo_pp, r.diff_ci_hi_pp], [i, i], color=colour, linewidth=2.6, zorder=3)
    ax.plot(r.abs_lift_pp, i, "o", color=colour, markersize=7, zorder=4)
    ax.text(r.diff_ci_lo_pp - 0.08, i, f"{r.abs_lift_pp:+.2f} pp, p = {r.p_value:.3f}",
            ha="right", va="center", fontsize=8.5, color=INK)
ax.set_yticks(y, labels)
ax.set_ylim(-0.6, 1.6)
ax.set_xlim(-2.2, 0.6)
ax.set_xlabel("Change in retention for the level-40 gate, percentage points (95% interval)")
ax.xaxis.grid(True, color=GRID, linewidth=0.8, zorder=0)
ax.set_axisbelow(True)
ax.set_title("Moving the gate to level 40 cost day-7 retention", loc="left", fontsize=11, color=INK)
fig.tight_layout()
for ext in ("svg", "png"):
    fig.savefig(f"figures/difference_ci.{ext}", dpi=200)
plt.close(fig)

# 3. rounds played, cumulative share, log x
fig, ax = plt.subplots(figsize=(6.4, 3.4))
bins = np.unique(np.round(np.logspace(0, np.log10(3000), 60)))
for version, colour, label in [("gate_30", CONTROL, "Gate at level 30"),
                               ("gate_40", VARIANT, "Gate at level 40")]:
    v = np.sort(df.loc[df.version == version, "sum_gamerounds"].to_numpy())
    share = np.arange(1, len(v) + 1) / len(v)
    ax.plot(v, share * 100, color=colour, linewidth=1.6, label=label)
ax.set_xscale("log")
ax.set_xlim(1, 3000)
ax.set_ylim(0, 100)
ax.set_xlabel("Rounds played in the first 14 days (log scale)")
ax.set_ylabel("Share of players at or below")
ax.yaxis.grid(True, color=GRID, linewidth=0.8)
ax.set_axisbelow(True)
ax.legend(frameon=False, loc="lower right", fontsize=8)
ax.set_title("The two arms played almost identically: median 17 vs 16 rounds",
             loc="left", fontsize=11, color=INK)
fig.tight_layout()
for ext in ("svg", "png"):
    fig.savefig(f"figures/rounds_ecdf.{ext}", dpi=200)
plt.close(fig)
print("figures written")
