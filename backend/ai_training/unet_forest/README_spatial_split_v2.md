# Versioned spatial split and checkpoint recovery

This note describes the isolated v2 implementation. It does not replace the
original U-Net dataset, training scripts, or application architecture.

## Dataset v2

`spatial_split_v2.py` creates
`dataset_v2_spatial_buffer_<N>px` from the existing 2021 prepared patches.
The default buffer is 256 source pixels. Validation patches must fit entirely
inside the southeast region; training patches intersecting the
axis-aligned dilation of that region are excluded. The output path must not
already exist. The new dataset contains `split_report.json` with patch/pixel
counts, bounds, and overlap checks.

The generated 256-pixel version contains 1,540 training patches, 484
validation patches, and excludes 92 buffer patches. It remains a same-tile
spatial holdout, not independent geographic evaluation.

## Checkpoint recovery v2

`checkpoint_recovery_v2.py` defines format-v2 checkpoint save/restore with
model, optimizer, optional scheduler/scaler, completed epoch, Python/NumPy/
PyTorch RNG states, configuration fingerprint, and metadata.
`train_resume_v2.py` is the separate versioned trainer for the corrected
dataset and a new run directory. It refuses an existing run directory for a
new run; resuming requires an explicit `--resume` option and a matching
configuration. The legacy `train.py` remains unchanged and is not resumable.

No training, inference, or GPU-memory benchmark has been run. Cloud quality
remains nodata-only because no matching composite-quality data is available.
