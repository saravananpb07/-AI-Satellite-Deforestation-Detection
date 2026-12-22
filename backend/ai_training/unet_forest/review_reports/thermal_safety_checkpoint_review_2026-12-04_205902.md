# Local-only thermal and checkpoint resumption review

## Scope

This is a read-only local review. It did not start training, run a GPU benchmark, access the network, install packages, or modify configuration, datasets, checkpoints, normalization, or source files.

## Training configuration

- Dataset: `dataset_v2_spatial_buffer_256px`
- Batch size: **2**
- Patch size: 256 × 256
- Training patches: 1,540
- Validation patches: 484
- Data workers: **0**
- Device: CUDA
- Epochs: 50
- Early stopping patience: 8
- Learning rate: 0.0001
- Mixed precision: enabled for float16
- Band order: B04, B03, B02, B08

The data loader uses `num_workers=0`, a custom shard-aware batch sampler, pin-memory enabled for CUDA, and no repeated disk-worker activity. It batches 2 patches at a time and normalizes each patch after loading it on the CPU.

## CPU 98°C explanation

A CPU temperature near 98°C is most plausibly due to sustained laptop CPU package stress combined with NPZ loading, preprocessing, shuffling, and memory transfers while the GPU is doing repeated ResNet34 U-Net forward/backward passes. It is consistent with:

- Continuous CPU decoding of 49 training NPZ shards.
- CPU-side uint16-to-float32 reflectance conversion and four-channel normalization.
- Shuffling 1,540 patch indices each epoch.
- Pinning batches for CUDA transfer.
- Resuming and checkpoint creation, including serializing the roughly 294 MiB model state.
- A laptop cooling or power-limit limitation causing the CPU package to reach a higher temperature than the GPU package.

`num_workers=0` does not mean CPU activity is absent. It concentrates shard loading, NumPy processing, normalization, and batch construction in the Python main process. That process was observed at about 1.58 GiB working set while training was active. GPU memory was not the same indicator as CPU package temperature.

GPU temperatures of 76–84°C during the run were within a normal high-load laptop range, while 98°C CPU is a thermal warning condition and should not be ignored on resumption.

## Conservative recommended settings

Keep the existing settings for the next run:

- **`batch_size: 2`**: retain. It is conservative for an RTX 4050 6 GiB laptop GPU and avoids extra memory and thermal pressure.
- **`num_workers: 0`**: retain. No package or file change is proposed. Increasing workers could raise CPU temperature and disk pressure, and the existing isolated shard cache is designed for zero workers.
- **Mixed precision: float16**: retain. The existing implementation has mixed-precision support and uses `torch.autocast("cuda", dtype=torch.float16)` with `torch.amp.GradScaler("cuda")`.
- **Deterministic mode**: retain.
- **Pin memory**: retain only as implemented.
- **Before resume**: use maximum laptop AC power, high-performance cooling profile, and adequate ventilation. Stop if CPU temperature reaches the manufacturer's limit or the system thermal-throttles.

Do not increase batch size to 4 or increase workers merely to recover speed. The safer approach is a cool, uninterrupted resume at batch 2.

## Mixed precision support

Confirmed supported and active in the existing pipeline:

- `training_config.json` has `"mixed_precision": true`.
- `mixed_precision_dtype` is `float16`.
- Training uses CUDA autocast.
- Training uses a GradScaler.
- The V2 resume entry point loads the scaler state.

No mixed-precision modification is recommended.

## Checkpoint verification

Both checkpoints are format version 2 and structurally valid.

| Checkpoint | Completed epoch | Validation IoU | Recovery result |
|---|---:|---:|---|
| `best.pt` | 26 | 0.8181279787206266 | Valid; config fingerprint matches; model state loads strictly |
| `last.pt` | 27 | 0.8058811373993237 | Valid; config fingerprint matches; model state loads strictly |

Additional findings:

- The best checkpoint retained the earlier higher IoU.
- The last checkpoint's `epochs_without_improvement` is 1, while best remains 0.8181279787206266.
- The payload config equals the exact V2 mutated runtime config for dataset and run directory.
- Both payloads contain model, optimizer, scaler, RNG, and model-configuration state.
- CPU-only strict model-state loading passed for both files.

No existing checkpoint was overwritten during this review.

## Safe resume procedure

Run this command from `D:\Deforestation\backend\ai_training`:

```powershell
& 'D:\Deforestation\backend\venv\Scripts\python.exe' -m unet_forest.train_resume_v2 --resume
```

The resume entry point:

1. Loads `last.pt`.
2. Restores its optimizer and float16 GradScaler state.
3. Restores epoch completion `27`.
4. Restores `best_iou = 0.8181279787206266`.
5. Restores `epochs_without_improvement = 1`.
6. Starts the next loop at epoch **28**, not epoch 26.

Using `--resume` preserves the best-checkpoint distinction and saves future improvements to `best.pt`. Future checkpoint writes replace only `last.pt` and the managed `best.pt` inside the V2 run directory, with the existing checkpoint manager refusing incompatible or unexpected checkpoint names.

## Early stopping

With the restored state, the remaining run will stop after 8 consecutive epochs without a validation-IoU improvement from epoch 28 onward. It can also stop normally because the configured maximum is epoch 50.

## Final recommendation

- Keep batch size 2.
- Keep CPU workers at 0.
- Keep float16 mixed precision.
- Resume from `last.pt` using the exact command above.
- Next epoch: 28.
- Stop immediately if CPU thermals approach 98°C or show thermal throttling.
- Do not start from `best.pt` because the existing resume workflow is defined to resume `last.pt`; epoch 27 is complete and epoch 28 is the correct next epoch.
