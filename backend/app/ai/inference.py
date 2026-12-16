"""AI inference service for deforestation detection.

Supports:
- Real YOLOv8 inference (when model is available)
- Mock inference (for development and demo)
"""

import logging
import random
from dataclasses import dataclass, field
from typing import List, Optional

from app.ai.model_loader import get_model, get_temporal_model, get_unet_model, is_mock_mode
from app.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


@dataclass
class BoundingBoxResult:
    x: float
    y: float
    width: float
    height: float
    confidence: float
    label: str = "Deforestation"


@dataclass
class InferenceResult:
    deforestation_detected: bool
    confidence: float
    bounding_boxes: List[BoundingBoxResult] = field(default_factory=list)
    deforestation_ratio: float = 0.0
    affected_area: float = 0.0
    previous_forest_area: float = 0.0
    current_forest_area: float = 0.0
    model_name: str = "CNN + YOLOv8"
    model_version: str = "v1.0"
    is_mock: bool = False
    message: str = ""
    forest_coverage_ratio: float = 0.0
    temporal_comparison_available: bool = False


# ---------------------------------------------------------------------------
# Mock inference — clearly identified; must NOT be passed off as real results
# ---------------------------------------------------------------------------

_MOCK_SCENARIOS = [
    {
        "detected": True,
        "confidence": 94.2,
        "ratio": 18.7,
        "affected": 23.3,
        "previous": 124.5,
        "current": 101.2,
        "boxes": [
            {"x": 152, "y": 89, "w": 210, "h": 180, "conf": 96.1},
            {"x": 380, "y": 220, "w": 140, "h": 120, "conf": 92.4},
            {"x": 55, "y": 310, "w": 95, "h": 85, "conf": 89.7},
        ],
    },
    {
        "detected": True,
        "confidence": 91.8,
        "ratio": 7.3,
        "affected": 14.8,
        "previous": 203.4,
        "current": 188.6,
        "boxes": [
            {"x": 190, "y": 130, "w": 160, "h": 130, "conf": 93.2},
            {"x": 320, "y": 280, "w": 110, "h": 95, "conf": 88.5},
        ],
    },
]


def _run_mock_inference(forest_area: float = 124.5) -> InferenceResult:
    """Return a mock inference result. Clearly labelled as mock."""
    scenario = random.choice(_MOCK_SCENARIOS)
    logger.info("[MOCK INFERENCE] Returning simulated detection result")
    boxes = [
        BoundingBoxResult(x=b["x"], y=b["y"], width=b["w"], height=b["h"],
                          confidence=b["conf"], label="Deforestation")
        for b in scenario["boxes"]
    ]
    return InferenceResult(
        deforestation_detected=scenario["detected"],
        confidence=scenario["confidence"],
        bounding_boxes=boxes,
        deforestation_ratio=scenario["ratio"],
        affected_area=scenario["affected"],
        previous_forest_area=scenario["previous"],
        current_forest_area=scenario["current"],
        model_name=settings.model_name,
        model_version=settings.model_version,
        is_mock=True,
        message="[DEMO] This is a simulated inference result. Connect the real trained model for actual detections.",
    )


def _estimate_unet_forest_coverage(raster_path: str) -> Optional[float]:
    """Run static ResNet34 U-Net forest-cover segmentation on a 4-band GeoTIFF."""
    unet_model, unet_device, unet_norm = get_unet_model()
    if unet_model is None or unet_device is None or unet_norm is None:
        return None

    import numpy as np
    import rasterio
    import torch
    from torch.nn import functional as F

    with rasterio.open(raster_path) as src:
        if src.count < 4:
            return None
        band_data = src.read((1, 2, 3, 4)).astype(np.float32)

    valid_mask = np.all(band_data > 0, axis=0)
    if not np.any(valid_mask):
        return 0.0

    scale = float(unet_norm["reflectance_scale"])
    reflectance = band_data * scale
    mean = np.asarray(
        unet_norm["rgb"]["mean"] + [unet_norm["nir"]["mean"]],
        dtype=np.float32,
    )[:, None, None]
    std = np.asarray(
        unet_norm["rgb"]["std"] + [unet_norm["nir"]["std"]],
        dtype=np.float32,
    )[:, None, None]
    normalized = (reflectance - mean) / std
    normalized[:, ~valid_mask] = 0.0

    tensor = torch.from_numpy(normalized).unsqueeze(0).to(unet_device)
    valid_tensor = torch.from_numpy(valid_mask.astype(np.float32)).unsqueeze(0).unsqueeze(0).to(unet_device)
    if tensor.shape[-2:] != (256, 256):
        tensor = F.interpolate(tensor, size=(256, 256), mode="bilinear", align_corners=False)
        valid_tensor = F.interpolate(valid_tensor, size=(256, 256), mode="nearest")

    with torch.inference_mode():
        probs = torch.sigmoid(unet_model(tensor))
    valid_bool = valid_tensor > 0.5
    valid_count = int(valid_bool.sum().item())
    if valid_count == 0:
        return 0.0
    forest_pixels = int(((probs >= 0.5) & valid_bool).sum().item())
    return round(forest_pixels / valid_count * 100.0, 2)


def _run_real_inference(
    image_path: str,
    forest_area: float = 124.5,
    previous_temporal_image_path: Optional[str] = None,
    current_temporal_image_path: Optional[str] = None,
) -> InferenceResult:
    """Run forest segmentation and, when aligned inputs exist, temporal inference."""
    import numpy as np
    import torch

    model = get_model()
    if model is None:
        raise RuntimeError("Forest segmentation model not loaded")

    forest_coverage = None
    if current_temporal_image_path:
        forest_coverage = _estimate_unet_forest_coverage(current_temporal_image_path)

    if forest_coverage is None:
        segmentation_results = model(image_path, conf=settings.model_confidence_threshold)
        forest_pixels = 0
        image_pixels = 0
        for result in segmentation_results:
            if result.masks is not None and result.masks.data.numel():
                forest_mask = result.masks.data > 0.5
                forest_pixels += int(forest_mask.any(dim=0).sum().item())
                image_pixels += int(forest_mask.shape[-2] * forest_mask.shape[-1])
        forest_coverage = round(forest_pixels / max(image_pixels, 1) * 100.0, 2)

    temporal_model, temporal_device, temporal_threshold = get_temporal_model()
    if not previous_temporal_image_path or not current_temporal_image_path:
        return InferenceResult(
            deforestation_detected=False,
            confidence=0.0,
            model_name=settings.model_name,
            model_version=settings.model_version,
            is_mock=False,
            message="Forest segmentation completed; an aligned before/after pair is required for change detection.",
            forest_coverage_ratio=forest_coverage,
        )
    if temporal_model is None or temporal_device is None:
        raise RuntimeError("TEMPORAL_MODEL_MISSING: The temporal change checkpoint is not loaded.")

    import rasterio

    with rasterio.open(previous_temporal_image_path) as previous:
        if previous.count != 4:
            raise ValueError(f"Expected four bands in {previous_temporal_image_path}")
        previous_data = previous.read((1, 2, 3, 4))
        previous_transform = previous.transform
        previous_crs = previous.crs
    with rasterio.open(current_temporal_image_path) as current:
        if current.count != 4:
            raise ValueError(f"Expected four bands in {current_temporal_image_path}")
        if (
            current.shape != previous_data.shape[1:]
            or current.transform != previous_transform
            or current.crs != previous_crs
        ):
            raise ValueError("Before/after Sentinel-2 temporal rasters are not co-registered.")
        current_data = current.read((1, 2, 3, 4))

    before_tensor = torch.from_numpy(
        previous_data.astype(np.float32) / 10_000.0
    ).unsqueeze(0).to(temporal_device)
    after_tensor = torch.from_numpy(
        current_data.astype(np.float32) / 10_000.0
    ).unsqueeze(0).to(temporal_device)
    with torch.inference_mode():
        probabilities = torch.sigmoid(temporal_model(before_tensor, after_tensor))[0, 0]
    valid_pixels = (
        np.any(previous_data != 0, axis=0)
        & np.any(current_data != 0, axis=0)
    )
    valid_mask = torch.from_numpy(valid_pixels).to(temporal_device)
    changed = (probabilities >= temporal_threshold) & valid_mask
    changed_pixels = int(changed.sum().item())
    valid_pixel_count = int(valid_mask.sum().item())
    if valid_pixel_count == 0:
        raise ValueError("Temporal Sentinel-2 pair contains no valid pixels.")
    estimated_ratio = changed_pixels / valid_pixel_count * 100.0
    affected = round(forest_area * estimated_ratio / 100.0, 1)
    alert_threshold_met = estimated_ratio >= settings.deforestation_alert_threshold
    confidence = (
        float(probabilities[changed].mean().item() * 100.0)
        if changed_pixels
        else 0.0
    )
    boxes = []
    if changed_pixels:
        coordinates = torch.nonzero(changed, as_tuple=False)
        y_min, x_min = coordinates.min(dim=0).values.tolist()
        y_max, x_max = coordinates.max(dim=0).values.tolist()
        boxes.append(BoundingBoxResult(
            x=float(x_min),
            y=float(y_min),
            width=float(x_max - x_min + 1),
            height=float(y_max - y_min + 1),
            confidence=round(confidence, 1),
            label="Forest loss",
        ))

    return InferenceResult(
        deforestation_detected=alert_threshold_met,
        confidence=round(confidence, 1),
        bounding_boxes=boxes,
        deforestation_ratio=round(estimated_ratio, 2),
        affected_area=affected,
        previous_forest_area=forest_area,
        current_forest_area=round(forest_area - affected, 1),
        model_name=settings.model_name,
        model_version=settings.model_version,
        is_mock=False,
        message=(
            f"Temporal model detected forest loss in {estimated_ratio:.2f}% of the image."
            if alert_threshold_met
            else (
                f"Temporal model estimated {estimated_ratio:.2f}% forest loss, "
                f"below the {settings.deforestation_alert_threshold:.2f}% alert threshold."
                if changed_pixels
                else "No forest loss detected by the temporal model."
            )
        ),
        forest_coverage_ratio=round(forest_coverage, 2),
        temporal_comparison_available=True,
    )


def run_inference(
    image_path: str,
    forest_area: float = 124.5,
    previous_temporal_image_path: Optional[str] = None,
    current_temporal_image_path: Optional[str] = None,
) -> InferenceResult:
    """
    Main inference entry point.
    Routes to mock or real inference depending on model availability and DEMO_MODE.
    """
    if not settings.demo_mode:
        if is_mock_mode():
            logger.error("REAL_MODE is active, but the trained YOLO model (.pt) is missing. AI stage is BLOCKED.")
            raise RuntimeError("MODEL_MISSING: The AI stage is blocked because the trained .pt model is missing in REAL_MODE.")
        return _run_real_inference(
            image_path,
            forest_area,
            previous_temporal_image_path,
            current_temporal_image_path,
        )
        
    # In DEMO_MODE, we can fall back to mock if the model is missing
    if is_mock_mode():
        return _run_mock_inference(forest_area)
    return _run_real_inference(
        image_path,
        forest_area,
        previous_temporal_image_path,
        current_temporal_image_path,
    )
