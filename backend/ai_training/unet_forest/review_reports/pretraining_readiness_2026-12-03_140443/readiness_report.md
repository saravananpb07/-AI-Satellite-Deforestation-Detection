# Final U-Net Pre-Training Readiness Audit

**Project:** `D:\Deforestation`  
**Workspace:** `D:\Deforestation\backend\ai_training\unet_forest`  
**Audit date:** 2026-12-03  
**Scope:** Read-only audit. No training, inference, forward pass, download, package install, dataset change, or application change was performed.

## Executive result

The four-band pipeline is implemented and its targeted tests pass, but it is **not ready for training as currently represented**. The principal blockers are:

1. No composite-aligned cloud-quality mask or provenance is available.
2. The nominal southeast validation quadrant is contaminated by 45 training patches that cross its pixel boundary.
3. There is no independent geographic test dataset locally.
4. The trainer saves checkpoints but cannot resume from them.

## Status summary

| Area | Status | Finding |
|---|---|---|
| Band-order parser | **PASS** | Parses actual metadata order and rejects missing, duplicate, extra, or reordered entries. The current 2020 and 2021 sources both validate as B04 Red, B03 Green, B02 Blue, B08 NIR. |
| Current source scale/alignment | **PASS** | Both Sentinel rasters have four `uint16` bands, scale 0.0001, zero nodata, identical 12,000 × 12,000 grids, and matching WorldCover resolution. The WorldCover/Sentinel offset is column 12,000, row 0. |
| Scale-change guard | **WARNING** | Source scales are recorded by `_validate_sources`, but the validator does not reject a future raster whose scale differs from the config’s fixed 0.0001. Current files match; this is a future-source regression risk. |
| Cloud masking | **FAIL** | The training validity mask is nodata-only. Cloud-contaminated pixels are not independently excluded. |
| Four-band normalization | **PASS** | DN is scaled by 0.0001; RGB uses ImageNet mean/std; NIR statistics come from valid training pixels only and are shared with validation. Invalid pixels are zeroed after normalization. |
| Dataset loader | **PASS** | Read-only train and validation samples each return `float32` image `(4,256,256)`, mask `(1,256,256)`, and valid mask `(1,256,256)`. |
| Masked BCE + Dice loss | **PASS** | Invalid pixels are masked; reductions run in float32 for FP16 model outputs; empty-valid batches raise an error. |
| Evaluation metrics | **PASS** | IoU, Dice, precision, and recall aggregate valid-pixel confusion counts. |
| Train/validation IDs | **PASS** | 1,632 train and 484 validation patch IDs are unique, with no ID intersection. |
| Geographic holdout purity | **FAIL** | Training patches cross into the nominal southeast validation quadrant; details below. |
| Checkpoint overwrite protection | **PASS** | Training refuses to use a non-empty run directory and saves `last.pt`/`best.pt` atomically inside the workspace. |
| Checkpoint recovery/resume | **FAIL** | No resume path exists; the non-empty-run guard prevents restarting from saved checkpoints. Optimizer/scaler/RNG state is not restored or saved completely. |
| Independent geographic test data | **FAIL** | No suitable independent four-band image/reference-label pair is present locally. |
| RTX 4050 detection | **PASS** | NVIDIA GeForce RTX 4050 Laptop GPU detected; CUDA available. |
| VRAM suitability | **NOT VERIFIED** | No model forward or training was run, so batch-size memory use is unknown. |

## 1. Source processing history and cloud-quality data

The local TIFF metadata identifies the image products as ESA WorldCover Sentinel-2 median L2A RGBNIR composites:

- The 2020 raster identifies tile `N11E076`, annual bounds 2020-01-01 through 2020-12-31, product/algorithm version `V1.0.0`, and creation time 2023-01-24.
- The 2021 raster identifies tile `N11E076`, annual bounds 2021-01-01 through 2021-12-31, product/algorithm version `V2.0.0`, and creation time 2022-12-09.
- Both describe nominal 10 m products in EPSG:4326, with 0.0000833333-degree pixel spacing, four `uint16` bands, and 0.0001 scale.

The tags establish product identity and annual median compositing, but do **not** document the contributing scenes, cloud-screening algorithm/threshold, per-pixel observation counts, or a pixel-level quality mask. The local `source_data` inventory contains only the two Sentinel composites, two WorldCover rasters, and a Hansen loss-year raster. There is no SCL, QA60, cloud-probability, per-scene QA, or composite-quality raster. The existing app preprocessing function is only a placeholder driven by scalar cloud coverage; it does not produce a pixel mask.

Therefore, the actual upstream cloud handling cannot be reconstructed or verified from local metadata. This does not prove that ESA used no cloud screening; it means the project has no local evidence or mask with which to exclude residual cloud/shadow pixels in the prepared dataset.

**Data required for cloud exclusion:** either:

1. An official composite-level clear/cloud/quality or valid-observation mask for the same 2021 `N11E076` composite, on its exact 12,000 × 12,000 EPSG:4326 grid and with documented class semantics; or
2. The contributing 2021 Sentinel-2 L2A scenes, their per-observation SCL/QA or cloud-probability layers, the contributing-scene list, and the exact annual compositing/QA aggregation recipe needed to produce a mask on the output grid.

A single-date SCL tile or a generic cloud percentage is not spatially/temporally aligned evidence for this annual median composite. No mask was fabricated and no data was downloaded.

## 2. Independent geographic test data

There is no suitable independent test pair in the local project. Existing Sentinel/WorldCover files cover the same `N11E076` area; the other local raster is Hansen loss-year data, not a four-band Sentinel input or a matching tree-cover label. Existing generated YOLO/temporal datasets derive from these same sources and do not provide an independent georeferenced RGBNIR test area.

**Recommended source design (not downloaded):** reserve a non-adjacent geographic area outside `N11E076` and its surrounding spatial buffer. Obtain a 2021 four-band Sentinel-2 L2A annual composite with the same B04/B03/B02/B08 order and reflectance scale, plus ESA WorldCover 2021 class-10 labels for that area. Keep the product year/version, nodata policy, and cloud-quality semantics consistent. Align the image and labels on a documented common grid; use continuous-value resampling for reflectance if reprojection is needed and nearest-neighbor resampling for categorical labels/masks. Validate CRS, pixel size, integer-grid alignment, and independent-area separation before evaluation. Keep this data exclusively in a test split; do not merge it into training or validation.

The 2020 composite over the current tile is not an independent geographic test set, and its product version differs from 2021.

## 3. Dataset split investigation

Patch IDs are disjoint, but the split function assigns a patch using its **top-left** row and column while the quadrant boundary is at pixel 6,000. Since 6,000 is not divisible by the 256-pixel patch size, the training patch beginning at row/column 5,888 extends 144 pixels across the midpoint.

Read-only inspection found **45 training patches** that contain pixels inside the nominal southeast validation quadrant, covering **1,642,752 source-grid pixels** there. The arrays do not duplicate patch IDs, but the geographic holdout is not pure. This can inflate validation performance through spatial leakage and should be corrected before relying on validation metrics. Use full-patch containment or an explicit spatial buffer when defining the holdout; do not alter the prepared dataset without approval.

## 4. Pipeline and checkpoint validation

- The current source metadata validator passed for both years. Band-order unit tests cover valid, missing, duplicate, and reordered metadata.
- The saved NIR normalization records mean `0.2747520875`, standard deviation `0.0469979194`, and 106,954,580 valid training pixels. Original `uint16` shards remain unmodified.
- Train and validation loader samples have the expected tensor shapes and dtypes. The shard sampler covers each training patch once per epoch.
- The masked loss and metric tests pass, including invalid-pixel exclusion and FP16-input loss stability.
- Training and validation are instantiated from separate split directories. Patch IDs have no intersection, subject to the geographic-boundary contamination noted above.
- Checkpoints are written only under the configured U-Net workspace, and non-empty runs are protected from overwrite. However, the trainer has no resume/recovery flow and does not preserve all state needed for faithful continuation (including GradScaler and RNG state).
- Configuration specifies CUDA, batch size 2, 50 epochs, patience 8, FP16 AMP, and `num_workers=0`. CUDA pin-memory is enabled by the loader when using the GPU. Gradient accumulation and gradient checkpointing are not implemented.

## 5. RTX 4050 assessment

The detected device is an NVIDIA GeForce RTX 4050 Laptop GPU with about 6 GiB total VRAM. At the audit check, `nvidia-smi` reported 6,141 MiB total and 5,663 MiB free; after the PyTorch runtime query, approximately 5,075 MiB was free. Free memory is transient and no model memory was allocated for this audit.

Batch size 2 with FP16 AMP is a reasonable **candidate configuration**, not a verified fit. The U-Net’s activation footprint has not been measured. `num_workers=0` is conservative for the in-process shard cache and host-memory use; the implementation has no gradient accumulation or activation checkpointing. Do not claim VRAM suitability until a separately approved memory preflight or training run measures it.

## 6. Verification performed

- 15 focused unit tests passed using the project virtual environment.
- All 12 workspace Python files parsed and imported successfully; no training/evaluation entry point was invoked.
- Source metadata validation passed for 2020 and 2021.
- Read-only train/validation loader samples and patch-ID separation checks passed.
- No model forward pass, inference, optimizer, training epoch, download, or package installation was performed.
- The configured U-Net run directory does not exist; no training checkpoint or training output was created.

## 7. Required actions before training

1. Decide whether training must be cloud-screened; if yes, obtain and validate the composite-aligned quality data described above. Otherwise explicitly accept and label the experiment as nodata-only.
2. Correct the spatial split boundary/buffer so no training pixels fall inside the validation region, then verify the revised split without mixing test data.
3. Obtain a geographically independent Sentinel-2 + WorldCover test area; do not use the same-tile 2020 data as a geographic test.
4. Implement and test checkpoint resume/recovery, including epoch, model, optimizer, GradScaler, and reproducibility state, or document that interrupted runs must restart in a fresh directory.
5. Add a source-scale assertion so later inputs cannot silently be normalized with an incorrect scale.
6. Only after explicit authorization, measure actual VRAM use for the intended batch/AMP configuration. No GPU forward or training was performed in this audit.

## Conclusion

**NOT READY FOR TRAINING**

The pipeline components are present, but cloud-quality uncertainty, geographic split contamination, missing independent test data, and absent checkpoint recovery remain unresolved. No training approval is implied; wait for separate explicit approval before starting any training session.
