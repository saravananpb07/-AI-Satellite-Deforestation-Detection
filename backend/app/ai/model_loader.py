"""Load the forest-segmentation and temporal-change models once at startup."""

import logging
from pathlib import Path

from app.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

_model = None
_temporal_model = None
_temporal_device = None
_temporal_threshold = 0.5
_unet_model = None
_unet_device = None
_unet_normalization = None
_unet_metadata = {}
_model_loaded = False
_use_mock = True


def load_model() -> bool:
    """Load available model checkpoints and report whether segmentation is active."""
    global _model, _temporal_model, _temporal_device, _temporal_threshold
    global _unet_model, _unet_device, _unet_normalization, _unet_metadata
    global _model_loaded, _use_mock

    _model = None
    _temporal_model = None
    _temporal_device = None
    _temporal_threshold = settings.model_confidence_threshold
    _unet_model = None
    _unet_device = None
    _unet_normalization = None
    _unet_metadata = {}
    _model_loaded = False
    _use_mock = True

    model_path = Path(settings.model_path)
    if not model_path.is_file():
        logger.warning(
            "Forest segmentation model not found at '%s'; mock inference is enabled.",
            model_path,
        )
    else:
        try:
            from ultralytics import YOLO

            _model = YOLO(str(model_path))
            _model_loaded = True
            _use_mock = False
            logger.info("Forest segmentation model loaded from '%s'", model_path)
        except ImportError:
            logger.error("ultralytics is required to load the forest segmentation model.")
        except Exception:
            logger.exception("Failed to load forest segmentation model from '%s'", model_path)

    temporal_path = Path(settings.temporal_model_path)
    if not temporal_path.is_file():
        logger.warning(
            "Temporal change model not found at '%s'; temporal comparisons are unavailable.",
            temporal_path,
        )
    else:
        try:
            import torch
            from app.ai.temporal_model import TemporalChangeNet

            _temporal_device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
            checkpoint = torch.load(
                temporal_path,
                map_location=_temporal_device,
                weights_only=True,
            )
            _temporal_model = TemporalChangeNet(
                input_channels=int(checkpoint.get("input_channels", 4))
            )
            _temporal_model.load_state_dict(checkpoint["state_dict"])
            _temporal_model.to(_temporal_device)
            _temporal_model.eval()
            _temporal_threshold = float(
                checkpoint.get("inference_threshold", settings.model_confidence_threshold)
            )
            logger.info(
                "Temporal change model loaded from '%s' on %s",
                temporal_path,
                _temporal_device,
            )
        except Exception:
            logger.exception("Failed to load temporal change model from '%s'", temporal_path)

    unet_path = Path(settings.unet_model_path)
    norm_path = Path(settings.unet_normalization_path)
    if not unet_path.is_file():
        logger.warning(
            "U-Net forest-cover model not found at '%s'; static 4-band forest segmentation is unavailable.",
            unet_path,
        )
    else:
        try:
            import torch
            from ai_training.unet_forest.model import ResNet34UNet
            from ai_training.unet_forest.normalization import load_normalization

            _unet_device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
            _unet_normalization = load_normalization(norm_path)
            checkpoint = torch.load(
                unet_path,
                map_location=_unet_device,
                weights_only=False,
            )
            _unet_model = ResNet34UNet(pretrained=False)
            _unet_model.load_state_dict(checkpoint["model_state"])
            _unet_model.to(_unet_device)
            _unet_model.eval()
            _unet_metadata = {
                "epoch_completed": checkpoint.get("epoch_completed"),
                "best_iou": checkpoint.get("training_state", {}).get("best_iou"),
            }
            logger.info(
                "U-Net forest-cover model loaded from '%s' on %s (epoch=%s, best_iou=%s)",
                unet_path,
                _unet_device,
                _unet_metadata.get("epoch_completed"),
                _unet_metadata.get("best_iou"),
            )
        except Exception:
            logger.exception("Failed to load U-Net forest-cover model from '%s'", unet_path)
            _unet_model = None

    return _model_loaded


def get_model():
    """Return the loaded YOLO forest segmentation model, if available."""
    return _model


def get_temporal_model():
    """Return the loaded temporal model and its device, if available."""
    return _temporal_model, _temporal_device, _temporal_threshold


def get_unet_model():
    """Return the loaded ResNet34 U-Net model, device, and normalization config."""
    return _unet_model, _unet_device, _unet_normalization


def is_mock_mode() -> bool:
    """Return whether the forest segmentation model is unavailable."""
    return _use_mock


def get_model_info() -> dict:
    """Return model metadata for the /api/model/status endpoint."""
    temporal_loaded = _temporal_model is not None
    unet_loaded = _unet_model is not None
    status = "active" if _model_loaded and temporal_loaded else (
        "partial" if (_model_loaded or unet_loaded) else "mock"
    )
    return {
        "name": settings.model_name,
        "architecture": "ResNet34 U-Net + YOLOv8 segmentation + Siamese temporal change model",
        "version": settings.model_version,
        "status": status,
        "model_path": settings.model_path,
        "model_loaded": _model_loaded,
        "temporal_model_path": settings.temporal_model_path,
        "temporal_model_loaded": temporal_loaded,
        "unet_model_path": settings.unet_model_path,
        "unet_model_loaded": unet_loaded,
        "unet_metadata": _unet_metadata,
        "mock_mode": _use_mock,
    }
