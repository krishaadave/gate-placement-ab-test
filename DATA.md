# Data

`cookie_cats.csv` is the public Cookie Cats A/B test dataset from Tactile Games, published on Kaggle as "Mobile Games AB Testing with Cookie Cats".

- Rows: 90,189 players (plus a header row)
- Columns: `userid`, `version` (`gate_30` or `gate_40`), `sum_gamerounds`, `retention_1`, `retention_7`
- Mirror used here: `https://raw.githubusercontent.com/sevvalnrdede/AB-Test-Analysis-Mobile-Game-Gate-Placement/main/cookie_cats.csv`
- sha256: `9f53027065840672e77303281289988371d4a6b67c7dcd3bd4e6306a2a263dc8`
- Captured: 28 December 2026

## Why this copy can be trusted

The mirror was checked against the published figures before use. Recomputing from it gives 44,700 players on `gate_30` and 45,489 on `gate_40`, day-1 retention 44.82% vs 44.23%, and day-7 retention 19.02% vs 18.20%. Those match the figures the dataset is normally reported with, so the file is the real one and not a modified copy.

The original is on Kaggle and needs a signed-in account to download, which is why a raw mirror is used in `download.sh`.
