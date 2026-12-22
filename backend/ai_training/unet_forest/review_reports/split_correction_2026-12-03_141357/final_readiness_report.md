# U-Net Dataset Split Correction and Pre-Training Readiness

**Project:** `D:\Deforestation`  
**Workspace:** `D:\Deforestation\backend\ai_training\unet_forest`  
**Audit date:** 2026-12-03  
**Dataset version:** `dataset_v2_spatial_buffer_256px`

## Scope and safety

The original dataset, reports, weights, and checkpoints were preserved. A new versioned dataset was created from the existing 2021 patches. No 2020 imagery was mixed with 2021 labels. No YOLO, FastAPI, frontend, or application architecture files were changed.

No model training, inference, forward pass, GPU benchmark, dataset download, cloud-mask download, or package installation was performed. Checkpoint serialization/resume tests used synthetic states in temporary directories only; no project checkpoint was created.

## 1. Files created and modified

**Created**

- [README_spatial_split_v2.md](../../README_spatial_split_v2.md): documents the isolated v2 dataset and recovery workflow.
- [spatial_split_v2.py](../../spatial_split_v2.py): builds a new spatially buffered split from existing 2021 shards; refuses an existing output path.
- [safe_paths_v2.py](../../safe_paths_v2.py): shared path and no-overwrite guards.
- [checkpoint_recovery_v2.py](../../checkpoint_recovery_v2.py): version-2 checkpoint metadata, atomic save, validation, and restore.
- [train_resume_v2.py](../../train_resume_v2.py): isolated versioned trainer that requires the corrected split and supports explicit `--resume`. It was not run.
- [test_spatial_split_v2.py](../../test_spatial_split_v2.py) and [test_checkpoint_recovery_v2.py](../../test_checkpoint_recovery_v2.py): geometry, metadata, temporary round-trip, and no-overwrite tests.
- [dataset_v2_spatial_buffer_256px/](../../dataset_v2_spatial_buffer_256px): 49 train shards, 16 validation shards, and [split_report.json](../../dataset_v2_spatial_buffer_256px/split_report.json).

The original [README.md](../../README.md), [dataset/](../../dataset/), and its reports remain unchanged. The v2 training run directory does not exist and contains no checkpoints.

## 2. Old versus corrected dataset statistics

The validation region is the southeast quadrant of the 2021 Sentinel raster:

- Source raster: 12,000 × 12,000 pixels, EPSG:4326.
- Pixel bounds: rows `[6000, 12000)`, columns `[6000, 12000)`.
- Geographic bounds: longitude `[76.5, 77.0]`, latitude `[11.0, 11.5]`.
- Patch size/stride: 256 × 256 pixels.
- Configurable default buffer: **256 source pixels**.
- Expanded exclusion rectangle: rows/columns starting at pixel 5,744, clipped to the raster. It is an axis-aligned dilation; the buffer zone is the expanded rectangle outside the validation region.

| Split / group | Old patches | Old total pixels | Old valid pixels | Old forest pixels | Corrected patches | Corrected total pixels | Corrected valid pixels | Corrected forest pixels |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Train | 1,632 | 106,954,752 | 106,954,580 | 73,102,771 | 1,540 | 100,925,440 | 100,925,268 | 68,596,407 |
| Validation | 484 | 31,719,424 | 31,719,424 | 21,473,140 | 484 | 31,719,424 | 31,719,424 | 21,473,140 |
| Buffer excluded | — | — | — | — | 92 | 6,029,312 | 6,029,312 | 4,506,364 |

## 3. Spatial leakage verification

The prior split assigned patches by top-left coordinate. Since the midpoint (6,000) is not divisible by 256, **45 old training patches** crossed into the nominal validation quadrant, covering **1,642,752 pixels** within it.

The v2 split requires validation patches to fit entirely inside the validation region. It excludes any training patch that intersects the validation region or its 256-pixel expanded exclusion area. The 92 excluded buffer patches include the prior boundary-crossing patches.

Read-only checks on the generated shards confirmed:

- Training patches intersecting validation or buffer: **0**
- Validation patches outside the validation region: **0**
- Train/validation patch-ID intersection: **0**
- Duplicate IDs: **0**
- Retained patches whose image, forest mask, and valid mask are byte-identical to their source arrays: **2,024 of 2,024**
- v2 train/validation patches: **1,540 / 484**

## 4. Cloud-quality audit

Local source rasters are the 2020 and 2021 Sentinel-2 composites, WorldCover 2020 and 2021, and `hansen_lossyear_20N070E.tif`. Hansen loss-year is not cloud-quality data. No local SCL, QA60, cloud-probability, cloud-mask, per-observation QA, or composite-quality raster was found.

Sentinel TIFF tags identify annual ESA WorldCover Sentinel-2 median L2A RGBNIR composites. They provide product/version and annual date bounds, but no contributing-scene list, cloud-screening method, observation count, or pixel-level quality mask. The app cloud-mask routine is a placeholder based on scalar cloud coverage and is not suitable for this dataset.

**Status: no suitable cloud mask available locally.** To cloud-screen scientifically, obtain the exact composite-level quality/valid-observation mask for the 2021 `N11E076` grid, or the contributing 2021 L2A scenes and their SCL/QA or cloud-probability layers plus the source-scene list and compositing recipe. A single-date SCL image is not sufficient for an annual median composite. A suitable source would be Copernicus Sentinel-2 L2A SCL per contributing observation, optionally accompanied by Sentinel-2 cloud-probability data, aggregated using the documented composite recipe. Nothing was downloaded.

## 5. Checkpoint recovery

The existing [train.py](../../train.py) remains unchanged and is not resumable. The new [checkpoint_recovery_v2.py](../../checkpoint_recovery_v2.py) and [train_resume_v2.py](../../train_resume_v2.py) provide a separate recovery path. Version-2 payloads include:

- Model and optimizer state
- Completed epoch
- Optional scheduler and GradScaler state
- Python, NumPy, PyTorch CPU, and initialized CUDA RNG states
- Configuration fingerprint, timestamp, model identity, and training metadata

Checkpoint paths are confined to a new run directory. Starting a new run refuses any existing run directory; saving refuses to overwrite an existing checkpoint unless explicit managed replacement is requested by the versioned trainer. Resume checks the saved configuration fingerprint and restores the saved state. No scheduler is currently used, but its state is supported if supplied.

## 6. Tests and static checks

- **26 unit tests passed**, including spatial geometry, validation containment, unique/disjoint IDs, no-overwrite behavior, and temporary checkpoint save/restore metadata.
- All **18 workspace Python files** parsed; v2 split, checkpoint, and resume modules imported.
- Generated shard counts and reports were checked against actual data.
- Byte-level patch comparisons passed for every retained patch.
- No model forward, inference, training loop, optimizer step, or GPU benchmark was run.

## 7. Remaining blockers and readiness

- Cloud exclusion remains unavailable; the current validity masks are nodata-only.
- No independent geographic test dataset is present locally. The v2 validation area remains within the same tile and is not an external geographic test.
- Actual RTX 4050 VRAM suitability for batch size 2 and FP16 AMP remains unmeasured; no benchmark was run.
- The legacy trainer remains non-resumable; use of recovery requires the new versioned trainer after separate training approval.

**Final verdict: NOT READY FOR TRAINING.**

The spatial leakage has been corrected in the new dataset, and versioned checkpoint recovery is implemented and tested. Cloud-quality data and independent geographic test data remain outstanding. Wait for separate explicit approval before starting training.
