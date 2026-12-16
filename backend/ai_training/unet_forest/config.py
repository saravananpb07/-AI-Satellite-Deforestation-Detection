"""Load and validate workspace-local training configuration."""

import json
from pathlib import Path


WORKSPACE = Path(__file__).resolve().parent
CONFIG_PATH = WORKSPACE / "training_config.json"


def workspace_path(relative_path: str) -> Path:
    path = (WORKSPACE / relative_path).resolve()
    try:
        path.relative_to(WORKSPACE.resolve())
    except ValueError as exc:
        raise ValueError(f"Configured path must remain inside {WORKSPACE}") from exc
    return path


def load_config(path: Path = CONFIG_PATH) -> dict:
    path = path.resolve()
    try:
        path.relative_to(WORKSPACE.resolve())
    except ValueError as exc:
        raise ValueError("Training config must be inside the U-Net workspace.") from exc

    config = json.loads(path.read_text(encoding="utf-8"))
    if config.get("input_channels") != 4:
        raise ValueError("The U-Net pipeline requires exactly four input bands.")
    if config.get("band_order") != [
        "B04 (Red)",
        "B03 (Green)",
        "B02 (Blue)",
        "B08 (Infrared)",
    ]:
        raise ValueError("Unexpected configured Sentinel-2 band order.")
    if config.get("reflectance_scale") != 0.0001:
        raise ValueError("Unexpected Sentinel-2 reflectance scale.")
    if config.get("nodata_value") != 0:
        raise ValueError("The prepared Sentinel-2 source uses zero as nodata.")
    if config.get("patch_size") != 256:
        raise ValueError("The prepared patch size is 256 pixels.")
    if config.get("batch_size", 0) < 1 or config.get("epochs", 0) < 1:
        raise ValueError("Batch size and epoch count must be positive.")
    if config.get("num_workers") != 0:
        raise ValueError("The isolated shard cache requires num_workers=0.")
    if config.get("mixed_precision_dtype") not in {"float16", "bfloat16"}:
        raise ValueError("Unsupported mixed-precision dtype.")

    for key in (
        "dataset_root",
        "normalization_file",
        "pretrained_weights",
        "checkpoint_directory",
    ):
        workspace_path(config[key])
    return config
