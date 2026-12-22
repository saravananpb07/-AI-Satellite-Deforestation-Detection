# Phase H2 — Model & Acquisition Grid Compatibility Audit

- **Output Directory:** `D:\Deforestation\backend\ai_training\unet_forest\review_reports\phase_h2_grid_compatibility_2026-12-08`
- **Verdict:** **COMPATIBLE VIA 256 × 256 TILING** (no changes to `best.pt`, `model.py`, `normalization.py`, or `normalization.json`)

## 1. Task A — Model Architecture & Preprocessing Inspection
- **Encoder:** `resnet34` with modified 4-band `conv1` stem (`B04, B03, B02, B08`), total stride `32`.
- **Decoder:** 4 `DecoderBlock` stages (`512+256→256`, `256+128→128`, `128+64→64`, `64+64→64`) using `F.interpolate(..., size=skip.shape[-2:], mode="bilinear", align_corners=False)` + final `F.interpolate(..., size=input_size, mode="bilinear", align_corners=False)` + `1×1` conv head (`1` output logit channel).
- **Input Layout & Dtype:** `(batch, 4, H, W)` `torch.float32` in `Red/Green/Blue/NIR` order.
- **Divisibility / Variable Size:** Because `DecoderBlock` interpolates directly to `skip.shape[-2:]`, `ResNet34UNet` accepts arbitrary `(H, W)` (including `540 × 512`, which is not divisible by `32`) without skip-connection mismatches.
- **Preprocessing Constraint (`normalization.py`):** `normalize_image()` hard-enforces `image_dn.shape == (4, 256, 256)` and `dtype == np.uint16`. Passing `(4, 540, 512)` directly raises `ValueError`.

## 2. Task B — Controlled In-Memory Shape & Tiling Tests (`cuda:0`, `best.pt`)
- `ResNet34UNet` forward pass:
  - `(1, 4, 256, 256)` → `(1, 1, 256, 256)` (`float32`, finite: `true`)
  - `(1, 4, 512, 512)` → `(1, 1, 512, 512)` (`float32`, finite: `true`)
  - `(1, 4, 540, 512)` → `(1, 1, 540, 512)` (`float32`, finite: `true`)
- `normalize_image()` direct `(4, 540, 512)`: rejected (`ValueError: Expected a uint16 image shaped (4, 256, 256).`).
- **6-Tile `256 × 256` Coverage of `540 × 512`:** **PASSED**
  - Base `512 × 512` grid (`rows 28..540`, aligned 1:1 with Phase F/G): tiles `(28, 0)`, `(28, 256)`, `(284, 0)`, `(284, 256)`.
  - Northern `250 m` buffer (`rows 0..27`): covered by tiles `(0, 0)` and `(0, 256)` (using rows `0..27` of those tiles so rows `28..539` retain exact Phase F/G predictions).
