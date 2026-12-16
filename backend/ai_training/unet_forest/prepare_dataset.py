"""Prepare isolated four-band Sentinel-2 / WorldCover forest-cover shards."""

import json
import re
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import Window


WORKSPACE = Path(__file__).resolve().parent
TRAINING_ROOT = WORKSPACE.parent
SOURCE_ROOT = TRAINING_ROOT / "source_data"
DATASET_ROOT = WORKSPACE / "dataset"
REPORT_PATH = WORKSPACE / "preparation_report.json"
SAMPLE_CHECKS_PATH = WORKSPACE / "sample_checks.json"

PATCH_SIZE = 256
SHARD_SIZE = 32
MIN_VALID_FRACTION = 0.90
EXPECTED_BANDS = ("B04 (Red)", "B03 (Green)", "B02 (Blue)", "B08 (Infrared)")
BAND_TAG_PATTERN = re.compile(
    r"Band\s+(\d+)\s*:\s*(B\d{2})\s*\(([^)]+)\)",
    flags=re.IGNORECASE,
)


def _source_path(name: str) -> Path:
    return SOURCE_ROOT / name


def _band_order(dataset: rasterio.DatasetReader) -> tuple[str, ...]:
    bands_tag = dataset.tags().get("bands", "")
    if not bands_tag:
        raise ValueError(f"Missing Sentinel-2 band-order metadata: {dataset.name}")
    matches = list(BAND_TAG_PATTERN.finditer(bands_tag))
    if len(matches) != len(EXPECTED_BANDS):
        raise ValueError(
            f"Expected exactly four Sentinel-2 band entries in "
            f"{dataset.name}: {bands_tag}"
        )
    band_numbers = tuple(int(match.group(1)) for match in matches)
    if band_numbers != (1, 2, 3, 4):
        raise ValueError(
            f"Sentinel-2 band numbers must be unique and ordered 1-4 in "
            f"{dataset.name}: {bands_tag}"
        )
    actual_order = tuple(
        f"{match.group(2).upper()} ({match.group(3).strip()})"
        for match in matches
    )
    if actual_order != EXPECTED_BANDS:
        raise ValueError(
            f"Unexpected Sentinel-2 band order in {dataset.name}: {bands_tag}"
        )
    return actual_order


def _grid_offset(reference, candidate) -> tuple[int, int]:
    if reference.crs != candidate.crs or reference.res != candidate.res:
        raise ValueError(
            f"CRS/resolution mismatch: {reference.name} vs {candidate.name}"
        )
    col_offset = (candidate.transform.c - reference.transform.c) / reference.transform.a
    row_offset = (candidate.transform.f - reference.transform.f) / reference.transform.e
    rounded_col = round(col_offset)
    rounded_row = round(row_offset)
    if (
        abs(col_offset - rounded_col) > 1e-7
        or abs(row_offset - rounded_row) > 1e-7
    ):
        raise ValueError(
            f"Rasters are not aligned to integer pixels: "
            f"{reference.name} vs {candidate.name}"
        )
    if (
        rounded_col < 0
        or rounded_row < 0
        or rounded_col + candidate.width > reference.width
        or rounded_row + candidate.height > reference.height
    ):
        raise ValueError(
            f"Candidate raster is outside reference coverage: "
            f"{reference.name} vs {candidate.name}"
        )
    return int(rounded_col), int(rounded_row)


def _validate_sources() -> dict:
    source_files = {
        "sentinel_2020": _source_path("sentinel2_rgbnir_2020_N11E076.tif"),
        "sentinel_2021": _source_path("sentinel2_rgbnir_2021_N11E076.tif"),
        "worldcover_2020": _source_path("worldcover_2020_N09E075.tif"),
        "worldcover_2021": _source_path("worldcover_2021_N09E075.tif"),
    }
    missing = [str(path) for path in source_files.values() if not path.is_file()]
    if missing:
        raise FileNotFoundError("Required source rasters are missing: " + ", ".join(missing))

    metadata = {}
    with (
        rasterio.open(source_files["sentinel_2020"], "r") as sentinel_2020,
        rasterio.open(source_files["sentinel_2021"], "r") as sentinel_2021,
        rasterio.open(source_files["worldcover_2020"], "r") as worldcover_2020,
        rasterio.open(source_files["worldcover_2021"], "r") as worldcover_2021,
    ):
        sentinels = {
            "2020": sentinel_2020,
            "2021": sentinel_2021,
        }
        worldcovers = {
            "2020": worldcover_2020,
            "2021": worldcover_2021,
        }

        sentinel_grid_2020 = (
            sentinel_2020.crs,
            sentinel_2020.transform,
            sentinel_2020.width,
            sentinel_2020.height,
            sentinel_2020.dtypes,
            sentinel_2020.nodatavals,
        )
        sentinel_grid_2021 = (
            sentinel_2021.crs,
            sentinel_2021.transform,
            sentinel_2021.width,
            sentinel_2021.height,
            sentinel_2021.dtypes,
            sentinel_2021.nodatavals,
        )
        if sentinel_grid_2020 != sentinel_grid_2021:
            raise ValueError("2020 and 2021 Sentinel-2 raster grids differ.")

        for year in ("2020", "2021"):
            sentinel = sentinels[year]
            worldcover = worldcovers[year]
            band_order = _band_order(sentinel)
            if sentinel.count != 4 or any(dtype != "uint16" for dtype in sentinel.dtypes):
                raise ValueError(f"{year} Sentinel-2 must contain four uint16 bands.")
            if worldcover.count != 1 or worldcover.dtypes != ("uint8",):
                raise ValueError(f"{year} WorldCover must be a single uint8 band.")
            if any(value != 0 for value in sentinel.nodatavals):
                raise ValueError(f"{year} Sentinel-2 nodata is not zero as expected.")
            if worldcover.nodatavals != (0.0,):
                raise ValueError(f"{year} WorldCover nodata is not zero as expected.")

            col_offset, row_offset = _grid_offset(worldcover, sentinel)
            metadata[year] = {
                "sentinel": {
                    "path": str(source_files[f"sentinel_{year}"]),
                    "width": sentinel.width,
                    "height": sentinel.height,
                    "count": sentinel.count,
                    "dtypes": list(sentinel.dtypes),
                    "crs": str(sentinel.crs),
                    "resolution_degrees": list(sentinel.res),
                    "transform": list(sentinel.transform),
                    "nodata": list(sentinel.nodatavals),
                    "scales": list(sentinel.scales),
                    "band_order": list(band_order),
                },
                "worldcover": {
                    "path": str(source_files[f"worldcover_{year}"]),
                    "width": worldcover.width,
                    "height": worldcover.height,
                    "count": worldcover.count,
                    "dtype": worldcover.dtypes[0],
                    "crs": str(worldcover.crs),
                    "resolution_degrees": list(worldcover.res),
                    "nodata": worldcover.nodatavals[0],
                    "offset_from_worldcover_pixels": {
                        "column": col_offset,
                        "row": row_offset,
                    },
                    "aligned_window_origin": list(
                        worldcover.transform * (col_offset, row_offset)
                    ),
                },
            }

    metadata["cross_year_grid_identical"] = True
    return metadata


def _is_validation_patch(row: int, col: int, height: int, width: int) -> bool:
    return row >= height // 2 and col >= width // 2


class _ShardWriter:
    def __init__(self, output_dir: Path, split: str):
        self.output_dir = output_dir
        self.split = split
        self.images = []
        self.masks = []
        self.valid_masks = []
        self.patch_ids = []
        self.shard_index = 0
        self.shards = []

    def add(self, patch_id: str, image: np.ndarray, mask: np.ndarray, valid: np.ndarray):
        self.images.append(image)
        self.masks.append(mask)
        self.valid_masks.append(valid)
        self.patch_ids.append(patch_id)
        if len(self.images) >= SHARD_SIZE:
            self.flush()

    def flush(self):
        if not self.images:
            return
        path = self.output_dir / f"{self.split}_{self.shard_index:04d}.npz"
        np.savez_compressed(
            path,
            images=np.stack(self.images),
            masks=np.stack(self.masks),
            valid_masks=np.stack(self.valid_masks),
            patch_ids=np.asarray(self.patch_ids, dtype="U"),
        )
        self.shards.append(
            {"file": str(path.relative_to(WORKSPACE)), "patches": len(self.images)}
        )
        self.images.clear()
        self.masks.clear()
        self.valid_masks.clear()
        self.patch_ids.clear()
        self.shard_index += 1


def _sample_checks(shards_by_split: dict) -> dict:
    checks = {
        "passed": True,
        "checks": [
            "shard image arrays are uint16 with shape (N, 4, 256, 256)",
            "forest and valid masks are uint8 with shape (N, 256, 256)",
            "mask values are binary and are zero wherever valid_mask is zero",
            "all four Sentinel-2 bands are retained in source order",
        ],
        "samples": {},
    }
    for split, shards in shards_by_split.items():
        if not shards:
            raise RuntimeError(f"No prepared patches were written for {split}.")
        selected = sorted({shards[0]["file"], shards[-1]["file"]})
        split_samples = []
        for relative_path in selected:
            path = WORKSPACE / relative_path
            with np.load(path, allow_pickle=False) as shard:
                images = shard["images"]
                masks = shard["masks"]
                valid_masks = shard["valid_masks"]
                patch_ids = shard["patch_ids"]
                if images.ndim != 4 or images.shape[1:] != (4, PATCH_SIZE, PATCH_SIZE):
                    raise ValueError(f"Invalid image array shape in {path}")
                if images.dtype != np.uint16:
                    raise ValueError(f"Invalid image dtype in {path}")
                expected_mask_shape = (images.shape[0], PATCH_SIZE, PATCH_SIZE)
                if masks.shape != expected_mask_shape or valid_masks.shape != expected_mask_shape:
                    raise ValueError(f"Invalid mask shape in {path}")
                if masks.dtype != np.uint8 or valid_masks.dtype != np.uint8:
                    raise ValueError(f"Invalid mask dtype in {path}")
                if not np.isin(masks, (0, 1)).all() or not np.isin(valid_masks, (0, 1)).all():
                    raise ValueError(f"Non-binary mask values in {path}")
                if np.any(masks > valid_masks):
                    raise ValueError(f"Forest mask includes invalid pixels in {path}")
                split_samples.append(
                    {
                        "file": relative_path,
                        "patch_count": int(images.shape[0]),
                        "first_patch_id": str(patch_ids[0]),
                        "last_patch_id": str(patch_ids[-1]),
                        "image_shape": list(images.shape),
                        "image_dtype": str(images.dtype),
                        "mask_dtype": str(masks.dtype),
                        "valid_mask_dtype": str(valid_masks.dtype),
                        "forest_pixels_in_sample_shard": int(masks.sum()),
                        "valid_pixels_in_sample_shard": int(valid_masks.sum()),
                    }
                )
        checks["samples"][split] = split_samples
    return checks


def prepare_dataset() -> tuple[dict, dict]:
    source_metadata = _validate_sources()
    if DATASET_ROOT.exists() or REPORT_PATH.exists() or SAMPLE_CHECKS_PATH.exists():
        raise FileExistsError(
            "U-Net preparation outputs already exist; refusing to overwrite them."
        )

    DATASET_ROOT.mkdir(parents=True, exist_ok=False)
    writers = {
        "train": _ShardWriter(DATASET_ROOT / "train", "train"),
        "val": _ShardWriter(DATASET_ROOT / "val", "val"),
    }
    for writer in writers.values():
        writer.output_dir.mkdir(parents=True, exist_ok=False)

    summary = {
        "patch_size": PATCH_SIZE,
        "minimum_valid_fraction": MIN_VALID_FRACTION,
        "patches": {"train": 0, "val": 0},
        "forest_pixels": {"train": 0, "val": 0},
        "valid_pixels": {"train": 0, "val": 0},
        "invalid_pixels": {"train": 0, "val": 0},
        "skipped_low_valid_patches": {"train": 0, "val": 0},
        "dropped_edge_pixels": {
            "rows": None,
            "columns": None,
        },
        "shards": {"train": [], "val": []},
    }

    image_path = _source_path("sentinel2_rgbnir_2021_N11E076.tif")
    worldcover_path = _source_path("worldcover_2021_N09E075.tif")
    offsets = source_metadata["2021"]["worldcover"]["offset_from_worldcover_pixels"]
    col_offset = offsets["column"]
    row_offset = offsets["row"]
    with rasterio.open(image_path, "r") as sentinel, rasterio.open(
        worldcover_path, "r"
    ) as worldcover:
        rows = range(0, sentinel.height - PATCH_SIZE + 1, PATCH_SIZE)
        cols = range(0, sentinel.width - PATCH_SIZE + 1, PATCH_SIZE)
        summary["dropped_edge_pixels"] = {
            "rows": sentinel.height - (len(rows) * PATCH_SIZE),
            "columns": sentinel.width - (len(cols) * PATCH_SIZE),
        }

        training_ids = set()
        validation_ids = set()
        for row in rows:
            for col in cols:
                split = (
                    "val"
                    if _is_validation_patch(row, col, sentinel.height, sentinel.width)
                    else "train"
                )
                patch_id = f"s2_2021_r{row:05d}_c{col:05d}"
                image = sentinel.read(
                    (1, 2, 3, 4),
                    window=Window(col, row, PATCH_SIZE, PATCH_SIZE),
                )
                landcover = worldcover.read(
                    1,
                    window=Window(
                        col_offset + col,
                        row_offset + row,
                        PATCH_SIZE,
                        PATCH_SIZE,
                    ),
                )
                image_valid = np.ones((PATCH_SIZE, PATCH_SIZE), dtype=bool)
                for band_index, nodata in enumerate(sentinel.nodatavals):
                    if nodata is not None:
                        image_valid &= image[band_index] != nodata
                label_valid = landcover != worldcover.nodatavals[0]
                valid = image_valid & label_valid
                if float(valid.mean()) < MIN_VALID_FRACTION:
                    summary["skipped_low_valid_patches"][split] += 1
                    continue

                mask = ((landcover == 10) & valid).astype(np.uint8)
                writers[split].add(patch_id, image, mask, valid.astype(np.uint8))
                summary["patches"][split] += 1
                summary["forest_pixels"][split] += int(mask.sum())
                summary["valid_pixels"][split] += int(valid.sum())
                summary["invalid_pixels"][split] += int(valid.size - valid.sum())
                (validation_ids if split == "val" else training_ids).add(patch_id)

        if training_ids.intersection(validation_ids):
            raise RuntimeError("Training/validation patch overlap detected.")

    for split, writer in writers.items():
        writer.flush()
        summary["shards"][split] = writer.shards

    sample_checks = _sample_checks(summary["shards"])
    report = {
        "task": "single-image binary forest-cover segmentation",
        "input_year": 2021,
        "target": "ESA WorldCover 2021 class 10 (tree cover)",
        "source_metadata": source_metadata,
        "preprocessing": {
            "band_order": list(EXPECTED_BANDS),
            "stored_image_dtype": "uint16",
            "stored_image_shape": "(4, 256, 256)",
            "reflectance_scale": 0.0001,
            "normalization_applied": False,
            "mask": "WorldCover == 10 and valid pixel",
            "valid_pixel_mask": (
                "All four Sentinel-2 bands differ from nodata and WorldCover "
                "differs from nodata."
            ),
            "cloud_mask": (
                "No cloud/QA mask source was available; cloud pixels are not "
                "independently excluded."
            ),
            "minimum_valid_fraction": MIN_VALID_FRACTION,
            "patch_size": PATCH_SIZE,
            "stride": PATCH_SIZE,
            "split": (
                "Southeast quadrant validation: row >= half-height AND "
                "column >= half-width; all other quadrants train."
            ),
            "input_year_pairing": (
                "Only 2021 Sentinel-2 is paired with 2021 WorldCover. "
                "2020 rasters are metadata/alignment validated, not mixed "
                "with 2021 labels."
            ),
        },
        "summary": summary,
        "sample_checks": sample_checks,
        "limitations": [
            "The valid mask excludes nodata but not clouds because no cloud/QA mask was supplied.",
            "The spatial validation split is from the same Sentinel-2 tile and is not an independent geographic test.",
            "WorldCover is reference land-cover data, not field-verified ground truth.",
        ],
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    SAMPLE_CHECKS_PATH.write_text(
        json.dumps(sample_checks, indent=2),
        encoding="utf-8",
    )
    return report, sample_checks


if __name__ == "__main__":
    report, checks = prepare_dataset()
    print(json.dumps({"summary": report["summary"], "sample_checks": checks}, indent=2))
