# Final U-Net Checkpoint & Evaluation Verification

- **Verified At (UTC):** `2026-12-06T15:52:54.724781+00:00`
- **Workspace:** `D:\Deforestation\backend\ai_training\unet_forest`
- **Dataset:** `dataset_v2_spatial_buffer_256px` (validation split: 484 patches)
- **Normalization:** `normalization.json` (frozen, unmodified)

## 1. Checkpoint Verification

| Artifact | Exact Path | `epoch_completed` | `best_iou` | `epochs_without_improvement` | `optimizer_state` | `scheduler_state` | `scaler_state` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `best.pt` | `D:\Deforestation\backend\ai_training\unet_forest\runs\resnet34_unet_2021_spatial_v2\best.pt` | `30` | `0.8214414178536886` | `0` | Present (1 param group) | `null` (no scheduler configured in `train_resume_v2.py`) | Present |
| `last.pt` | `D:\Deforestation\backend\ai_training\unet_forest\runs\resnet34_unet_2021_spatial_v2\last.pt` | `38` | `0.8214414178536886` | `8` | Present (1 param group) | `null` (no scheduler configured in `train_resume_v2.py`) | Present |

- Both checkpoints have `format_version: 2`, `model_class: "ResNet34UNet"`, `model_state_keys: 266`, and `dataset_version: "dataset_v2_spatial_buffer_256px"`.
- `last.pt` `metadata.validation_iou` is `0.805323733254328` (Epoch 38) and `epochs_without_improvement` is `8`, matching `early_stopping_patience: 8` in `training_config.json`.

## 2. Training Logs, Early-Stopping Record & Existing Reports

- **Training log (epochs 28–38):** `C:\Users\SARAVANAN\.gemini\antigravity\brain\359ade2f-0342-4c85-8c59-572c9df8192e\.system_generated\tasks\task-40.log`
- **Early-stopping summary:** `D:\Deforestation\backend\ai_training\unet_forest\runs\resnet34_unet_2021_spatial_v2\training_summary.json` (`epochs_completed: 38`, `best_validation_iou: 0.8214414178536886`, `train_patches: 1540`, `validation_patches: 484`)
- **Existing `evaluation.json` in V2 run dir:** None present (`evaluate_checkpoint()` in `evaluate.py` defaults to V1 `training_config.json` paths `dataset` and `runs/resnet34_unet_2021` unless overridden).
- **Pre-resume report:** `D:\Deforestation\backend\ai_training\unet_forest\review_reports\phase_a_project_assessment_2026-12-06_202601\execution_roadmap.md`

## 3. Newly Evaluated Metrics (`best.pt`, Epoch 30, Threshold 0.5, 484 Val Patches)

Evaluated using `evaluate_model` (`ai_training.unet_forest.evaluate`) with `dataset_root = "dataset_v2_spatial_buffer_256px"`, frozen `normalization.json`, `batch_size = 2`, `num_workers = 0`, FP16 mixed precision on CUDA:

| Metric | Newly Evaluated Value | Previously Reported (Epoch 30 Log) | Match |
| --- | --- | --- | --- |
| **IoU** | `0.8214414178536886` | `0.8214414178536886` | Exact |
| **Dice** | `0.9019685286630205` | `0.9019685286630205` | Exact |
| **Precision** | `0.8746974648565692` | `0.8746974648565692` | Exact |
| **Recall** | `0.9309948149176134` | `0.9309948149176134` | Exact |
| **TP** | `19,991,382` | `19,991,382` | Exact |
| **FP** | `2,863,814` | `2,863,814` | Exact |
| **FN** | `1,481,758` | `1,481,758` | Exact |
| **TN** | `7,382,470` | `7,382,470` | Exact |

## 4. Inconsistencies / Notes

1. **No LR scheduler configured:** `scheduler_state` is `null` in both `best.pt` and `last.pt` because `train_resume_v2.py` only instantiates `AdamW` + `GradScaler`, not a learning-rate scheduler.
2. **V1 defaults in `training_config.json`:** `evaluate.py`'s `evaluate_checkpoint()` reads `dataset_root: "dataset"` and `checkpoint_directory: "runs/resnet34_unet_2021"` from `training_config.json`, whereas `train_resume_v2.py` overrides both in memory to `dataset_v2_spatial_buffer_256px` and `runs/resnet34_unet_2021_spatial_v2`.
