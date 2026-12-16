# Spatial Independence Audit — 2020 Evaluation Sample vs. 2021 Training Regions

- **Evaluation Sample:** `sentinel2_rgbnir_2020_N11E076.tif` (`512 × 512` window: `row [5744, 6256)`, `col [5744, 6256)`)
- **Geographic Bounds (`EPSG:4326`):** `xmin=76.47866666666667`, `ymin=11.478666666666665`, `xmax=76.52133333333333`, `ymax=11.521333333333333`
- **Training Dataset Audited:** `dataset_v2_spatial_buffer_256px` (`split_report.json`)

## 1. Temporal Separation
- **Training/Validation Source Year:** `2021` (`sentinel2_rgbnir_2021_N11E076.tif` / ESA WorldCover `2021`)
- **Evaluation Source Year:** `2020` (`sentinel2_rgbnir_2020_N11E076.tif` / ESA WorldCover `2020`)
- **Assessment:** **Temporally separated** (1 year earlier, 2020 annual median composite vs. 2021 annual median composite).

## 2. Geographic Separation
From `dataset_v2_spatial_buffer_256px/split_report.json` (on the same `12000 × 12000` `N11E076` grid):
- **2021 Validation Region:** `row [6000, 12000)`, `col [6000, 12000)` (`76.5°E–77.0°E`, `11.0°N–11.5°N`)
- **2021 Expanded Buffer Exclusion Region (excluded from training):** `row [5744, 12000)`, `col [5744, 12000)` (`76.478667°E–77.0°E`, `11.0°N–11.521333°N`)
- **2021 Training Region:** All remaining non-excluded patches outside `[5744, 12000) × [5744, 12000)` on `N11E076` (1,540 patches).

Comparing the `512 × 512` 2020 evaluation window (`[5744, 6256) × [5744, 6256)`) against the 2021 split:
- **Overlap with 2021 Training Patches:** **0%** (all four 256×256 quadrants lie inside `expanded_exclusion_pixel_bounds` `[5744, 12000) × [5744, 12000)`).
- **Overlap with 2021 Buffer-Excluded Patches:** **75%** (NW, NE, and SW quadrants: `row [5744, 6000), col [5744, 6000)`, `row [5744, 6000), col [6000, 6256)`, and `row [6000, 6256), col [5744, 6000)`).
- **Overlap with 2021 Validation Region:** **25%** (SE quadrant: `row [6000, 6256), col [6000, 6256)`).
- **Tile-level Separation:** **NO** — both the 2020 evaluation sample and the 2021 training/validation datasets come from the exact same `N11E076` 1°×1° Sentinel-2 tile (`76°E–77°E`, `11°N–12°N`), with the evaluation window immediately adjacent to training patches (within the 256-px buffer) and overlapping the 2021 validation region.

## 3. Conclusion
- **Temporal Independence:** **Yes** (2020 vs. 2021).
- **Genuine Spatial Independence:** **No** — while the sample has 0 pixel overlap with the 1,540 training patches, it lies inside the same `N11E076` region, overlaps the 2021 validation/buffer zone, and shares the same local forest biome/topography. Therefore, this evaluation **cannot** be claimed as independent out-of-region spatial generalization.
