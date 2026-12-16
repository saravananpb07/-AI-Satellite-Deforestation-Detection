# Temporal Reliability Audit Report (Phase C)

- **Audit Directory:** `D:\Deforestation\backend\ai_training\unet_forest\review_reports\temporal_reliability_audit_2026-12-06_214008`
- **Overall Reliability Classification:** **PARTIALLY RELIABLE**

---

## 1. Phase C1 – Verification of Previous Phase B Results
Independent recalculation from `geotiff_outputs/` and `change_regions.geojson` in `temporal_change_detection_2020_2021_2026-12-06_213555`:
- `potential_forest_loss_pixels`: `7,037` (matches `temporal_change_classification.tif`, `potential_forest_loss_mask.tif`, and `change_regions.geojson` sum = `7,037` px)
- `potential_forest_gain_pixels`: `6,864` (matches reported `6,864` px)
- `recalc_loss_ha` (`EPSG:32643`, `83.7944 m²/px`): `58.9661 ha` (GeoJSON per-region rounded sum: `58.9722 ha`, `0.0061 ha` rounding difference only)
- Top 5 GeoJSON regions (`LOSS-0526`, `LOSS-0512`, `LOSS-0520`, `LOSS-0008`, `LOSS-0097`): All 5 bounding boxes and `EPSG:4326` coordinates match the raster transform exactly.

## 2. Phase C2 – Radiometric Comparison (2020 `V1.0.0` vs. 2021 `V2.0.0`)
- `B04_Red`: `0.05236 → 0.05296` (`+1.16%`)
- `B03_Green`: `0.06631 → 0.06836` (`+3.09%`)
- `B02_Blue`: `0.04493 → 0.04692` (`+4.42%`)
- `B08_NIR`: `0.28999 → 0.29653` (`+2.26%`)
- **NDVI:** `0.6957 → 0.6966` (`+0.0009` mean shift; median `0.7513 → 0.7516`)

## 3. Phases C3, C4, C7 – Top 5 Regions & Provisional Classification
| Region ID | Area (ha / px) | Mean Prob Drop | NDVI Shift | Ret. @ 0.4 | Ret. @ 0.6 | Provisional Classification |
| --- | --- | --- | --- | --- | --- | --- |
| `LOSS-0526` | `1.6089` / `192` | `0.4647` | `-0.0634` | `58.9%` | `91.7%` | **HIGHER-CONFIDENCE CANDIDATE** |
| `LOSS-0512` | `1.4915` / `178` | `0.3014` | `-0.0042` | `52.2%` | `74.2%` | **UNCERTAIN CHANGE** |
| `LOSS-0520` | `1.4413` / `172` | `0.2016` | `+0.0567` | `25.6%` | `66.3%` | **UNCERTAIN CHANGE** |
| `LOSS-0008` | `1.2402` / `148` | `0.5683` | `-0.1823` | `50.7%` | `100.0%` | **HIGHER-CONFIDENCE CANDIDATE** |
| `LOSS-0097` | `1.2234` / `146` | `0.3217` | `-0.0307` | `49.3%` | `85.6%` | **UNCERTAIN CHANGE** |

## 4. Phase C9 – Explicit Technical Assessment Questions
1. **Are the 2020 and 2021 source composites sufficiently comparable?** Yes, globally (identical grid, scale `0.0001`, and nearly identical NDVI `0.6957` vs. `0.6966`), though processed under `V1.0.0` vs. `V2.0.0`.
2. **Are their radiometric distributions significantly different?** Minor shifts exist (`+4.42%` in Blue `B02`, `+3.09%` in Green `B03`), not large enough to break global comparability, but enough to perturb borderline pixels.
3. **Are the detected changes spatially coherent?** Partially — larger clusters (`LOSS-0008`, `LOSS-0526`) are spatially coherent, while many of the `556` small components (`279` < 5 px) are fragmented edge noise.
4. **Which regions remain stable across all thresholds?** All 5 top regions retain some pixels across `0.4`, `0.5`, and `0.6`, with `LOSS-0008` (`100%` at `0.6`, `50.7%` at `0.4`) and `LOSS-0526` (`91.7%` at `0.6`, `58.9%` at `0.4`) showing the strongest stability.
5. **Which regions show signs of seasonal or classification noise?** `LOSS-0520` (weak `0.2016` drop, `+0.0567` NDVI increase, `25.6%` retention at `0.4`) and `LOSS-0512` (`-0.0042` NDVI shift).
6. **Is cloud/shadow contamination assessable with available data?** No — no SCL or cloud-probability mask exists locally for either year.
7. **Is the reported 58.97 ha potential loss reliable?** Not as a confirmed deforestation total; near-symmetric gain (`57.52 ha`) and threshold sign-flipping indicate substantial boundary/classification noise in the aggregate `58.97 ha` figure.
8. **Can any region currently be described as a higher-confidence forest-loss candidate?** Yes — **`LOSS-0008`** and **`LOSS-0526`** are provisional **HIGHER-CONFIDENCE CANDIDATES** (strong probability drop, threshold stability, and negative NDVI shift), though still requiring verification.
9. **What additional evidence is required before issuing deforestation alerts?** Per-pixel SCL cloud/shadow masking, multi-date/SAR time series confirming persistent canopy removal, and human/high-resolution verification.
