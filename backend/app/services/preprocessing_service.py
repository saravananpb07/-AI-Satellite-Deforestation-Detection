"""Image preprocessing pipeline for satellite imagery.

Validates, cloud/shadow-masks, normalises, and prepares Sentinel-2 / RGB
imagery for downstream segmentation and temporal change detection.
"""

import logging
from dataclasses import dataclass
from pathlib import Path

from app.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# Sentinel-2 Scene Classification Layer (SCL) classes for cloud/shadow:
# 3: Cloud shadows, 8: Cloud medium prob, 9: Cloud high prob, 10: Thin cirrus
_SCL_CLOUD_SHADOW_CLASSES = {3, 8, 9, 10}


@dataclass
class PreprocessedImage:
    image_path: str
    width: int
    height: int
    channels: int
    cloud_coverage: float
    normalised: bool
    valid: bool
    message: str = ""


def validate_image(image_path: str) -> bool:
    """Validate that the image file exists, has a supported format, and can be read."""
    path = Path(image_path)
    if not path.is_file():
        logger.warning("Image not found: %s", image_path)
        return False
    suffix = path.suffix.lower()
    if suffix not in {".tif", ".tiff", ".jpg", ".jpeg", ".png"}:
        logger.warning("Unsupported image format: %s", suffix)
        return False
    try:
        if suffix in {".tif", ".tiff"}:
            import rasterio
            with rasterio.open(path) as src:
                if src.width <= 0 or src.height <= 0 or src.count <= 0:
                    return False
        else:
            from PIL import Image
            with Image.open(path) as img:
                img.verify()
        return True
    except Exception as exc:
        logger.warning("Corrupt or unreadable image '%s': %s", image_path, exc)
        return False


def apply_cloud_mask(image_path: str, cloud_coverage: float) -> bool:
    """Validate cloud/shadow coverage against the threshold and raster valid pixels."""
    max_cloud_coverage = 30.0
    if cloud_coverage > max_cloud_coverage:
        logger.info(
            "Cloud coverage %.1f%% exceeds threshold %.1f%%",
            cloud_coverage, max_cloud_coverage,
        )
        return False

    path = Path(image_path)
    if path.suffix.lower() in {".tif", ".tiff"}:
        try:
            import numpy as np
            import rasterio

            with rasterio.open(path) as src:
                data = src.read()
                if data.shape[0] >= 5:
                    # Treat 5th band as SCL if present
                    scl = data[4]
                    cloudy = np.isin(scl, list(_SCL_CLOUD_SHADOW_CLASSES))
                    valid = (scl != 0) & (~cloudy)
                else:
                    valid = np.any(data[:min(4, data.shape[0])] != 0, axis=0)
                valid_ratio = float(np.mean(valid))
                if valid_ratio < 0.2:
                    logger.info("Valid pixel ratio %.2f too low after cloud/nodata mask", valid_ratio)
                    return False
        except Exception as exc:
            logger.warning("Failed cloud/nodata check for '%s': %s", image_path, exc)
            return False

    return True


def normalise_image(image_path: str) -> str:
    """Prepare normalised image representation without altering georeferenced GeoTIFFs."""
    path = Path(image_path)
    if path.suffix.lower() in {".tif", ".tiff"}:
        # Four-band GeoTIFFs are normalised on-the-fly using frozen normalization.json
        return str(path)

    processed_dir = Path(settings.processed_data_dir)
    processed_dir.mkdir(parents=True, exist_ok=True)
    out_path = processed_dir / f"{path.stem}_norm{path.suffix}"
    try:
        from PIL import Image, ImageOps
        with Image.open(path) as img:
            rgb = img.convert("RGB")
            rgb = ImageOps.autocontrast(rgb, cutoff=1)
            rgb.save(out_path)
        return str(out_path)
    except Exception as exc:
        logger.warning("Normalisation fallback for '%s': %s", image_path, exc)
        return str(path)


def resize_for_inference(image_path: str, target_size: tuple = (640, 640)) -> str:
    """Resize RGB preview images to target inference size; preserve GeoTIFF grids."""
    path = Path(image_path)
    if path.suffix.lower() in {".tif", ".tiff"}:
        return str(path)

    try:
        from PIL import Image
        with Image.open(path) as img:
            if img.size == target_size:
                return str(path)
            resized = img.convert("RGB").resize(target_size, Image.Resampling.BILINEAR)
            processed_dir = Path(settings.processed_data_dir)
            processed_dir.mkdir(parents=True, exist_ok=True)
            out_path = processed_dir / f"{path.stem}_{target_size[0]}x{target_size[1]}{path.suffix}"
            resized.save(out_path)
            return str(out_path)
    except Exception as exc:
        logger.warning("Resize fallback for '%s': %s", image_path, exc)
        return str(path)


def _inspect_dimensions(image_path: str) -> tuple[int, int, int]:
    path = Path(image_path)
    if path.suffix.lower() in {".tif", ".tiff"}:
        import rasterio
        with rasterio.open(path) as src:
            return src.width, src.height, src.count
    from PIL import Image
    with Image.open(path) as img:
        w, h = img.size
        c = len(img.getbands())
        return w, h, c


def preprocess_satellite_image(
    image_path: str,
    cloud_coverage: float = 0.0,
) -> PreprocessedImage:
    """Full preprocessing pipeline: validation, cloud/shadow masking, normalisation, and sizing."""
    logger.info("Starting preprocessing pipeline for: %s", image_path)

    if not validate_image(image_path):
        return PreprocessedImage(
            image_path=image_path, width=0, height=0, channels=0,
            cloud_coverage=cloud_coverage, normalised=False, valid=False,
            message="Image validation failed",
        )

    if not apply_cloud_mask(image_path, cloud_coverage):
        return PreprocessedImage(
            image_path=image_path, width=0, height=0, channels=0,
            cloud_coverage=cloud_coverage, normalised=False, valid=False,
            message=f"Cloud coverage too high or insufficient valid pixels: {cloud_coverage}%",
        )

    normalised_path = normalise_image(image_path)
    final_path = resize_for_inference(normalised_path)
    width, height, channels = _inspect_dimensions(final_path)

    logger.info("Preprocessing complete: %s (%dx%dx%d)", final_path, width, height, channels)
    return PreprocessedImage(
        image_path=final_path,
        width=width, height=height, channels=channels,
        cloud_coverage=cloud_coverage,
        normalised=True,
        valid=True,
        message="Preprocessing completed successfully",
    )
