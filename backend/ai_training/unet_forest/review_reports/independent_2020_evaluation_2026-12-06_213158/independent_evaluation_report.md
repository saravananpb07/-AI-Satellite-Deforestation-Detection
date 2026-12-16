# Independent 2020 U-Net Evaluation Report — Phase A

- **Evaluation Directory:** `D:\Deforestation\backend\ai_training\unet_forest\review_reports\independent_2020_evaluation_2026-12-06_213158`
- **Evaluated At (UTC):** `2026-12-06T16:01:58.986144+00:00`
- **Final Assessment:** **PARTIALLY VALIDATED**

---

## 1. Input & Checkpoint Information

- **Input Sample:** `D:\Deforestation\backend\ai_training\unet_forest\review_reports\real_satellite_unet_validation_2026-12-06_212604\sample_2020_rgbnir_512x512.tif`
  - Source: `D:\Deforestation\backend\ai_training\source_data\sentinel2_rgbnir_2020_N11E076.tif` (ESA WorldCover 2020 Sentinel-2 median L2A RGBNIR composite, bands `B04, B03, B02, B08`, `EPSG:4326`, ~10 m resolution)
  - Window: `512 × 512` pixels (`col [5744, 6256)`, `row [5744, 6256)`)
- **Predicted Mask:** `D:\Deforestation\backend\ai_training\unet_forest\review_reports\real_satellite_unet_validation_2026-12-06_212604\forest_cover_mask_512x512.tif` (threshold `0.5`, frozen `normalization.json`)
- **Model Checkpoint:** `D:\Deforestation\backend\ai_training\unet_forest\runs\resnet34_unet_2021_spatial_v2\best.pt` (`ResNet34UNet`, `epoch_completed = 30`, 2021 validation IoU `0.8214414178536886`)

## 2. Reference Dataset Information

- **Reference Product:** `D:\Deforestation\backend\ai_training\source_data\worldcover_2020_N09E075.tif`
  - Title: ESA WorldCover product at 10m resolution for year 2020 (`V1.0.0`)
  - CRS & Resolution: `EPSG:4326`, `8.333333333333333e-05` deg (~10 m), `36000 × 36000` (`75°E–78°E`, `9°N–12°N`), `uint8`, `nodata = 0`
  - Alignment: Nearest-neighbour resampling (`Resampling.nearest`) onto the exact `512 × 512` `EPSG:4326` grid of `forest_cover_mask_512x512.tif`
  - Forest Class Definition: **Class 10 (`Tree cover`)** — matching the U-Net training target (`ESA WorldCover 2021 class 10`).
  - Window Land-Cover Distribution: Class 10 (Tree cover): `225,655`; Class 20 (Shrubland): `5`; Class 30 (Grassland): `17,599`; Class 40 (Cropland): `1,410`; Class 50 (Built-up): `15,143`; Class 60 (Bare/sparse vegetation): `2,332`.

## 3. Evaluation Metrics

- **Valid Evaluation Pixels:** `262,144` | **Excluded Pixels:** `0`

| Metric | Value |
| --- | --- |
| **IoU** | `0.9210557603138747` (`92.11%`) |
| **Dice / F1-score** | `0.9589058051739077` (`95.89%`) |
| **Precision** | `0.9565504985249307` (`95.66%`) |
| **Recall** | `0.9612727393587556` (`96.13%`) |
| **Overall Pixel Accuracy** | `0.9290771484375` (`92.91%`) |
| **Reference Forest Cover** | `86.08%` (`225,655` px) |
| **Predicted Forest Cover** | `86.51%` (`226,769` px) |
| **Absolute Forest-Cover Diff** | `0.42%` (`+1,114` px) |

**Confusion Matrix:** `TP = 216,916`, `FP = 9,853`, `FN = 8,739`, `TN = 26,636`

## 4. Visual Comparison Outputs (`visual_comparison/`)

- `01_sentinel2_rgb.png` — Original 2020 Sentinel-2 RGB preview
- `02_predicted_unet_mask.png` — Predicted U-Net forest mask (`threshold = 0.5`)
- `03_reference_worldcover_2020_mask.png` & `.tif` — Aligned ESA WorldCover 2020 class 10 forest mask
- `04_prediction_vs_reference_overlay.png` — TP (green), FP (red), FN (cyan) over dimmed RGB
- `05_false_positives.png` — False-positive pixels (`9,853` px)
- `06_false_negatives.png` — False-negative pixels (`8,739` px)

## 5. Limitations & Audit Findings

1. **Reference Product, Not Ground Truth:** ESA WorldCover 2020 is a satellite-derived land-cover product (derived from 2020 Sentinel-2 / Sentinel-1 observations), not independent field/LiDAR ground truth. It shares underlying 2020 Sentinel-2 observations with the input composite.
2. **Not Spatially Independent Out-of-Region:** As documented in `spatial_independence_audit.md`, the `512 × 512` sample is temporally separated (2020 vs. 2021) and has 0 overlap with the 1,540 training patches, but lies inside the same `N11E076` tile and overlaps the 2021 validation/buffer region.
3. **Static Tree-Cover Only:** Evaluates single-date tree-cover segmentation, not deforestation change detection.
4. **No Failed Checks:** CRS, resolution, grid alignment, nodata handling, and radiometric scaling all passed.

## 6. Final Assessment

**PARTIALLY VALIDATED** — Alignment, metric computation, and visual comparison succeeded with strong agreement (`IoU = 0.9211`, `Dice = 0.9589`, `0.42%` forest-cover difference), but the evaluation is constrained by (a) using ESA WorldCover 2020 rather than independent field ground truth, and (b) geographic proximity/overlap within the `N11E076` tile.
