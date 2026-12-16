"""Loss functions that exclude invalid pixels."""

import torch
from torch.nn import functional as F


def masked_bce_dice_loss(
    logits: torch.Tensor,
    targets: torch.Tensor,
    valid_mask: torch.Tensor,
    bce_weight: float = 1.0,
    dice_weight: float = 1.0,
    epsilon: float = 1e-6,
) -> torch.Tensor:
    if logits.shape != targets.shape or logits.shape != valid_mask.shape:
        raise ValueError("logits, targets, and valid_mask must have identical shapes.")
    if logits.ndim != 4 or logits.shape[1] != 1:
        raise ValueError("Expected binary logits shaped (batch, 1, height, width).")
    if bce_weight < 0 or dice_weight < 0 or bce_weight + dice_weight == 0:
        raise ValueError("At least one non-negative loss weight must be positive.")

    work_logits = logits.float()
    valid_boolean = valid_mask > 0.5
    valid = valid_boolean.to(dtype=work_logits.dtype)
    valid_count = valid.sum()
    if valid_count.item() == 0:
        raise ValueError("Batch contains no valid pixels.")
    targets = targets.to(dtype=work_logits.dtype)
    safe_logits = work_logits.masked_fill(~valid_boolean, 0.0)
    safe_targets = targets.masked_fill(~valid_boolean, 0.0)

    bce_map = F.binary_cross_entropy_with_logits(
        safe_logits,
        safe_targets,
        reduction="none",
    )
    bce = (bce_map * valid).sum() / valid_count

    probabilities = torch.sigmoid(safe_logits) * valid
    valid_targets = safe_targets * valid
    dice = 1.0 - (
        2.0 * (probabilities * valid_targets).sum() + epsilon
    ) / (probabilities.sum() + valid_targets.sum() + epsilon)
    return bce_weight * bce + dice_weight * dice
