# Phase I — Five-Year Forest Persistence Analysis (`LOSS-0008`)

- **Output Directory:** `D:\Deforestation\backend\ai_training\unet_forest\review_reports\phase_i_five_year_persistence_2026-12-08`
- **Final Classification:** **`TEMPORARY / SEASONAL CHANGE`**

---

## 1. Per-Year `LOSS-0008` Results (`148` px, `1.2402 ha`)

| Year & Date | Grid | `SCL` Valid (`{4,5,6}`) | `2026` `SCL 0` Overlap | `SCL` Classes | Mean Forest Prob | Forest / Non-Forest (px) | Mean NDVI |
| --- | --- | --- | --- | --- | ---: | --- | ---: |
| `2020-01-22` | `512×512` | `148 / 148` (`100%`) | `0` | `4: 148` | `0.9997` | `148 / 0` (`0.0%` loss) | `0.7837` |
| `2021-02-02` | `512×512` | `148 / 148` (`100%`) | `0` | `4: 105, 5: 43` | `0.4193` | `40 / 108` (`72.97%` loss) | `0.4334` |
| `2022-01-06` | `512×540` | `148 / 148` (`100%`) | `0` | `4: 148` | `0.9492` | `148 / 0` (`0.0%` loss) | `0.5549` |
| `2025-01-22` | `512×540` | `148 / 148` (`100%`) | `0` | `4: 148` | `0.9971` | `148 / 0` (`0.0%` loss) | `0.7324` |
| `2026-01-22` | `512×540` | `148 / 148` (`100%`) | `0` | `4: 148` | `0.9723` | `148 / 0` (`0.0%` loss) | `0.6257` |

## 2. Persistence Summary
- **Common Valid Pixels Across All 5 Years:** `148 / 148` (`100%`; `0` overlap with `2026`'s `4,320` `SCL 0` nodata pixels).
- **Persistent Non-Forest (`2021 → 2026`):** **`0 / 148` px (`0.0000 ha`, `0.0%`)**.
- **Recovered After `2021`:** **`108 / 108` px (`100%` of the 2021 non-forest pixels)** returned to `SCL 4` Vegetation and `prob ≥ 0.949` in `2022`, `2025`, and `2026`.

## 3. Evidence & Limitations
- **Why `TEMPORARY / SEASONAL CHANGE`:** All `108` pixels that dipped on `2021-02-02` (slightly later in the dry season) returned to full forest classification (`148/148` px) in `2022-01-06`, `2025-01-22`, and `2026-01-22`, with NDVI rebounding from `0.4334` to `0.5549–0.7324`.
- **Alignment Limitation:** `2020` and `2021` lack the `28`-row northern buffer (`rows 0..27` of `512×540`); `2022`, `2025`, and `2026` used the validated Phase H2.1 6-tile Strategy B stitching on the `512×540` grid and were compared 1:1 on the common `512×512` footprint.
- **No Illegal Deforestation Claim:** Satellite evidence indicates temporary/seasonal vegetation or phenological variation in `2021-02-02`, not persistent deforestation.

## 4. Deliverables & Checksums
See [phase_i_temporal_results.json](file:///D:/Deforestation/backend/ai_training/unet_forest/review_reports/phase_i_five_year_persistence_2026-12-08/phase_i_temporal_results.json) for checkpoint (`best.pt`), normalization, input observation, and output raster/PNG SHA-256 checksums (`loss_0008_valid_obs_count_5yr.tif`, `loss_0008_persistent_loss_5yr.tif`, `loss_0008_5yr_rgb_strip.png`).
