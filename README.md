# Gate placement at level 30 vs level 40: an A/B readout on 90,189 players

A readout of a real mobile-game A/B test, written the way I would hand it to a product team: the question, the arithmetic, the result, the decision, and what the test could not tell us.

The data is Tactile Games' public Cookie Cats dataset: 90,189 players randomly split between a gate at level 30 (the version the game shipped with) and a gate at level 40. The analysis, the readout and the decision framing are mine. Everything below is computed from the CSV in `data/`, by `ab_readout.py`.

## Summary

- **Day-7 retention fell 0.82 points** with the gate at level 40: 19.02% to 18.20%, a **4.3% relative drop**, p = 0.0016, 95% interval −1.33 to −0.31 points.
- **Day-1 retention moved −0.59 points** (44.82% to 44.23%) and did not clear 95% (p = 0.074). At this sample size the test could only reliably detect a move of **0.93 points or more**, so day 1 is inconclusive rather than flat.
- **Engagement did not improve.** Median rounds played were 17 with the early gate and 16 with the late one; the difference is not meaningful (bootstrap 95% interval on the median difference: −1 to 0 rounds).
- **Decision: keep the gate at level 30.** The later gate costs day-7 retention and buys nothing measurable in play.
- Two things in the test itself would have stopped me shipping this readout without a caveat: the **split is not 50/50** (44,700 vs 45,489, p = 0.009 on a sample-ratio check), and the test was **not powered for a half-point question**.

![Retention by arm, with 95% Wilson intervals](fig-retention_by_arm.svg)

## The question

Cookie Cats puts a gate in front of the player: they cannot continue past a level until they wait or pay. The gate is a monetisation lever and a retention lever at once, because some players who hit a wall leave for good.

The team moved the gate from level 30 to level 40. The question the test had to answer:

> Does moving the first gate later keep more players, or lose them?

The reason to think it might help: a player who reaches level 40 has played more of the game, so the gate meets someone more invested, and more of them may pay. The reason to think it might hurt: level 40 takes longer to reach, and a player who leaves before then never sees a gate at all, so the change is invisible to them while the players who do reach it are pushed harder.

That is a genuine trade, and it is measurable.

## The data

| | Gate at level 30 (control) | Gate at level 40 (variant) |
| --- | --- | --- |
| Players | 44,700 | 45,489 |
| Day-1 retention | 44.82% | 44.23% |
| Day-7 retention | 19.02% | 18.20% |
| Median rounds in 14 days | 17 | 16 |

One row per player, five columns: user id, which gate, rounds played in the first 14 days, and whether they came back on day 1 and day 7. 4.4% of players played zero rounds, which is normal for a first-session dataset and worth knowing before reading the retention numbers: those players cannot retain.

Source, row count and checksum are in [`DATA.md`](DATA.md).

## The method

Two-proportion z-test on each retention metric, with the arithmetic shown so it can be checked by hand.

**Day-7 retention.** Control 8,502 of 44,700 = 0.190201. Variant 8,279 of 45,489 = 0.182000.

Pooled proportion: p = (8,502 + 8,279) / (44,700 + 45,489) = 16,781 / 90,189 = **0.186065**

Standard error of the difference: SE = √(p(1−p)(1/n₁ + 1/n₂)) = √(0.186065 × 0.813935 × (1/44,700 + 1/45,489)) = **0.002592**

z = (0.182000 − 0.190201) / 0.002592 = **−3.164**

Two-sided p = **0.0016**. Chi-square on the same 2×2 table: 10.01, p = 0.0016, which is the same test for two groups and agrees, as it should.

95% interval for the difference, using the standard error of the difference (0.002592): −0.008201 ± 1.96 × 0.002592 = **−0.01328 to −0.00312**, i.e. −1.33 to −0.31 points.

**Day-1 retention.** 44.8188% vs 44.2283%, difference −0.5905 points, SE 0.003310, z = −1.784, two-sided p = **0.074**. 95% interval −1.24 to +0.06 points: it includes zero, and it also includes a half-point loss.

![Change in retention with its 95% interval](fig-difference_ci.svg)

Per-arm intervals are Wilson score intervals, which behave better than the normal approximation at these rates.

## What the test could and could not detect

A non-significant result is not the same as no effect. The useful number is the smallest effect the test was built to see.

At the observed sample sizes, 80% power and a two-sided 5% bar:

| Metric | Smallest detectable effect |
| --- | --- |
| Day-1 retention (baseline 44.8%) | 0.93 points |
| Day-7 retention (baseline 19.0%) | 0.73 points |

The observed day-1 move was 0.59 points, **below what the test was built to detect**. For that move to have cleared 95%, the test would have needed about **111,000 players per arm** instead of 45,000.

So the honest read of day 1 is "no verdict", not "no effect". Day 7 is a verdict, because the effect was larger than the test's floor and it cleared the bar.

## Engagement, as a guardrail

Retention is the metric that matters, but a change that lifts retention while crushing play is not a win. Rounds played in the first 14 days:

| | Mean | Median | Max |
| --- | --- | --- | --- |
| Gate at level 30 | 52.46 | 17 | 49,854 |
| Gate at level 40 | 51.30 | 16 | 2,640 |

The means are not usable as they stand: one player in the control arm played 49,854 rounds, which alone adds about 1.1 rounds to that arm's mean. Median is the honest summary, and the bootstrap interval on the median difference runs from −1 to 0 rounds. Mann-Whitney U on the full distributions: p = 0.050.

![Rounds played, cumulative share](fig-rounds_ecdf.svg)

The two curves sit on top of each other across the whole range, so the later gate did not change how much people played. It only changed whether they came back.

## Two problems with the test itself

**The split is not 50/50.** 44,700 against 45,489 is a 1.7% imbalance. A sample-ratio check on those counts gives chi-square 6.90, p = 0.009. That is below a conventional 0.01 alarm and worth naming: it usually means the assignment or the logging dropped some players, and if the loss is not random it can bias the readout. At this size the bias on a 0.8-point result is small, but I would not run a second test without finding out why the split is uneven.

**Two metrics, one decision, no pre-registered primary.** Day 1 and day 7 are correlated, and reading both at 95% invites picking the one that looks better. The readout above is only defensible because day 7 is the metric the decision turns on and it is the one that cleared the bar. A pre-registered primary metric would have made that explicit before the data arrived, not after.

## The decision

**Keep the gate at level 30.**

The later gate loses 0.82 points of day-7 retention on 45,000 players per arm. Scaled to 100,000 new players, that is roughly **820 fewer players returning on day 7** for no gain in play. Nothing in the engagement guardrail offsets it.

If the team wanted to test the monetisation theory behind the change, the next test should be a different one: gate placement affects who reaches the gate, so the payment question needs revenue per player in the readout, which this dataset does not carry. Testing placement without revenue cannot answer whether the trade was worth it; it can only answer whether retention moved.

## What this does not show

- **This is not my company's data.** It is Tactile Games' public dataset. I did not design or run this test; I read it out. The value here is the readout discipline: the arithmetic, the power question, the guardrail, the sample-ratio check, and the decision.
- **No revenue, no payer conversion.** The dataset has no purchase data, so the monetisation half of the trade is unmeasured. That is a real limit on the decision, not a detail.
- **A 14-day window.** Day-30 and day-90 retention are unknown, so a slow-burn effect in either direction would not appear here.
- **One game, one gate, one market.** Nothing here transfers to another product without its own test.
- **The outlier is left in.** One player with 49,854 rounds is almost certainly a bot or a logging fault. I report medians rather than trimming, so the reader can see the effect rather than my judgement about it.

## Reproduce

```bash
pip install pandas numpy scipy matplotlib
bash download_data.sh          # fetches the CSV and checks its sha256
python3 ab_readout.py # tables and readout.json
python3 figures.py    # the three figures
```

## Files

The repository is flat: every file sits at the root, so the whole project is one commit and every link above resolves.

- `download_data.sh`, `DATA.md` — where the data comes from, row count, checksum
- `ab_readout.py` — every number in this readme
- `figures.py` — the three figures
- `results-metrics.csv` — per-metric result table
- `results-readout.json` — the full readout, including the sample-ratio check and the guardrail
