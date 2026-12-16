# Verification D — Model Output & Preprocessing Audit

- **Checkpoint Verified:** `D:\Deforestation\backend\ai_training\unet_forest\runs\resnet34_unet_2021_spatial_v2\best.pt` (SHA-256 unchanged)
- **Normalization Verified:** `D:\Deforestation\backend\ai_training\unet_forest\normalization.json` (SHA-256 unchanged)
- **Status:** **PASS**

## Findings
1. **Checkpoint & Normalization Consistency:** `input_metadata_validation.json` confirms the exact SHA-256 of `best.pt` and `normalization.json` used in Phase G match the untouched on-disk files.
2. **Threshold Consistency:** Independent check of `prob_2020_01_22.tif` vs. `forest_mask_2020_01_22.tif` and `prob_2021_02_02.tif` vs. `forest_mask_2021_02_02.tif` confirms `prob >= 0.5` was applied identically on both dates (`threshold_05_consistent = true`).
3. **No Swapped Predictions / Alignment Verified:** Window-wide Pearson correlation between forest probability and NDVI is `r = 0.7737` (`2020` prob vs. `2020` NDVI) and `r = 0.8176` (`2021` prob vs. `2021` NDVI), compared to `r = 0.6957` cross-date (`2020` prob vs. `2021` NDVI), confirming predictions correspond to their respective dates with no array shift or transposition.
