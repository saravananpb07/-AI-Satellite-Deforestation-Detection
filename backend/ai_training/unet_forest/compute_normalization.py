"""Calculate NIR normalization statistics from valid training pixels only."""

import json
from pathlib import Path

import numpy as np

from .config import load_config, workspace_path
from .normalization import RGB_IMAGENET_MEAN, RGB_IMAGENET_STD


WORKSPACE = Path(__file__).resolve().parent
OUTPUT_PATH = WORKSPACE / "normalization.json"


def compute_normalization() -> dict:
    if OUTPUT_PATH.exists():
        raise FileExistsError(
            f"Refusing to overwrite existing normalization config: {OUTPUT_PATH}"
        )

    config = load_config()
    dataset_root = workspace_path(config["dataset_root"])
    scale = float(config["reflectance_scale"])
    paths = sorted((dataset_root / "train").glob("train_*.npz"))
    if not paths:
        raise FileNotFoundError("No training shards found for normalization.")

    total = 0.0
    total_squared = 0.0
    count = 0
    for path in paths:
        with np.load(path, allow_pickle=False) as shard:
            images = shard["images"]
            valid_masks = shard["valid_masks"]
            if images.dtype != np.uint16 or images.ndim != 4 or images.shape[1] != 4:
                raise ValueError(f"Invalid four-band training shard: {path}")
            if valid_masks.shape != (images.shape[0], images.shape[2], images.shape[3]):
                raise ValueError(f"Invalid valid-mask shape: {path}")
            if not np.isin(valid_masks, (0, 1)).all():
                raise ValueError(f"Non-binary valid mask in {path}")
            zero_dn = np.any(images == 0, axis=1)
            if np.any((valid_masks == 1) & zero_dn):
                raise ValueError(f"Valid mask includes zero-DN nodata in {path}")
            for image, valid in zip(images, valid_masks):
                pixels = image[3][valid == 1].astype(np.float64) * scale
                if pixels.size == 0:
                    continue
                total += float(pixels.sum(dtype=np.float64))
                total_squared += float(np.square(pixels).sum(dtype=np.float64))
                count += int(pixels.size)

    if count == 0:
        raise ValueError("No valid training pixels available for NIR statistics.")
    mean = total / count
    variance = max(total_squared / count - mean * mean, 0.0)
    std = float(np.sqrt(variance))
    if not np.isfinite(mean) or not np.isfinite(std) or std <= 0:
        raise ValueError("Computed NIR normalization statistics are invalid.")

    normalization = {
        "version": 1,
        "reflectance_scale": scale,
        "rgb": {
            "mean": list(RGB_IMAGENET_MEAN),
            "std": list(RGB_IMAGENET_STD),
            "statistics_source": "ImageNet pretrained ResNet34 convention",
        },
        "nir": {
            "mean": mean,
            "std": std,
            "statistics_split": "train",
            "valid_pixels": count,
            "statistics_source": "valid training pixels only, after reflectance scaling",
        },
        "invalid_pixel_policy": (
            "Apply normalization to bands, then set all four normalized channels "
            "to zero wherever valid_mask is zero."
        ),
    }
    OUTPUT_PATH.write_text(json.dumps(normalization, indent=2), encoding="utf-8")
    return normalization


if __name__ == "__main__":
    print(json.dumps(compute_normalization(), indent=2))
