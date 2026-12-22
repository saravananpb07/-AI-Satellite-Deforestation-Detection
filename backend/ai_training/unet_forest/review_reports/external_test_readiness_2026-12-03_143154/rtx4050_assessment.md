# RTX 4050 compatibility assessment

Assessment is based on the existing configuration and code inspection only. No GPU operation, forward pass, benchmark, or memory measurement was run.

## Current configuration

- Input: four channels, 256 x 256.
- Batch size: 2.
- Mixed precision: enabled with CUDA FP16 autocast and GradScaler.
- DataLoader workers: 0. The shard-backed loader explicitly requires zero workers.
- Pin memory: enabled for CUDA loaders in `train.py` and `train_resume_v2.py`.
- Gradient accumulation: no accumulation setting or accumulation loop was found in the inspected training code.
- The target device is `cuda`; actual free VRAM at training time is not captured by configuration.

## Assessment

Batch size 2 and FP16 are reasonable starting settings for a 6 GB RTX 4050, but **VRAM suitability is not verified**. ResNet34 skip activations and the U-Net decoder consume memory during backpropagation; model state, optimizer buffers, CUDA context, and other running applications also affect the peak. A forward-only memory result would not prove training-step capacity. Do not promise that batch size 2 fits without measurement.

`num_workers=0` is conservative for memory and required by the existing shard cache. CUDA pinning is already enabled. Gradient accumulation is absent; it could support a smaller physical batch later, but it does not reduce the memory required for a single sample's activations and should be introduced only as a separate reviewed change.

## Safe, separately approved compatibility check

After explicit approval for a hardware check (separate from training approval):

1. Inspect available VRAM with `nvidia-smi` and ensure no other workload is consuming it.
2. Run an isolated, no-gradient, single-batch shape/AMP smoke test first at batch size 1, then batch size 2 only if batch 1 passes. Measure peak allocated/reserved memory and check for non-finite outputs.
3. Do not create checkpoints, change training data, run an optimizer, or treat a forward-only pass as proof that a full training step fits.
4. If training is later separately approved, begin with a small physical batch and approved checkpoint path; monitor peak VRAM and retain AMP safeguards.

No compatibility check was performed for this report.
