#!/usr/bin/env python3
"""
Readout of the Cookie Cats gate-placement test.

Data: cookie_cats.csv, 90,189 players, from the public Kaggle dataset
"Mobile Games AB Testing with Cookie Cats" (Tactile Games). Each row is one
player: which gate they got, rounds played in the first 14 days, and whether
they came back on day 1 and day 7.

Control is gate_30 (the gate the game shipped with, at level 30).
Variant is gate_40 (the gate moved to level 40).

Everything here is computed from the CSV. Nothing is hand-entered.
"""
import json
import numpy as np
import pandas as pd
from scipy import stats

ALPHA = 0.05
rng = np.random.default_rng(7)

df = pd.read_csv("data/cookie_cats.csv")
df["retention_1"] = df["retention_1"].astype(str).str.upper().eq("TRUE")
df["retention_7"] = df["retention_7"].astype(str).str.upper().eq("TRUE")

control = df[df.version == "gate_30"]
variant = df[df.version == "gate_40"]
n1, n2 = len(control), len(variant)


def wilson(k, n, z=1.959963985):
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return centre - half, centre + half


def two_prop(k1, n1, k2, n2):
    p1, p2 = k1 / n1, k2 / n2
    p = (k1 + k2) / (n1 + n2)
    se_pooled = np.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    z = (p2 - p1) / se_pooled
    pval = 2 * (1 - stats.norm.cdf(abs(z)))
    se_unpooled = np.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    diff = p2 - p1
    lo, hi = diff - 1.959963985 * se_unpooled, diff + 1.959963985 * se_unpooled
    chi2 = z * z
    chi2_p = 1 - stats.chi2.cdf(chi2, 1)
    return dict(p1=p1, p2=p2, diff=diff, rel_lift=diff / p1, z=z, p_value=pval,
                ci_lo=lo, ci_hi=hi, se_unpooled=se_unpooled, chi2=chi2, chi2_p=chi2_p)


def mde(p, n1, n2, alpha=ALPHA, power=0.80):
    """Smallest absolute lift detectable with the observed sample, two-sided."""
    z_a = stats.norm.ppf(1 - alpha / 2)
    z_b = stats.norm.ppf(power)
    return (z_a + z_b) * np.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))


def required_n(p, mde_abs, alpha=ALPHA, power=0.80):
    z_a = stats.norm.ppf(1 - alpha / 2)
    z_b = stats.norm.ppf(power)
    p2 = p + mde_abs
    return ((z_a * np.sqrt(2 * p * (1 - p)) + z_b * np.sqrt(p * (1 - p) + p2 * (1 - p2))) ** 2) / mde_abs ** 2


rows = []
for metric, label in [("retention_1", "Day-1 retention"), ("retention_7", "Day-7 retention")]:
    k1, k2 = int(control[metric].sum()), int(variant[metric].sum())
    r = two_prop(k1, n1, k2, n2)
    lo1, hi1 = wilson(k1, n1)
    lo2, hi2 = wilson(k2, n2)
    rows.append(dict(metric=label, metric_key=metric,
                     control_n=n1, control_hits=k1, control_rate=r["p1"],
                     control_ci_lo=lo1, control_ci_hi=hi1,
                     variant_n=n2, variant_hits=k2, variant_rate=r["p2"],
                     variant_ci_lo=lo2, variant_ci_hi=hi2,
                     abs_lift_pp=r["diff"] * 100, rel_lift_pct=r["rel_lift"] * 100,
                     z=r["z"], p_value=r["p_value"],
                     diff_ci_lo_pp=r["ci_lo"] * 100, diff_ci_hi_pp=r["ci_hi"] * 100,
                     chi2=r["chi2"], chi2_p=r["chi2_p"],
                     mde_pp_80=mde(r["p1"], n1, n2) * 100))

metrics = pd.DataFrame(rows)
metrics.to_csv("analysis/results/metrics.csv", index=False)

# sample ratio mismatch on the 50/50 split
n = n1 + n2
srm = stats.chisquare([n1, n2], [n / 2, n / 2])

# guardrail: engagement, in rounds played over the first 14 days
g = df.groupby("version")["sum_gamerounds"]
guardrail = g.agg(["count", "mean", "median", "std", "max"]).round(2)
mw = stats.mannwhitneyu(control.sum_gamerounds, variant.sum_gamerounds, alternative="two-sided")

# bootstrap the median difference (10,000 resamples)
a = control.sum_gamerounds.to_numpy()
b = variant.sum_gamerounds.to_numpy()
diffs = np.empty(10000)
for i in range(10000):
    diffs[i] = np.median(rng.choice(b, len(b), replace=True)) - np.median(rng.choice(a, len(a), replace=True))
med_lo, med_hi = np.percentile(diffs, [2.5, 97.5])

# how much of the mean is one player
top = df.loc[df.sum_gamerounds.idxmax()]
mean_with = df.sum_gamerounds.mean()
mean_without = df.drop(top.name).sum_gamerounds.mean()

share_zero = (df.sum_gamerounds == 0).mean()

# What sample the day-1 result would have needed for the observed lift to clear 95%
d1 = metrics[metrics.metric_key == "retention_1"].iloc[0]
n_needed_d1 = required_n(d1.control_rate, abs(d1.abs_lift_pp) / 100)

out = {
    "players_total": int(n),
    "players_control": int(n1),
    "players_variant": int(n2),
    "srm_chi2": round(float(srm.statistic), 3),
    "srm_p": round(float(srm.pvalue), 4),
    "share_played_zero_rounds": round(float(share_zero), 4),
    "metrics": metrics.round(6).to_dict(orient="records"),
    "guardrail_rounds": guardrail.to_dict(),
    "guardrail_mannwhitney_p": float(mw.pvalue),
    "median_rounds_control": float(np.median(a)),
    "median_rounds_variant": float(np.median(b)),
    "median_diff_bootstrap_ci": [float(med_lo), float(med_hi)],
    "mean_rounds_with_outlier": float(mean_with),
    "mean_rounds_without_outlier": float(mean_without),
    "outlier_rounds": int(top.sum_gamerounds),
    "outlier_arm": str(top.version),
    "day1_n_needed_per_arm_for_observed_lift": float(n_needed_d1),
}
with open("analysis/results/readout.json", "w") as f:
    json.dump(out, f, indent=2)

pd.DataFrame({"version": ["gate_30", "gate_40"],
              "players": [n1, n2],
              "day1_retention": [metrics.iloc[0].control_rate, metrics.iloc[0].variant_rate],
              "day7_retention": [metrics.iloc[1].control_rate, metrics.iloc[1].variant_rate],
              "median_rounds": [float(np.median(a)), float(np.median(b))],
              "mean_rounds": [float(a.mean()), float(b.mean())]}).to_csv(
    "analysis/results/arms.csv", index=False)

print(json.dumps(out, indent=2))
