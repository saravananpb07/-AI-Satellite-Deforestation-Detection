"""Train the isolated ResNet34 U-Net forest-cover model."""

import json
import os
import random
from contextlib import nullcontext
from pathlib import Path

import numpy as np
import torch

from .config import load_config, workspace_path
from .data import ForestPatchDataset, make_loader
from .evaluate import evaluate_model
from .losses import masked_bce_dice_loss
from .model import ResNet34UNet


WORKSPACE = Path(__file__).resolve().parent


def seed_everything(seed: int, deterministic: bool) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = deterministic
    torch.backends.cudnn.benchmark = not deterministic


def _atomic_save(state: dict, path: Path) -> None:
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    try:
        torch.save(state, temporary_path)
        os.replace(temporary_path, path)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()


def train() -> dict:
    config = load_config()
    seed_everything(config["seed"], config["deterministic"])
    device = torch.device(config["device"])
    if device.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA is configured but unavailable.")

    run_dir = workspace_path(config["checkpoint_directory"])
    if run_dir.exists() and any(run_dir.iterdir()):
        raise FileExistsError(
            f"Run directory is not empty; refusing to overwrite: {run_dir}"
        )
    run_dir.mkdir(parents=True, exist_ok=True)

    train_dataset = ForestPatchDataset("train", config=config)
    val_dataset = ForestPatchDataset("val", config=config)
    train_loader = make_loader(
        train_dataset,
        batch_size=config["batch_size"],
        shuffle=True,
        seed=config["seed"],
        pin_memory=device.type == "cuda",
    )
    val_loader = make_loader(
        val_dataset,
        batch_size=config["batch_size"],
        shuffle=False,
        seed=config["seed"],
        pin_memory=device.type == "cuda",
    )

    model = ResNet34UNet(
        pretrained=True,
        weights_path=workspace_path(config["pretrained_weights"]),
    ).to(device)
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=config["learning_rate"],
        weight_decay=config["weight_decay"],
    )
    amp_enabled = config["mixed_precision"] and device.type == "cuda"
    amp_dtype = (
        torch.float16
        if config["mixed_precision_dtype"] == "float16"
        else torch.bfloat16
    )
    scaler = torch.amp.GradScaler("cuda", enabled=amp_enabled)
    best_iou = -1.0
    epochs_without_improvement = 0

    for epoch in range(1, config["epochs"] + 1):
        model.train()
        train_sampler = train_loader.batch_sampler
        if hasattr(train_sampler, "set_epoch"):
            train_sampler.set_epoch(epoch)
        loss_total = 0.0
        batch_count = 0
        for images, masks, valid_masks in train_loader:
            images = images.to(device, non_blocking=True)
            masks = masks.to(device, non_blocking=True)
            valid_masks = valid_masks.to(device, non_blocking=True)
            optimizer.zero_grad(set_to_none=True)
            context = (
                torch.autocast("cuda", dtype=amp_dtype, enabled=True)
                if amp_enabled
                else nullcontext()
            )
            with context:
                logits = model(images)
                loss = masked_bce_dice_loss(
                    logits,
                    masks,
                    valid_masks,
                    bce_weight=config["bce_weight"],
                    dice_weight=config["dice_weight"],
                )
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            loss_total += float(loss.detach().item())
            batch_count += 1

        validation = evaluate_model(
            model,
            val_loader,
            device,
            threshold=config["threshold"],
            mixed_precision=config["mixed_precision"],
            mixed_precision_dtype=config["mixed_precision_dtype"],
        )
        epoch_result = {
            "epoch": epoch,
            "train_loss": loss_total / max(batch_count, 1),
            "validation": validation,
        }
        checkpoint_state = {
            "epoch": epoch,
            "model_state": model.state_dict(),
            "optimizer_state": optimizer.state_dict(),
            "validation": validation,
            "config": config,
        }
        _atomic_save(checkpoint_state, run_dir / "last.pt")
        if validation["iou"] > best_iou:
            best_iou = validation["iou"]
            epochs_without_improvement = 0
            _atomic_save(checkpoint_state, run_dir / "best.pt")
        else:
            epochs_without_improvement += 1
        print(json.dumps(epoch_result))
        if epochs_without_improvement >= config["early_stopping_patience"]:
            break

    summary = {
        "best_validation_iou": best_iou,
        "epochs_completed": epoch,
        "train_patches": len(train_dataset),
        "validation_patches": len(val_dataset),
        "cloud_mask_status": "nodata-only; no cloud QA source available",
    }
    (run_dir / "training_summary.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )
    return summary


if __name__ == "__main__":
    print(json.dumps(train(), indent=2))
