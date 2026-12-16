"""Train and spatially evaluate the Siamese temporal change model."""

import argparse
import json
import logging
from pathlib import Path

import numpy as np
import torch
from torch.nn import functional as F
from torch.utils.data import DataLoader, Dataset

from app.ai.temporal_model import TemporalChangeNet


ROOT = Path(__file__).resolve().parent
DATASET = ROOT / "dataset" / "temporal_change"
MODEL_OUTPUT = ROOT.parent / "models" / "temporal_change.pt"
RUN_OUTPUT = ROOT / "runs" / "temporal_change"

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


class TemporalPairDataset(Dataset):
    def __init__(self, split: str):
        self.files = sorted((DATASET / split).glob("*.npz"))
        if not self.files:
            raise FileNotFoundError(f"No temporal samples found in {DATASET / split}")
        self.positive_pixels = 0
        self.valid_pixels = 0
        for path in self.files:
            with np.load(path) as sample:
                self.positive_pixels += int(sample["target"].sum())
                self.valid_pixels += int(sample["valid"].sum())

    def __len__(self) -> int:
        return len(self.files)

    def __getitem__(self, index: int):
        with np.load(self.files[index]) as sample:
            before = sample["before"].astype(np.float32) / 10_000.0
            after = sample["after"].astype(np.float32) / 10_000.0
            target = sample["target"].astype(np.float32)
            valid = sample["valid"].astype(np.float32)
        return (
            torch.from_numpy(before),
            torch.from_numpy(after),
            torch.from_numpy(target[None]),
            torch.from_numpy(valid[None]),
        )


def _masked_loss(
    logits: torch.Tensor,
    target: torch.Tensor,
    valid: torch.Tensor,
    positive_weight: torch.Tensor,
) -> torch.Tensor:
    pixel_loss = F.binary_cross_entropy_with_logits(
        logits,
        target,
        reduction="none",
        pos_weight=positive_weight,
    )
    bce = (pixel_loss * valid).sum() / valid.sum().clamp_min(1.0)
    probabilities = torch.sigmoid(logits) * valid
    masked_target = target * valid
    dice = 1.0 - (
        2.0 * (probabilities * masked_target).sum() + 1.0
    ) / (probabilities.sum() + masked_target.sum() + 1.0)
    return bce + dice


@torch.no_grad()
def evaluate(
    model,
    loader,
    device,
    amp_enabled: bool,
    amp_dtype: torch.dtype,
    positive_weight: torch.Tensor,
) -> dict:
    model.eval()
    thresholds = [round(value / 100, 2) for value in range(5, 100, 5)]
    confusion = {
        threshold: {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
        for threshold in thresholds
    }
    total_loss = 0.0
    batches = 0
    for before, after, target, valid in loader:
        before = before.to(device, non_blocking=True)
        after = after.to(device, non_blocking=True)
        target = target.to(device, non_blocking=True)
        valid = valid.to(device, non_blocking=True)
        with torch.amp.autocast(
            device_type="cuda",
            dtype=amp_dtype,
            enabled=amp_enabled,
        ):
            logits = model(before, after)
            loss = _masked_loss(logits, target, valid, positive_weight)

        actual = (target >= 0.5) & (valid > 0.5)
        probabilities = torch.sigmoid(logits)
        valid_mask = valid > 0.5
        for threshold in thresholds:
            predicted = (probabilities >= threshold) & valid_mask
            counts = confusion[threshold]
            counts["tp"] += int((predicted & actual).sum().item())
            counts["fp"] += int((predicted & ~actual & valid_mask).sum().item())
            counts["fn"] += int((~predicted & actual).sum().item())
            counts["tn"] += int((~predicted & ~actual & valid_mask).sum().item())
        total_loss += float(loss.item())
        batches += 1

    def metrics_at(threshold):
        counts = confusion[threshold]
        tp, fp, fn, tn = counts["tp"], counts["fp"], counts["fn"], counts["tn"]
        precision = tp / max(tp + fp, 1)
        recall = tp / max(tp + fn, 1)
        f1 = 2 * precision * recall / max(precision + recall, 1e-12)
        return {
            "threshold": threshold,
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "iou": tp / max(tp + fp + fn, 1),
            "true_positive_pixels": tp,
            "false_positive_pixels": fp,
            "false_negative_pixels": fn,
            "true_negative_pixels": tn,
        }

    best = max((metrics_at(threshold) for threshold in thresholds), key=lambda item: item["f1"])
    return {
        "loss": total_loss / max(batches, 1),
        **best,
        "threshold_0_5": metrics_at(0.5),
    }


def train(args):
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is unavailable; refusing to run the requested GPU training.")
    if not torch.cuda.is_bf16_supported() and args.amp_dtype == "bfloat16":
        raise RuntimeError("This GPU does not support BF16 mixed precision.")

    torch.manual_seed(args.seed)
    np.random.seed(args.seed)
    device = torch.device("cuda:0")
    amp_enabled = args.amp
    amp_dtype = torch.float16 if args.amp_dtype == "float16" else torch.bfloat16

    train_dataset = TemporalPairDataset("train")
    val_dataset = TemporalPairDataset("val")
    train_loader = DataLoader(
        train_dataset,
        batch_size=args.batch_size,
        shuffle=True,
        num_workers=0,
        pin_memory=True,
    )
    val_loader = DataLoader(
        val_dataset,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=0,
        pin_memory=True,
    )

    model = TemporalChangeNet(input_channels=4).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate, weight_decay=1e-4)
    scaler = torch.amp.GradScaler("cuda", enabled=amp_enabled and amp_dtype == torch.float16)
    if train_dataset.positive_pixels == 0:
        raise ValueError("The training split contains no positive loss pixels.")
    derived_weight = (train_dataset.valid_pixels - train_dataset.positive_pixels) / max(
        train_dataset.positive_pixels,
        1,
    )
    weight_value = args.positive_weight or min(max(derived_weight, 1.0), 1_000.0)
    positive_weight = torch.tensor([weight_value], device=device)
    logger.info(
        "Training samples=%d validation samples=%d positive_weight=%.2f "
        "train positive pixels=%d valid pixels=%d",
        len(train_dataset),
        len(val_dataset),
        weight_value,
        train_dataset.positive_pixels,
        train_dataset.valid_pixels,
    )

    RUN_OUTPUT.mkdir(parents=True, exist_ok=True)
    MODEL_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    best_f1 = -1.0
    best_metrics = None

    for epoch in range(1, args.epochs + 1):
        model.train()
        train_loss = 0.0
        batches = 0
        for before, after, target, valid in train_loader:
            before = before.to(device, non_blocking=True)
            after = after.to(device, non_blocking=True)
            target = target.to(device, non_blocking=True)
            valid = valid.to(device, non_blocking=True)
            optimizer.zero_grad(set_to_none=True)

            with torch.amp.autocast(
                device_type="cuda",
                dtype=amp_dtype,
                enabled=amp_enabled,
            ):
                logits = model(before, after)
                loss = _masked_loss(logits, target, valid, positive_weight)

            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            train_loss += float(loss.item())
            batches += 1

        metrics = evaluate(
            model,
            val_loader,
            device,
            amp_enabled,
            amp_dtype,
            positive_weight,
        )
        logger.info(
            "Epoch %d/%d train_loss=%.4f val_loss=%.4f val_f1=%.4f val_iou=%.4f "
            "precision=%.4f recall=%.4f",
            epoch,
            args.epochs,
            train_loss / max(batches, 1),
            metrics["loss"],
            metrics["f1"],
            metrics["iou"],
            metrics["precision"],
            metrics["recall"],
        )
        if metrics["f1"] > best_f1:
            best_f1 = metrics["f1"]
            best_metrics = metrics
            torch.save(
                {
                    "state_dict": model.state_dict(),
                    "input_channels": 4,
                    "architecture": "SiameseTemporalChangeNet",
                    "input_scale": 10_000.0,
                    "inference_threshold": metrics["threshold"],
                    "metrics": metrics,
                    "epochs_trained": epoch,
                    "amp": amp_enabled,
                    "amp_dtype": args.amp_dtype,
                },
                MODEL_OUTPUT,
            )

    report = {
        "model": str(MODEL_OUTPUT),
        "device": torch.cuda.get_device_name(device),
        "amp_enabled": amp_enabled,
        "amp_dtype": args.amp_dtype,
        "training_samples": len(train_dataset),
        "validation_samples": len(val_dataset),
        "positive_weight": weight_value,
        "best_validation_metrics_with_selected_threshold": best_metrics,
    }
    (RUN_OUTPUT / "evaluation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    logger.info("Best checkpoint saved to %s", MODEL_OUTPUT)
    logger.info("Evaluation report saved to %s", RUN_OUTPUT / "evaluation.json")


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--learning-rate", type=float, default=1e-3)
    parser.add_argument(
        "--positive-weight",
        type=float,
        default=0.0,
        help="Positive BCE weight; 0 derives it from the training pixel balance.",
    )
    parser.add_argument("--amp", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--amp-dtype", choices=("float16", "bfloat16"), default="float16")
    parser.add_argument("--seed", type=int, default=2021)
    return parser.parse_args()


if __name__ == "__main__":
    train(parse_args())
