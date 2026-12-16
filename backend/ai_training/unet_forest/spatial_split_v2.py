"""Create a buffered, leakage-checked split from the existing 2021 patches."""

import argparse
import json
import os
import re
import tempfile
from pathlib import Path

import numpy as np
from affine import Affine

from .config import WORKSPACE
from .prepare_dataset import DATASET_ROOT, PATCH_SIZE, _validate_sources
from .safe_paths_v2 import ensure_absent, require_within


DEFAULT_BUFFER_PIXELS = PATCH_SIZE
PATCH_ID_PATTERN = re.compile(r"^s2_(2021)_r(\d{5})_c(\d{5})$")
SHARD_SIZE = 32


def dataset_name(buffer_pixels: int) -> str:
    if isinstance(buffer_pixels, bool) or not isinstance(buffer_pixels, int):
        raise TypeError("buffer_pixels must be an integer.")
    if buffer_pixels < 0:
        raise ValueError("buffer_pixels cannot be negative.")
    return f"dataset_v2_spatial_buffer_{buffer_pixels}px"


def parse_patch_id(patch_id: str) -> tuple[int, int]:
    match = PATCH_ID_PATTERN.fullmatch(patch_id)
    if match is None:
        raise ValueError(f"Unexpected 2021 patch ID: {patch_id}")
    return int(match.group(2)), int(match.group(3))


def validation_bounds(height: int, width: int) -> tuple[int, int]:
    return height // 2, width // 2


def patch_inside_validation(
    row: int,
    col: int,
    patch_size: int,
    height: int,
    width: int,
) -> bool:
    row_boundary, col_boundary = validation_bounds(height, width)
    return (
        row >= row_boundary
        and col >= col_boundary
        and row + patch_size <= height
        and col + patch_size <= width
    )


def patch_intersects_expanded_validation(
    row: int,
    col: int,
    patch_size: int,
    height: int,
    width: int,
    buffer_pixels: int,
) -> bool:
    row_boundary, col_boundary = validation_bounds(height, width)
    expanded_row_start = max(0, row_boundary - buffer_pixels)
    expanded_col_start = max(0, col_boundary - buffer_pixels)
    return (
        row < height
        and row + patch_size > expanded_row_start
        and col < width
        and col + patch_size > expanded_col_start
    )


def classify_patch(
    row: int,
    col: int,
    patch_size: int,
    height: int,
    width: int,
    buffer_pixels: int,
) -> str:
    if patch_inside_validation(row, col, patch_size, height, width):
        return "val"
    if patch_intersects_expanded_validation(
        row,
        col,
        patch_size,
        height,
        width,
        buffer_pixels,
    ):
        return "buffer"
    return "train"


def _pixel_bounds(
    transform: Affine,
    row_start: int,
    col_start: int,
    row_end: int,
    col_end: int,
) -> dict[str, float]:
    upper_left = transform * (col_start, row_start)
    lower_right = transform * (col_end, row_end)
    return {
        "xmin": min(upper_left[0], lower_right[0]),
        "ymin": min(upper_left[1], lower_right[1]),
        "xmax": max(upper_left[0], lower_right[0]),
        "ymax": max(upper_left[1], lower_right[1]),
    }


def _empty_stats() -> dict[str, int]:
    return {
        "patches": 0,
        "total_pixels": 0,
        "valid_pixels": 0,
        "forest_pixels": 0,
    }


def _add_stats(stats: dict[str, int], mask: np.ndarray, valid: np.ndarray) -> None:
    stats["patches"] += 1
    stats["total_pixels"] += int(mask.size)
    stats["valid_pixels"] += int(valid.sum())
    stats["forest_pixels"] += int(mask.sum())


class _ShardWriter:
    def __init__(self, split_dir: Path, split: str):
        self.split_dir = split_dir
        self.split = split
        self.images = []
        self.masks = []
        self.valid_masks = []
        self.patch_ids = []
        self.shard_index = 0

    def add(
        self,
        patch_id: str,
        image: np.ndarray,
        mask: np.ndarray,
        valid: np.ndarray,
    ) -> None:
        self.patch_ids.append(patch_id)
        self.images.append(image.copy())
        self.masks.append(mask.copy())
        self.valid_masks.append(valid.copy())
        if len(self.patch_ids) >= SHARD_SIZE:
            self.flush()

    def flush(self) -> None:
        if not self.patch_ids:
            return
        path = self.split_dir / f"{self.split}_{self.shard_index:04d}.npz"
        ensure_absent(path)
        np.savez_compressed(
            path,
            images=np.stack(self.images).astype(np.uint16, copy=False),
            masks=np.stack(self.masks).astype(np.uint8, copy=False),
            valid_masks=np.stack(self.valid_masks).astype(np.uint8, copy=False),
            patch_ids=np.asarray(self.patch_ids, dtype="U"),
        )
        self.images.clear()
        self.masks.clear()
        self.valid_masks.clear()
        self.patch_ids.clear()
        self.shard_index += 1


def _validate_shard(images, masks, valid_masks, patch_ids, path: Path) -> None:
    count = len(patch_ids)
    if images.dtype != np.uint16 or images.shape != (count, 4, PATCH_SIZE, PATCH_SIZE):
        raise ValueError(f"Invalid image arrays in {path}")
    expected_shape = (count, PATCH_SIZE, PATCH_SIZE)
    if masks.dtype != np.uint8 or masks.shape != expected_shape:
        raise ValueError(f"Invalid forest masks in {path}")
    if valid_masks.dtype != np.uint8 or valid_masks.shape != expected_shape:
        raise ValueError(f"Invalid valid masks in {path}")
    if not np.isin(masks, (0, 1)).all() or not np.isin(valid_masks, (0, 1)).all():
        raise ValueError(f"Non-binary masks in {path}")
    if np.any(masks > valid_masks):
        raise ValueError(f"Forest labels include invalid pixels in {path}")
    if np.any((valid_masks == 1) & np.any(images == 0, axis=1)):
        raise ValueError(f"Zero-DN nodata is marked valid in {path}")


def build_dataset_v2(buffer_pixels: int = DEFAULT_BUFFER_PIXELS) -> dict:
    output_name = dataset_name(buffer_pixels)
    output_dir = require_within(WORKSPACE / output_name, WORKSPACE)
    ensure_absent(output_dir)
    if not DATASET_ROOT.is_dir():
        raise FileNotFoundError(f"Prepared source dataset not found: {DATASET_ROOT}")

    source_metadata = _validate_sources()
    image_meta = source_metadata["2021"]["sentinel"]
    height = int(image_meta["height"])
    width = int(image_meta["width"])
    if image_meta["band_order"] != [
        "B04 (Red)",
        "B03 (Green)",
        "B02 (Blue)",
        "B08 (Infrared)",
    ]:
        raise ValueError("2021 source does not have the expected RGBNIR band order.")
    if image_meta["scales"] != [0.0001] * 4:
        raise ValueError("2021 source reflectance scale differs from 0.0001.")
    row_boundary, col_boundary = validation_bounds(height, width)
    expanded_row_start = max(0, row_boundary - buffer_pixels)
    expanded_col_start = max(0, col_boundary - buffer_pixels)
    transform = Affine(*image_meta["transform"][:6])

    old_stats = {"train": _empty_stats(), "val": _empty_stats()}
    corrected_stats = {
        "train": _empty_stats(),
        "val": _empty_stats(),
        "buffer_excluded": _empty_stats(),
    }
    new_ids = {"train": [], "val": []}
    coords = {"train": [], "val": []}
    seen_ids = set()
    source_files = {
        split: sorted((DATASET_ROOT / split).glob(f"{split}_*.npz"))
        for split in ("train", "val")
    }
    if not all(source_files.values()):
        raise FileNotFoundError("Both existing train and validation shards are required.")

    staging_context = tempfile.TemporaryDirectory(
        prefix=f".{output_name}.staging-",
        dir=WORKSPACE,
    )
    try:
        staging_dir = Path(staging_context.name)
        train_dir = staging_dir / "train"
        val_dir = staging_dir / "val"
        train_dir.mkdir()
        val_dir.mkdir()
        writers = {
            "train": _ShardWriter(train_dir, "train"),
            "val": _ShardWriter(val_dir, "val"),
        }

        for old_split in ("train", "val"):
            for shard_path in source_files[old_split]:
                with np.load(shard_path, allow_pickle=False) as shard:
                    images = shard["images"]
                    masks = shard["masks"]
                    valid_masks = shard["valid_masks"]
                    patch_ids = shard["patch_ids"]
                    _validate_shard(images, masks, valid_masks, patch_ids, shard_path)
                    for index, raw_id in enumerate(patch_ids):
                        patch_id = str(raw_id)
                        if patch_id in seen_ids:
                            raise ValueError(f"Duplicate source patch ID: {patch_id}")
                        seen_ids.add(patch_id)
                        row, col = parse_patch_id(patch_id)
                        image = images[index]
                        mask = masks[index]
                        valid = valid_masks[index]
                        _add_stats(old_stats[old_split], mask, valid)

                        destination = classify_patch(
                            row,
                            col,
                            PATCH_SIZE,
                            height,
                            width,
                            buffer_pixels,
                        )
                        stats_destination = (
                            "buffer_excluded" if destination == "buffer" else destination
                        )
                        _add_stats(corrected_stats[stats_destination], mask, valid)
                        if destination == "buffer":
                            continue

                        writers[destination].add(patch_id, image, mask, valid)
                        new_ids[destination].append(patch_id)
                        coords[destination].append((row, col))

        expected_source_ids = {
            f"s2_2021_r{row:05d}_c{col:05d}"
            for row in range(0, height - PATCH_SIZE + 1, PATCH_SIZE)
            for col in range(0, width - PATCH_SIZE + 1, PATCH_SIZE)
        }
        if seen_ids != expected_source_ids:
            missing = len(expected_source_ids - seen_ids)
            unexpected = len(seen_ids - expected_source_ids)
            raise ValueError(
                f"Source patch coverage differs from raster grid "
                f"(missing={missing}, unexpected={unexpected})."
            )

        for writer in writers.values():
            writer.flush()

        if not corrected_stats["train"]["patches"] or not corrected_stats["val"]["patches"]:
            raise ValueError("Spatial split produced an empty train or validation set.")
        if set(new_ids["train"]).intersection(new_ids["val"]):
            raise ValueError("Train and validation patch IDs overlap.")
        if len(new_ids["train"]) != len(set(new_ids["train"])):
            raise ValueError("Training patch IDs are not unique.")
        if len(new_ids["val"]) != len(set(new_ids["val"])):
            raise ValueError("Validation patch IDs are not unique.")

        train_intersections = [
            (row, col)
            for row, col in coords["train"]
            if patch_intersects_expanded_validation(
                row, col, PATCH_SIZE, height, width, buffer_pixels
            )
        ]
        val_outside = [
            (row, col)
            for row, col in coords["val"]
            if not patch_inside_validation(row, col, PATCH_SIZE, height, width)
        ]
        if train_intersections or val_outside:
            raise ValueError("Spatial split boundary validation failed.")

        report = {
            "dataset_version": output_name,
            "source_dataset": "dataset",
            "source_year": 2021,
            "target": "ESA WorldCover 2021 class 10 (tree cover)",
            "band_order": image_meta["band_order"],
            "patch_size": PATCH_SIZE,
            "stride_pixels": PATCH_SIZE,
            "source_dimensions_pixels": {"height": height, "width": width},
            "buffer_pixels": buffer_pixels,
            "buffer_definition": (
                "Axis-aligned pixel dilation of the southeast validation region, "
                "clipped to the source raster. Training patches intersecting the "
                "dilated region are excluded."
            ),
            "spatial_bounds": {
                "crs": image_meta["crs"],
                "validation_region_pixel_bounds": {
                    "row_start_inclusive": row_boundary,
                    "row_end_exclusive": height,
                    "column_start_inclusive": col_boundary,
                    "column_end_exclusive": width,
                },
                "validation_region_geographic_bounds": _pixel_bounds(
                    transform, row_boundary, col_boundary, height, width
                ),
                "expanded_exclusion_pixel_bounds": {
                    "row_start_inclusive": expanded_row_start,
                    "row_end_exclusive": height,
                    "column_start_inclusive": expanded_col_start,
                    "column_end_exclusive": width,
                },
                "expanded_exclusion_geographic_bounds": _pixel_bounds(
                    transform, expanded_row_start, expanded_col_start, height, width
                ),
            },
            "old_dataset_statistics": old_stats,
            "corrected_dataset_statistics": corrected_stats,
            "overlap_checks": {
                "all_source_patch_ids_unique": len(seen_ids)
                == sum(item["patches"] for item in old_stats.values()),
                "train_val_patch_id_intersection": 0,
                "training_patches_intersect_validation_or_buffer": len(
                    train_intersections
                ),
                "validation_patches_outside_validation_region": len(val_outside),
                "buffer_patches_excluded": corrected_stats["buffer_excluded"][
                    "patches"
                ],
            },
            "preservation": {
                "source_dataset_modified": False,
                "source_year_2020_mixed_into_2021_labels": False,
                "existing_checkpoints_modified": False,
            },
        }
        report_path = staging_dir / "split_report.json"
        report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

        ensure_absent(output_dir)
        os.rename(staging_dir, output_dir)
        return report
    finally:
        staging_context.cleanup()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--buffer-pixels",
        type=int,
        default=DEFAULT_BUFFER_PIXELS,
        help="Width of the axis-aligned exclusion buffer in source pixels.",
    )
    args = parser.parse_args()
    print(json.dumps(build_dataset_v2(args.buffer_pixels), indent=2))


if __name__ == "__main__":
    main()
