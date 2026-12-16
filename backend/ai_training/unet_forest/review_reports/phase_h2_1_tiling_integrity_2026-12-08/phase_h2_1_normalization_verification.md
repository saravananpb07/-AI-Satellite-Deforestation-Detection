# Phase H2.1 – Normalization Compatibility Verification

- **Function Inspected:** `normalize_image(image_dn, valid_mask, normalization)` in `D:\Deforestation\backend\ai_training\unet_forest\normalization.py`
- **Verified Requirements:**
  - Expected `image_dn` shape: `(4, 256, 256)`, dtype `uint16`
  - Expected `valid_mask` shape: `(256, 256)`, binary `{0, 1}`
  - Band order: `B04 (Red), B03 (Green), B02 (Blue), B08 (NIR)`
  - Reflectance scale: `0.0001` (`normalization.json`)
  - Frozen stats: ImageNet RGB mean/std + training-split NIR mean/std (`normalization.json`)
  - Output: contiguous `(4, 256, 256)` `float32` array with invalid pixels zeroed
- **Test Result:** All 6 `256 × 256` tiles extracted from a synthetic `(4, 540, 512)` `uint16` array passed `normalize_image()` unchanged.
