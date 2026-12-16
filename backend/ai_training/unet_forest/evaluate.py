"""Validation and checkpoint evaluation for the isolated U-Net."""

import argparse
import json
from contextlib import nullcontext
from pathlib import Path

import torch

from .config import load_config, workspace_path
from .data import ForestPatchDataset, make_loader
from .metrics import add_counts, confusion_counts, metrics_from_counts
from .model import ResNet34UNet


def evaluate_model(
    model: ResNet34UNet,
    loader,
    device: torch.device,
    threshold: float,
    mixed_precision: bool,
    mixed_precision_dtype: str,
) -> dict:
    model.eval()
    totals = {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
    amp_enabled = mixed_precision and device.type == "cuda"
    amp_dtype = (
        torch.float16 if mixed_precision_dtype == "float16" else torch.bfloat16
    )
    for images, masks, valid_masks in loader:
        images = images.to(device, non_blocking=True)
        masks = masks.to(device, non_blocking=True)
        valid_masks = valid_masks.to(device, non_blocking=True)
        context = (
            torch.autocast("cuda", dtype=amp_dtype, enabled=True)
            if amp_enabled
            else nullcontext()
        )
        with torch.inference_mode(), context:
            probabilities = torch.sigmoid(model(images))
        add_counts(
            totals,
            confusion_counts(probabilities, masks, valid_masks, threshold),
        )
    return metrics_from_counts(totals)


def evaluate_checkpoint(checkpoint_path: Path | None = None) -> dict:
    config = load_config()
    device = torch.device(config["device"])
    if device.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA is configured but unavailable.")
    run_dir = workspace_path(config["checkpoint_directory"])
    checkpoint_path = checkpoint_path or run_dir / "best.pt"
    checkpoint_path = checkpoint_path.resolve()
    try:
        checkpoint_path.relative_to(run_dir.resolve())
    except ValueError as exc:
        raise ValueError("Evaluation checkpoint must be inside the configured run directory.") from exc
    if not checkpoint_path.is_file():
        raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")

    model = ResNet34UNet(
        pretrained=True,
        weights_path=workspace_path(config["pretrained_weights"]),
    ).to(device)
    checkpoint = torch.load(checkpoint_path, map_location=device, weights_only=True)
    model.load_state_dict(checkpoint["model_state"], strict=True)

    dataset = ForestPatchDataset("val", config=config)
    loader = make_loader(
        dataset,
        batch_size=config["batch_size"],
        shuffle=False,
        seed=config["seed"],
        pin_memory=device.type == "cuda",
    )
    metrics = evaluate_model(
        model,
        loader,
        device,
        threshold=config["threshold"],
        mixed_precision=config["mixed_precision"],
        mixed_precision_dtype=config["mixed_precision_dtype"],
    )
    result = {
        "checkpoint": str(checkpoint_path),
        "split": "val",
        "patches": len(dataset),
        "threshold": config["threshold"],
        "metrics": metrics,
        "cloud_mask_status": "nodata-only; no cloud QA source available",
    }
    report_path = run_dir / "evaluation.json"
    report_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path)
    args = parser.parse_args()
    print(json.dumps(evaluate_checkpoint(args.checkpoint), indent=2))


if __name__ == "__main__":
    main()
