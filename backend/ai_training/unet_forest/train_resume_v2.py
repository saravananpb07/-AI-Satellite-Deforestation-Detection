"""Versioned training entry point with guarded checkpoint recovery."""

import argparse
import json
from contextlib import nullcontext
from pathlib import Path

import torch

from .checkpoint_recovery_v2 import (
    CheckpointManagerV2,
    create_checkpoint_payload,
)
from .config import WORKSPACE, load_config, workspace_path
from .data import ForestPatchDataset, make_loader
from .evaluate import evaluate_model
from .losses import masked_bce_dice_loss
from .model import ResNet34UNet
from .spatial_split_v2 import DEFAULT_BUFFER_PIXELS, dataset_name
from .train import seed_everything


RUN_DIRECTORY = Path("runs/resnet34_unet_2021_spatial_v2")


def train_v2(resume: bool = False) -> dict:
    config = load_config()
    config["dataset_root"] = dataset_name(DEFAULT_BUFFER_PIXELS)
    config["checkpoint_directory"] = str(RUN_DIRECTORY)
    dataset_root = workspace_path(config["dataset_root"])
    split_report = json.loads((dataset_root / "split_report.json").read_text(encoding="utf-8"))
    if (
        split_report.get("dataset_version") != dataset_name(DEFAULT_BUFFER_PIXELS)
        or split_report.get("source_year") != 2021
        or split_report.get("buffer_pixels") != DEFAULT_BUFFER_PIXELS
    ):
        raise ValueError("Corrected dataset buffer does not match this trainer.")
    checks = split_report.get("overlap_checks", {})
    if (
        checks.get("all_source_patch_ids_unique") is not True
        or checks.get("train_val_patch_id_intersection") != 0
        or checks.get("training_patches_intersect_validation_or_buffer") != 0
        or checks.get("validation_patches_outside_validation_region") != 0
    ):
        raise ValueError("Corrected dataset split report fails spatial checks.")

    run_dir = workspace_path(str(RUN_DIRECTORY))
    manager = CheckpointManagerV2(run_dir)
    if not resume:
        manager.create_new_run()

    seed_everything(config["seed"], config["deterministic"])
    device = torch.device(config["device"])
    if device.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA is configured but unavailable.")

    train_dataset = ForestPatchDataset("train", config=config)
    val_dataset = ForestPatchDataset("val", config=config)
    train_loader = make_loader(
        train_dataset,
        config["batch_size"],
        shuffle=True,
        seed=config["seed"],
        pin_memory=device.type == "cuda",
    )
    val_loader = make_loader(
        val_dataset,
        config["batch_size"],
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

    start_epoch = 0
    epochs_completed = 0
    training_state = {"best_iou": -1.0, "epochs_without_improvement": 0}
    if resume:
        checkpoint = manager.restore(
            "last.pt",
            model,
            optimizer,
            config,
            scaler=scaler,
            map_location=device,
        )
        start_epoch = checkpoint["epoch_completed"]
        training_state.update(checkpoint["training_state"])
        if not {"best_iou", "epochs_without_improvement"}.issubset(training_state):
            raise ValueError("Resume checkpoint lacks early-stopping state.")

    for epoch in range(start_epoch + 1, config["epochs"] + 1):
        epochs_completed = epoch
        model.train()
        sampler = train_loader.batch_sampler
        if hasattr(sampler, "set_epoch"):
            sampler.set_epoch(epoch)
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
        if validation["iou"] > training_state["best_iou"]:
            training_state["best_iou"] = validation["iou"]
            training_state["epochs_without_improvement"] = 0
            is_best = True
        else:
            training_state["epochs_without_improvement"] += 1
            is_best = False

        payload = create_checkpoint_payload(
            model,
            optimizer,
            epoch,
            config,
            scaler=scaler,
            training_state=training_state,
            metadata={
                "dataset_version": dataset_name(DEFAULT_BUFFER_PIXELS),
                "validation_iou": validation["iou"],
            },
        )
        manager.save(payload, "last.pt", replace=True)
        if is_best:
            manager.save(payload, "best.pt", replace=True)
        print(
            json.dumps(
                {
                    "epoch": epoch,
                    "train_loss": loss_total / max(batch_count, 1),
                    "validation": validation,
                }
            )
        )
        if (
            training_state["epochs_without_improvement"]
            >= config["early_stopping_patience"]
        ):
            break

    summary = {
        "epochs_completed": epochs_completed,
        "best_validation_iou": training_state["best_iou"],
        "train_patches": len(train_dataset),
        "validation_patches": len(val_dataset),
        "dataset_version": dataset_name(DEFAULT_BUFFER_PIXELS),
    }
    (run_dir / "training_summary.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Resume from the managed last.pt checkpoint in the v2 run directory.",
    )
    args = parser.parse_args()
    print(json.dumps(train_v2(resume=args.resume), indent=2))


if __name__ == "__main__":
    main()
