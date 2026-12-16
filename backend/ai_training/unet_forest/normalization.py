"""Four-band reflectance scaling and normalization."""

import json
from pathlib import Path

import numpy as np


WORKSPACE = Path(__file__).resolve().parent
NORMALIZATION_PATH = WORKSPACE / "normalization.json"
RGB_IMAGENET_MEAN = (0.485, 0.456, 0.406)
RGB_IMAGENET_STD = (0.229, 0.224, 0.225)


def load_normalization(path: Path = NORMALIZATION_PATH) -> dict:
    path = path.resolve()
    try:
        path.relative_to(WORKSPACE.resolve())
    except ValueError as exc:
        raise ValueError("Normalization config must be inside the U-Net workspace.") from exc

    config = json.loads(path.read_text(encoding="utf-8"))
    if config.get("reflectance_scale") != 0.0001:
        raise ValueError("Unexpected reflectance scale.")
    if config.get("rgb", {}).get("mean") != list(RGB_IMAGENET_MEAN):
        raise ValueError("RGB normalization must match ImageNet pretrained weights.")
    if config.get("rgb", {}).get("std") != list(RGB_IMAGENET_STD):
        raise ValueError("RGB normalization must match ImageNet pretrained weights.")
    nir = config.get("nir", {})
    if nir.get("statistics_split") != "train":
        raise ValueError("NIR normalization statistics must come from training only.")
    if nir.get("std", 0) <= 0 or nir.get("valid_pixels", 0) <= 0:
        raise ValueError("NIR normalization statistics are invalid.")
    return config


def normalize_image(
    image_dn: np.ndarray,
    valid_mask: np.ndarray,
    normalization: dict,
) -> np.ndarray:
    if image_dn.shape != (4, 256, 256) or image_dn.dtype != np.uint16:
        raise ValueError("Expected a uint16 image shaped (4, 256, 256).")
    if valid_mask.shape != (256, 256) or not np.isin(valid_mask, (0, 1)).all():
        raise ValueError("Expected a binary valid mask shaped (256, 256).")
    zero_dn = np.any(image_dn == 0, axis=0)
    if np.any((valid_mask == 1) & zero_dn):
        raise ValueError("Valid mask includes a Sentinel-2 zero-DN nodata pixel.")

    scale = float(normalization["reflectance_scale"])
    reflectance = image_dn.astype(np.float32) * scale
    mean = np.asarray(
        normalization["rgb"]["mean"] + [normalization["nir"]["mean"]],
        dtype=np.float32,
    )
    std = np.asarray(
        normalization["rgb"]["std"] + [normalization["nir"]["std"]],
        dtype=np.float32,
    )
    if mean.shape != (4,) or std.shape != (4,) or np.any(std <= 0):
        raise ValueError("Invalid four-band normalization parameters.")

    normalized = (reflectance - mean[:, None, None]) / std[:, None, None]
    normalized[:, valid_mask == 0] = 0.0
    return np.ascontiguousarray(normalized, dtype=np.float32)
