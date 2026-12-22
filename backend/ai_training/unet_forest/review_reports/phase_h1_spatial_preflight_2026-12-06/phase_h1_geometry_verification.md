# Phase H1 – `LOSS-0008` Authoritative Geometry Verification

- **Authoritative Source:** `D:\Deforestation\backend\ai_training\unet_forest\review_reports\temporal_change_detection_2020_2021_2026-12-06_213555\change_regions.geojson`
- **Feature ID:** `LOSS-0008` (used in Phase G and Phase G2)
- **Geometry Type:** `Polygon` (`5` vertices, closed, `is_valid = true`, `has_holes = false`, single-part)
- **CRS:** `EPSG:4326`
- **Bounds (`EPSG:4326`):** `West = 76.51458333333333`, `South = 11.520249999999999`, `East = 76.51650000000001`, `North = 11.521333333333333`
- **Centroid:** `11.520850°N, 76.515349°E`
- **Area & Pixel Reconciliation:**
  - `change_regions.geojson` stores the axis-aligned bounding-box polygon (`23 × 13 = 299` px = `2.5054 ha` in `EPSG:32643`).
  - The actual `LOSS-0008` connected-component mask inside `potential_forest_loss_mask.tif` has **`148` pixels = `1.2402 ha`** (`83.7944 m²/px`), matching Phase G2 (`loss_0008_independent_assessment.json`).
