# Preprocessing Compatibility Report (Phase G3)

- **Output Directory:** `D:\Deforestation\backend\ai_training\unet_forest\review_reports\phase_g_temporal_reevaluation_2026-12-06`

## 1. Source Code & Normalization Verification
- Verified against `unet_forest/model.py` and `unet_forest/normalization.py`:
  - **Band Order:** `B04 (Red), B03 (Green), B02 (Blue), B08 (Infrared)` — matches bands `1..4` of both Phase F GeoTIFFs (`band 5 = SCL`).
  - **Reflectance Scaling:** `0.0001` (`uint16 DN * 0.0001`), matching `normalization.json`.
  - **Frozen Normalization:** ImageNet RGB mean/std + training-split NIR mean/std (`normalization.json`, unmodified).
  - **Tiling:** Non-overlapping `256 × 256` tiles across the `512 × 512` grid, zeroing pixels excluded by the conservative `SCL` quality mask.

## 2. Single-Date L2A vs. Annual Median Reflectance
Single-date dry-season L2A observations (`2020-01-22`, `2021-02-02`) are compatible with the U-Net input pipeline, with expected seasonal/instantaneous reflectance differences relative to the 2020/2021 annual median composites (see `inference_metrics.json`).
