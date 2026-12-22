# Phase D – Multi-Date Forest-Loss Verification Report

- **Output Directory:** `D:\Deforestation\backend\ai_training\unet_forest\review_reports\multi_date_verification_2026-12-06_214439`
- **Final Classification:** **INSUFFICIENT TEMPORAL EVIDENCE**

---

## 1. Phase D1 – Local Satellite Data Inventory
A recursive inventory of `D:\Deforestation\backend\data` and `D:\Deforestation\backend\ai_training` found:
- **Sentinel-2 Individual Acquisitions:** **0** (only two annual median L2A composites exist: `sentinel2_rgbnir_2020_N11E076.tif` and `sentinel2_rgbnir_2021_N11E076.tif`).
- **Sentinel-2 SCL / Cloud-Shadow Masks:** **None**.
- **Sentinel-1 SAR (GRD / VV / VH):** **None**.
- **Supporting Data:** `worldcover_2020_N09E075.tif`, `worldcover_2021_N09E075.tif`, and `hansen_lossyear_20N070E.tif` (~30 m resolution; `0` = no loss recorded across 100% of `LOSS-0008` and `LOSS-0526` bounding boxes).

Per Phase D protocol, multi-date verification stopped after D1 & D2 because no individual multi-date observations exist locally.

## 2. Phase D2 – Region Geometry Verification (`change_regions.geojson`)
- **`LOSS-0008`:** `1.2402 ha` (`148` px), valid Polygon, centroid `(11.52085°N, 76.515349°E)`, bounds `(76.514583, 11.520250, 76.516500, 11.521333)` (`EPSG:4326`), raster bbox `col [6175, 6198), row [5744, 5757)`.
- **`LOSS-0526`:** `1.6089 ha` (`192` px), valid Polygon, centroid `(11.481787°N, 76.501907°E)`, bounds `(76.500917, 11.480500, 76.502750, 11.483000)` (`EPSG:4326`), raster bbox `col [6011, 6033), row [6204, 6234)`.

## 3. Phase D11 – Explicit Technical Questions
1. **Were additional Sentinel-2 observations found locally?** No — only the 2020 and 2021 annual median composites exist.
2. **How many usable observation dates are available?** `0` individual dated acquisitions (`2` annual composites only).
3. **Are SCL/cloud-shadow quality layers available?** No.
4. **Does `LOSS-0008` show persistent forest-cover reduction?** Cannot be verified without post-2021/multi-date acquisitions (`INSUFFICIENT EVIDENCE`).
5. **Does `LOSS-0526` show persistent forest-cover reduction?** Cannot be verified without post-2021/multi-date acquisitions (`INSUFFICIENT EVIDENCE`).
6. **Are the NDVI changes persistent?** Unknown — only 2020 vs. 2021 annual composites exist locally.
7. **Is there evidence of temporary seasonal vegetation changes?** Cannot be separated from persistent change using two annual composites alone.
8. **Is suitable Sentinel-1 SAR data available?** No.
9. **Does SAR provide supporting evidence?** No (unavailable locally).
10. **Which regions deserve further investigation?** Both `LOSS-0008` and `LOSS-0526` remain priority candidates from Phase C.
11. **What additional satellite observations are required?** See `recommended_next_steps.md` for exact bands, AOI bounds, and date ranges.
12. **Can either region be considered sufficiently supported for a human verification workflow?** Only as **priority candidates for external imagery check**, not as verified persistent loss.
