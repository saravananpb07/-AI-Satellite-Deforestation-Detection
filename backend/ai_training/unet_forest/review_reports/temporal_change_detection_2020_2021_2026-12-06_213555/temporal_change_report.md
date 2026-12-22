# Temporal Deforestation Detection Report (2020–2021)

- **Execution Timestamp (UTC):** `2026-12-06T16:05:57.865170+00:00`
- **Output Directory:** `D:\Deforestation\backend\ai_training\unet_forest\review_reports\temporal_change_detection_2020_2021_2026-12-06_213555`
- **Final Classification:** **PARTIALLY EXECUTED**

---

## 1. Input & Model Verification
- **2020 Source:** `D:\Deforestation\backend\ai_training\source_data\sentinel2_rgbnir_2020_N11E076.tif` (`V1.0.0`, `2020-01-01` to `2020-12-31`)
- **2021 Source:** `D:\Deforestation\backend\ai_training\source_data\sentinel2_rgbnir_2021_N11E076.tif` (`V2.0.0`, `2021-01-01` to `2021-12-31`)
- **Grid Compatibility:** Identical `12000 × 12000`, `EPSG:4326`, `res = 8.333333333333333e-05` deg, `4` bands (`B04, B03, B02, B08`), `uint16`, `scales = [0.0001]*4`, `offsets = [0.0]*4`, `nodata = 0.0`.
- **Study Window:** `512 × 512` (`col [5744, 6256)`, `row [5744, 6256)`, bounds `[76.478667, 11.478667, 76.521333, 11.521333]`).
- **Model Checkpoint:** `D:\Deforestation\backend\ai_training\unet_forest\runs\resnet34_unet_2021_spatial_v2\best.pt` (`ResNet34UNet`, `epoch_completed = 30`, `best_iou = 0.8214414178536886`).
- **Normalization:** Frozen `D:\Deforestation\backend\ai_training\unet_forest\normalization.json` (`reflectance_scale = 0.0001`).

## 2. Projected Area & Temporal Change Results (`EPSG:32643`, Threshold `0.5`)
- **Projected CRS:** `EPSG:32643` (WGS 84 / UTM zone 43N) — `pixel_area = 83.7944 m²` (`0.00837944 ha`)
- **Valid / Invalid Pixels:** `262,144` valid in both years (`0` invalid)
- **2020 Forest Cover:** `86.51%` (`226,769` px = `1,900.197 ha`; matches previous 2020 validation mask: `true`)
- **2021 Forest Cover:** `86.44%` (`226,596` px = `1,898.747 ha`)
- **Stable Forest:** `219,732` px (`1,841.231 ha`)
- **Stable Non-Forest:** `28,511` px (`238.906 ha`)
- **Gross Potential Forest Loss:** `7,037` px = **`58.9661 ha`**
- **Gross Potential Forest Gain:** `6,864` px = **`57.5165 ha`**
- **Net Forest-Cover Change:** **`-1.4496 ha`** (`-0.08%` relative to 2020 forest cover)

## 3. Threshold Sensitivity
| Threshold | 2020 Cover (%) | 2021 Cover (%) | Potential Loss (ha) | Potential Gain (ha) | Net Change (ha) |
| --- | --- | --- | --- | --- | --- |
| `0.4` | `88.78%` | `89.11%` | `46.8997` | `54.0893` | `+7.1896` |
| `0.5` | `86.51%` | `86.44%` | `58.9661` | `57.5165` | `-1.4496` |
| `0.6` | `83.93%` | `83.32%` | `73.5715` | `60.0136` | `-13.5579` |

## 4. Top Connected Potential Forest-Loss Regions (`change_regions.geojson`, MMU = 5 px)
Total connected regions: `556` (`277` ≥ 5 px MMU). Top 5 by area:
1. `LOSS-0526`: `192` px (`1.6089 ha`) at `(11.481787°N, 76.501907°E)`, `mean_prob_drop = 0.4647`
2. `LOSS-0512`: `178` px (`1.4915 ha`) at `(11.484242°N, 76.519392°E)`, `mean_prob_drop = 0.3014`
3. `LOSS-0520`: `172` px (`1.4413 ha`) at `(11.482544°N, 76.490590°E)`, `mean_prob_drop = 0.2016`
4. `LOSS-0008`: `148` px (`1.2402 ha`) at `(11.520850°N, 76.515349°E)`, `mean_prob_drop = 0.5683`
5. `LOSS-0097`: `146` px (`1.2234 ha`) at `(11.512939°N, 76.502539°E)`, `mean_prob_drop = 0.3217`

## 5. Generated Deliverables
- **GeoTIFFs (`geotiff_outputs/`):** `forest_mask_2020.tif`, `forest_mask_2021.tif`, `temporal_change_classification.tif`, `probability_difference.tif`, `potential_forest_loss_mask.tif`
- **Visuals (`visual_comparison/`):** `01_sentinel2_2020_rgb.png` through `10_probability_difference.png`
- **Metadata & Analysis:** `input_metadata.json`, `inference_metadata.json`, `temporal_metrics.json`, `threshold_sensitivity.json`, `change_regions.geojson`, `reliability_assessment.md`
