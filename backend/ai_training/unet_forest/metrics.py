"""Binary segmentation metrics over valid pixels only."""

import torch


def confusion_counts(
    probabilities: torch.Tensor,
    targets: torch.Tensor,
    valid_mask: torch.Tensor,
    threshold: float = 0.5,
) -> dict[str, int]:
    if probabilities.shape != targets.shape or probabilities.shape != valid_mask.shape:
        raise ValueError("probabilities, targets, and valid_mask must have identical shapes.")
    if not 0.0 <= threshold <= 1.0:
        raise ValueError("threshold must be between 0 and 1.")

    valid = valid_mask > 0.5
    predicted = probabilities >= threshold
    actual = targets >= 0.5
    return {
        "tp": int((predicted & actual & valid).sum().item()),
        "fp": int((predicted & ~actual & valid).sum().item()),
        "fn": int((~predicted & actual & valid).sum().item()),
        "tn": int((~predicted & ~actual & valid).sum().item()),
    }


def add_counts(total: dict[str, int], batch: dict[str, int]) -> None:
    for key in ("tp", "fp", "fn", "tn"):
        total[key] += batch[key]


def metrics_from_counts(counts: dict[str, int]) -> dict[str, float | int]:
    tp, fp, fn, tn = (int(counts[key]) for key in ("tp", "fp", "fn", "tn"))
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    union = tp + fp + fn
    iou = tp / union if union else 0.0
    dice_denominator = 2 * tp + fp + fn
    dice = 2 * tp / dice_denominator if dice_denominator else 0.0
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": precision,
        "recall": recall,
        "iou": iou,
        "dice": dice,
    }
