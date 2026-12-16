"""Prepare real satellite imagery and public reference labels for training."""

import json
import logging
import random
from pathlib import Path

import numpy as np
import rasterio
import yaml
from rasterio.warp import Resampling, reproject
from rasterio.windows import Window, transform as window_transform


ROOT = Path(__file__).resolve().parent
DATASET = ROOT / "dataset"
SOURCES = ROOT / "source_data"
PATCH_SIZE = 256
TEMPORAL_PATCH_SIZE = 128
VALIDATION_QUADRANT = "southeast"

WORLD_COVER_2020 = SOURCES / "worldcover_2020_N09E075.tif"
WORLD_COVER_2021 = SOURCES / "worldcover_2021_N09E075.tif"
SENTINEL_2020 = SOURCES / "sentinel2_rgbnir_2020_N11E076.tif"
SENTINEL_2021 = SOURCES / "sentinel2_rgbnir_2021_N11E076.tif"
HANSEN_LOSS = SOURCES / "hansen_lossyear_20N070E.tif"

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def _read_sources():
    paths = (WORLD_COVER_2020, WORLD_COVER_2021, SENTINEL_2020, SENTINEL_2021, HANSEN_LOSS)
    missing = [str(path) for path in paths if not path.is_file()]
    if missing:
        raise FileNotFoundError("Required source rasters are missing: " + ", ".join(missing))

    return (
        rasterio.open(WORLD_COVER_2020),
        rasterio.open(WORLD_COVER_2021),
        rasterio.open(SENTINEL_2020),
        rasterio.open(SENTINEL_2021),
        rasterio.open(HANSEN_LOSS),
    )


def _forest_mask_polygons(mask: np.ndarray) -> list[str]:
    """Convert a binary mask to YOLO segmentation polygon rows."""
    import cv2

    rows = []
    contours, _ = cv2.findContours(
        mask.astype(np.uint8),
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE,
    )
    for contour in contours:
        if cv2.contourArea(contour) < 4:
            continue
        points = cv2.approxPolyDP(contour, epsilon=1.5, closed=True).reshape(-1, 2)
        if len(points) < 3:
            continue
        normalized = [
            f"{min(1.0, max(0.0, x / mask.shape[1])):.6f} "
            f"{min(1.0, max(0.0, y / mask.shape[0])):.6f}"
            for x, y in points.tolist()
        ]
        rows.append("0 " + " ".join(normalized))
    return rows


def _is_validation_patch(row: int, col: int, height: int, width: int) -> bool:
    return row >= height // 2 and col >= width // 2


def prepare_segmentation(worldcover_2021, sentinel_2021) -> dict:
    from PIL import Image

    image_dir = DATASET / "images"
    label_dir = DATASET / "labels"
    counts = {"train": 0, "val": 0}
    forest_pixels = {"train": 0, "val": 0}
    polygons = {"train": 0, "val": 0}

    # WorldCover tile N09E075 and Sentinel-2 tile N11E076 overlap over
    # longitude 76-77 and latitude 11-12.
    map_col_offset = 12_000
    map_row_offset = 0
    height, width = sentinel_2021.height, sentinel_2021.width

    for row in range(0, height - PATCH_SIZE + 1, PATCH_SIZE):
        for col in range(0, width - PATCH_SIZE + 1, PATCH_SIZE):
            split = "val" if _is_validation_patch(row, col, height, width) else "train"
            source_window = Window(col, row, PATCH_SIZE, PATCH_SIZE)
            label_window = Window(
                map_col_offset + col,
                map_row_offset + row,
                PATCH_SIZE,
                PATCH_SIZE,
            )
            landcover = worldcover_2021.read(1, window=label_window)
            valid = landcover != 0
            if valid.mean() < 0.90:
                continue

            forest = (landcover == 10) & valid
            rgbnir = sentinel_2021.read((1, 2, 3), window=source_window)
            rgb = np.moveaxis(
                np.clip(rgbnir / 10_000.0 * 2.5 * 255.0, 0, 255),
                0,
                -1,
            ).astype(np.uint8)
            stem = f"s2_2021_r{row:05d}_c{col:05d}"
            Image.fromarray(rgb, mode="RGB").save(
                image_dir / split / f"{stem}.jpg",
                quality=95,
                optimize=True,
            )
            label_rows = _forest_mask_polygons(forest)
            (label_dir / split / f"{stem}.txt").write_text(
                "\n".join(label_rows),
                encoding="utf-8",
            )
            counts[split] += 1
            forest_pixels[split] += int(forest.sum())
            polygons[split] += len(label_rows)

    config = {
        "path": str(DATASET.resolve()),
        "train": "images/train",
        "val": "images/val",
        "names": {0: "Forest"},
    }
    (ROOT / "dataset.yaml").write_text(
        yaml.safe_dump(config, sort_keys=False),
        encoding="utf-8",
    )
    return {
        "images": counts,
        "forest_pixels": forest_pixels,
        "forest_polygons": polygons,
        "patch_size": PATCH_SIZE,
        "validation_split": "southeast spatial quadrant",
        "label": "ESA WorldCover 2021 class 10 (Tree cover); 0/no-data pixels omitted",
    }


def _read_worldcover_on_hansen_grid(worldcover_2020, hansen, hansen_window) -> np.ndarray:
    source_window = Window(12_000, 0, 12_000, 12_000)
    source = worldcover_2020.read(1, window=source_window)
    destination = np.zeros(
        (int(hansen_window.height), int(hansen_window.width)),
        dtype=np.uint8,
    )
    reproject(
        source=source,
        destination=destination,
        src_transform=window_transform(source_window, worldcover_2020.transform),
        src_crs=worldcover_2020.crs,
        src_nodata=0,
        dst_transform=hansen.window_transform(hansen_window),
        dst_crs=hansen.crs,
        dst_nodata=0,
        resampling=Resampling.nearest,
    )
    return destination


def _downsample_sentinel_patch(source, row: int, col: int, patch_size: int) -> np.ndarray:
    scale = 3
    window = Window(col * scale, row * scale, patch_size * scale, patch_size * scale)
    data = source.read((1, 2, 3, 4), window=window)
    if data.shape != (4, patch_size * scale, patch_size * scale):
        raise ValueError(f"Unexpected Sentinel patch shape: {data.shape}")
    return (
        data.reshape(4, patch_size, scale, patch_size, scale)
        .mean(axis=(2, 4))
        .round()
        .astype(np.uint16)
    )


def prepare_temporal(worldcover_2020, sentinel_2020, sentinel_2021, hansen) -> dict:
    temporal_root = DATASET / "temporal_change"
    temporal_root.mkdir(parents=True, exist_ok=True)

    row0, col0 = hansen.index(76, 12)
    row1, col1 = hansen.index(77, 11)
    hansen_window = Window(col0, row0, col1 - col0, row1 - row0)
    loss_year = hansen.read(1, window=hansen_window)
    forest_2020 = _read_worldcover_on_hansen_grid(worldcover_2020, hansen, hansen_window) == 10
    valid = forest_2020 | (loss_year == 21)
    target = loss_year == 21

    patch_size = TEMPORAL_PATCH_SIZE
    height, width = loss_year.shape
    candidates = {"train_positive": [], "train_negative": [], "val": []}
    for row in range(0, height - patch_size + 1, patch_size):
        for col in range(0, width - patch_size + 1, patch_size):
            patch_valid = valid[row : row + patch_size, col : col + patch_size]
            patch_target = target[row : row + patch_size, col : col + patch_size]
            if patch_valid.sum() == 0:
                continue
            if _is_validation_patch(row, col, height, width):
                candidates["val"].append((row, col))
            elif patch_target.any():
                candidates["train_positive"].append((row, col))
            elif patch_valid.mean() >= 0.10:
                candidates["train_negative"].append((row, col))

    if not candidates["train_positive"]:
        raise ValueError("No 2021 forest-loss training patches were found in this tile.")
    if not any(target[row : row + patch_size, col : col + patch_size].any()
               for row, col in candidates["val"]):
        raise ValueError("The spatial validation quadrant has no 2021 loss patches.")

    random.Random(2021).shuffle(candidates["train_negative"])
    negative_limit = min(
        len(candidates["train_negative"]),
        max(32, len(candidates["train_positive"]) * 3),
    )
    selected = {
        "train": candidates["train_positive"] + candidates["train_negative"][:negative_limit],
        "val": candidates["val"],
    }

    summary = {
        "patches": {"train": 0, "val": 0},
        "positive_patches": {"train": 0, "val": 0},
        "positive_pixels": {"train": 0, "val": 0},
        "valid_pixels": {"train": 0, "val": 0},
        "patch_size": patch_size,
        "ground_truth": "Hansen/UMD/Google/USGS/NASA GFC-2024-v1.12 lossyear == 21",
        "input": "ESA WorldCover Sentinel-2 2020/2021 annual RGBNIR composites, averaged to Hansen grid",
        "validation_split": "southeast spatial quadrant; all eligible patches retained",
        "training_negative_sampling": "up to 3 negative patches per positive patch",
    }

    for split, coords in selected.items():
        out_dir = temporal_root / split
        out_dir.mkdir(parents=True, exist_ok=True)
        for row, col in coords:
            patch_valid = valid[row : row + patch_size, col : col + patch_size].astype(np.uint8)
            patch_target = target[row : row + patch_size, col : col + patch_size].astype(np.uint8)
            if not patch_target.any() and not patch_valid.any():
                continue
            before = _downsample_sentinel_patch(sentinel_2020, row, col, patch_size)
            after = _downsample_sentinel_patch(sentinel_2021, row, col, patch_size)
            name = f"pair_r{row:04d}_c{col:04d}.npz"
            np.savez_compressed(
                out_dir / name,
                before=before,
                after=after,
                target=patch_target,
                valid=patch_valid,
            )
            summary["patches"][split] += 1
            summary["positive_patches"][split] += int(bool(patch_target.any()))
            summary["positive_pixels"][split] += int(patch_target.sum())
            summary["valid_pixels"][split] += int(patch_valid.sum())

    if not summary["patches"]["val"] or not summary["patches"]["train"]:
        raise ValueError("Temporal dataset preparation produced an empty split.")
    return summary


def main():
    for split in ("train", "val"):
        (DATASET / "images" / split).mkdir(parents=True, exist_ok=True)
        (DATASET / "labels" / split).mkdir(parents=True, exist_ok=True)

    sources = _read_sources()
    try:
        worldcover_2020, worldcover_2021, sentinel_2020, sentinel_2021, hansen = sources
        logger.info("Preparing 10 m forest segmentation samples from Sentinel-2 2021.")
        segmentation = prepare_segmentation(worldcover_2021, sentinel_2021)
        logger.info("Preparing 30 m temporal pairs and 2021 forest-loss masks.")
        temporal = prepare_temporal(worldcover_2020, sentinel_2020, sentinel_2021, hansen)
    finally:
        for source in sources:
            source.close()

    report = {
        "aoi_center": {"latitude": 11.4916, "longitude": 76.7337},
        "source_footprint": "Sentinel-2 tile N11E076 (76-77E, 11-12N), surrounding the project AOI",
        "segmentation": segmentation,
        "temporal_change": temporal,
        "limitations": [
            "The database currently contains one demo AOI point and no AOI polygon; the full one-degree raster tile is used.",
            "WorldCover is a reference land-cover product, not field-verified labels.",
            "Hansen loss-year is a 30 m Landsat-derived disturbance proxy; it is not definitive legal or area-estimation ground truth.",
            "Annual 2020/2021 composites and Hansen labels do not establish event dates within the year.",
            "Spatial holdout from this single tile does not establish performance in other forests or sensors.",
        ],
        "licenses": {
            "esa_worldcover": "CC BY 4.0; https://creativecommons.org/licenses/by/4.0/",
            "hansen_gfc": "CC BY 4.0; https://creativecommons.org/licenses/by/4.0/",
        },
        "sources": {
            "worldcover_2020": "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v100/2020/map/ESA_WorldCover_10m_2020_v100_N09E075_Map.tif",
            "worldcover_2021": "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N09E075_Map.tif",
            "sentinel2_2020": "https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2020/N11/ESA_WorldCover_10m_2020_v100_N11E076_S2RGBNIR.tif",
            "sentinel2_2021": "https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/N11/ESA_WorldCover_10m_2021_v200_N11E076_S2RGBNIR.tif",
            "hansen_loss_year": "https://storage.googleapis.com/earthenginepartners-hansen/GFC-2024-v1.12/Hansen_GFC-2024-v1.12_lossyear_20N_070E.tif",
        },
    }
    report_path = DATASET / "preparation_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    logger.info("Dataset preparation complete; report: %s", report_path)
    logger.info("Segmentation counts: %s", segmentation["images"])
    logger.info("Temporal counts: %s", temporal["patches"])


if __name__ == "__main__":
    main()
