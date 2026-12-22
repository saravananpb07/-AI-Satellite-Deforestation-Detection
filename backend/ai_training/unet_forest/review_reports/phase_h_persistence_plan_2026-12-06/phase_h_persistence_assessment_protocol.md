# Phase H – Persistence Assessment Protocol (`LOSS-0008`)

Evaluate `LOSS-0008` across `2020-01-22`, `2021-02-02`, and newly acquired `2022 / 2025 / 2026` dry-season observations using:
- Mean forest probability trajectory (`prob >= 0.5` non-forest fraction)
- Mean NDVI trajectory (`(B08 - B04) / (B08 + B04)`)
- `SCL` class transitions (`SCL 4` vs `SCL 5`, excluding `2, 7` and cloud/shadow)
- Spatial continuity (`104`-px core persistence) & common valid-pixel percentage

## Outcome Definitions
1. **PERSISTENT NON-FOREST:** Non-forest classification (`prob < 0.5`) and depressed NDVI persist across ≥ 2 later valid dry-season years (`2022+`) with ≥ 75% valid `LOSS-0008` coverage.
2. **POSSIBLE RECOVERY:** Forest probability rises back `≥ 0.5` and/or NDVI rebounds toward `2020` levels (`~0.75+`) in `2022–2026`.
3. **TEMPORARY / SEASONAL CHANGE:** Classification oscillates between forest and non-forest across dry-season dates without a consistent trend.
4. **INSUFFICIENT EVIDENCE:** Fewer than 2 usable post-2021 dates or `< 50%` valid `SCL` coverage over `LOSS-0008`.

*Note: Persistence of non-forest cover does not establish cause, land tenure, authorization, or illegality.*
