# Four-Band Forest-Cover Segmentation Using ResNet34 U-Net

This workspace contains the forest-cover segmentation research pipeline developed for the academic AI satellite deforestation detection prototype.

It uses four-band Sentinel-2 imagery and ESA WorldCover reference labels.

## 1. Model architecture

- Architecture: ResNet34 U-Net
- Framework: PyTorch
- Input channels: 4
- Input bands: B04 (Red), B03 (Green), B02 (Blue), B08 (NIR)
- Input patch size: 256 × 256 pixels
- Output: Binary forest-cover segmentation
- Execution device: CUDA GPU

The pretrained ResNet34 RGB stem is adapted for four-channel input. NIR filters are initialized using the mean of the RGB filters.

## 2. Dataset

The dataset uses Sentinel-2 imagery and ESA WorldCover reference data.

The prepared spatial dataset is:

`dataset_v2_spatial_buffer_256px`

Dataset distribution:

| Category | Patches |
|---|---:|
| Training | 1,540 |
| Validation | 484 |
| Excluded buffer samples | 92 |
| Total retained dataset | 2,024 |

Training and validation samples are spatially separated using a buffer to reduce spatial leakage.

The four-band input order is B04, B03, B02 and B08.

## 3. Quality masking

Scene Classification Layer (SCL) information is used to exclude unsuitable pixels.

Excluded SCL classes:

- 0: No data
- 1: Saturated or defective pixels
- 2: Dark area pixels
- 3: Cloud shadows
- 7: Unclassified
- 8: Cloud, medium probability
- 9: Cloud, high probability
- 10: Thin cirrus
- 11: Snow or ice

Invalid pixels are excluded from training and evaluation through valid-pixel masks.

## 4. Normalization

All four Sentinel-2 bands are scaled from uint16 digital numbers to reflectance using a factor of 0.0001.

RGB bands use ImageNet normalization statistics. NIR uses training-split statistics.

The normalization configuration is stored in:

`normalization.json`

The same saved normalization parameters are used during training, validation and corresponding inference.

## 5. Model implementation

Important implementation files:

- `model.py`: ResNet34 U-Net architecture.
- `data.py`: Dataset loading and preprocessing.
- `losses.py`: Valid-mask-aware BCE and Dice loss.
- `metrics.py`: IoU, Dice, precision and recall.
- `train.py`: Model training.
- `evaluate.py`: Model evaluation.
- `compute_normalization.py`: Training-split normalization calculation.

Training uses a deterministic shard-aware sampler, a fixed seed and optional CUDA automatic mixed precision.

## 6. Validated training checkpoint

The completed training run is:

`runs/resnet34_unet_2021_spatial_v2/best.pt`

Recorded checkpoint:
- Best checkpoint epoch: 30
- Architecture: ResNet34 U-Net
- Input: Four-band Sentinel-2 imagery

Keep the checkpoint together with its matching `normalization.json`.

Do not overwrite or move this checkpoint when modifying backend integration.

## 7. Validation limitations

The validation split is a spatial holdout within the available imagery. It is not an independent geographic test set.

ESA WorldCover reference labels are not field-verified ground truth.

Cloud contamination, seasonal vegetation changes, image quality and reference-label limitations can affect predictions.

Model outputs should be treated as experimental research results, not verified legal deforestation measurements.

## 8. Relationship with temporal analysis

This workspace is separate from the existing YOLO and temporal-change training directories.

The wider project includes multi-date Sentinel-2 analysis and persistence evaluation.

The five-year persistence evaluation classified the investigated candidate change as temporary or seasonal, with recovery observed. It did not establish persistent forest loss for that candidate.

Temporal change results should not be interpreted as confirmed illegal deforestation without further verification.

## 9. Important precautions

- Keep the U-Net dataset separate from the existing YOLO and temporal datasets.
- Do not run unrelated dataset preparation scripts inside this workspace.
- Do not overwrite existing training runs.
- Preserve the validated checkpoint and normalization configuration.
- This workspace supports an academic prototype and research demonstration, not a production monitoring service.