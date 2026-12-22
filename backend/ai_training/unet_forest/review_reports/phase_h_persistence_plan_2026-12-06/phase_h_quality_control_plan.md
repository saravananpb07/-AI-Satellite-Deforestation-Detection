# Phase H – Quality Control & Comparability Plan

1. **Grid & Geometry:** Enforce the exact Phase F/G `512 × 512` `EPSG:4326` grid (`[76.47866666666667, 11.478666666666665, 76.52133333333333, 11.521333333333333]`) and exact `LOSS-0008` geometry (`148` px, `1.2402 ha`, northern edge `row 5744`).
2. **Radiometry & Preprocessing:** `uint16` `B04, B03, B02, B08` scaled by `0.0001`, normalized with frozen `normalization.json` across `256 × 256` tiles, evaluated with unchanged `best.pt` at threshold `0.5` (with `0.4/0.6` sensitivity reported separately).
3. **SCL Quality Masking:** Exclude `{0, 1, 3, 8, 9, 10, 11}` and `DN == 0`; track `SCL 2` (Dark area) and `SCL 7` (Unclassified) separately; compute common valid-pixel intersection across all usable dates.
4. **Interpretation Guardrail:** `SCL 5` (Non-vegetated) alone does not prove deforestation or illegal activity.
