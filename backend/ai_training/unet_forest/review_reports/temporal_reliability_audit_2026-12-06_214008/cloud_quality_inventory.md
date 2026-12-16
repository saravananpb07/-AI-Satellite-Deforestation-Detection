# Cloud, Haze & Shadow Quality Inventory (Phase C5)

- **Audit Directory:** `D:\Deforestation\backend\ai_training\unet_forest\review_reports\temporal_reliability_audit_2026-12-06_214008`

## 1. Local Quality Data Inventory
Inspected `D:\Deforestation\backend\ai_training\source_data\` and `D:\Deforestation\backend\ai_training\unet_forest\`:
- `sentinel2_rgbnir_2020_N11E076.tif`: 4 bands (`B04, B03, B02, B08`), `nodata = 0.0`. **No SCL, cloud probability, or QA band.**
- `sentinel2_rgbnir_2021_N11E076.tif`: 4 bands (`B04, B03, B02, B08`), `nodata = 0.0`. **No SCL, cloud probability, or QA band.**
- `training_config.json`: Explicitly records `"cloud_mask": {"available": false, "validity_semantics": "nodata-only"}`.

## 2. Assessment
- **Cloud/Shadow Mask Availability:** **Unavailable** for both 2020 and 2021.
- **Implication:** `DN > 0` only excludes missing/nodata pixels (`0` invalid pixels in the `512 × 512` window). It does **not** eliminate residual cloud haze, thin cirrus, or cloud/topographic shadows.
- **Note on Blue Band (`B02`):** Mean `B02` reflectance shifted `+4.42%` (`0.04493 → 0.04692`) from 2020 (`V1.0.0`) to 2021 (`V2.0.0`), consistent with minor atmospheric/haze or compositing differences.
