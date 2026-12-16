# Satellite AI Model Training

This directory contains the AI training workflows used in the academic satellite-based deforestation detection prototype.

## 1. Forest-cover segmentation model

The primary validated forest-cover segmentation model is a **ResNet34 U-Net** trained using four-band Sentinel-2 imagery.

- Architecture: ResNet34 U-Net
- Input bands: B04 (Red), B03 (Green), B02 (Blue), B08 (NIR)
- Input patch size: 256 × 256 pixels
- Output: Binary forest-cover segmentation mask
- Training framework: PyTorch
- Training device: CUDA-enabled GPU

### Dataset

The U-Net workspace is maintained separately under:

`ai_training/unet_forest/`

The dataset uses Sentinel-2 imagery and ESA WorldCover reference labels.

The spatially separated dataset is stored in:

`dataset_v2_spatial_buffer_256px`

Dataset split:
- Training: 1,540 patches
- Validation: 484 patches
- Excluded buffer samples: 92 patches

The split is spatially separated to reduce spatial leakage between training and validation samples.

SCL quality information is used to exclude invalid and unsuitable pixels. The excluded SCL classes are 0, 1, 2, 3, 7, 8, 9, 10 and 11.

### Normalization

The four input bands are converted from Sentinel-2 digital numbers to reflectance using a scale factor of 0.0001.

RGB normalization uses the ImageNet mean and standard deviation. NIR normalization uses statistics calculated from valid training pixels.

The saved normalization configuration is maintained in `normalization.json`.

### Validated checkpoint

The completed training run is:

`ai_training/unet_forest/runs/resnet34_unet_2021_spatial_v2/best.pt`

The recorded best checkpoint is from Epoch 30.

The checkpoint and its corresponding normalization configuration should be kept together when reproducing inference.

## 2. Validation and research limitations

The project includes spatial validation, independent evaluation, temporal analysis and integration verification reports under:

`ai_training/unet_forest/review_reports/`

The validation dataset is a spatial holdout from the available imagery. It is not an independent geographic test set.

Reference land-cover products are not equivalent to field-verified ground truth. Cloud, seasonal vegetation changes, image quality and reference-label limitations can affect predictions.

The model's outputs should therefore be interpreted as experimental research results, not verified legal deforestation measurements.

## 3. Temporal change analysis

The project also contains temporal-change training and analysis workflows.

These investigate differences between satellite observations across dates. Temporal inputs require compatible, aligned four-band imagery.

Temporal change outputs must be interpreted with care because seasonal vegetation changes, cloud contamination and image differences can resemble forest loss.

## 4. Separation from backend inference

The U-Net research workspace is maintained separately from the existing backend application.

The validated research checkpoint is not automatically the same as the model file expected by the FastAPI backend.

Do not rename, move or overwrite the validated checkpoint merely to satisfy a backend model path. Backend integration requires a compatible model-loading and inference configuration.

## 5. Important notes

- Do not run dataset preparation scripts without checking their output directories.
- The existing public-dataset preparation workflow writes to separate YOLO and temporal dataset locations.
- Keep the U-Net dataset and checkpoint separate from those workflows.
- Do not overwrite existing training runs or validated checkpoints.
- This project is an academic prototype and demonstration, not a production monitoring service.