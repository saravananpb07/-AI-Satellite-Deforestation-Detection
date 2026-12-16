"""Pure geometry and no-overwrite tests for the versioned spatial split."""

import tempfile
import unittest
from pathlib import Path

from .safe_paths_v2 import ensure_absent
from .spatial_split_v2 import (
    DEFAULT_BUFFER_PIXELS,
    classify_patch,
    dataset_name,
    parse_patch_id,
    patch_inside_validation,
    patch_intersects_expanded_validation,
)


HEIGHT = 12_000
WIDTH = 12_000
PATCH_SIZE = 256
PATCH_ROWS = range(0, HEIGHT - PATCH_SIZE + 1, PATCH_SIZE)
PATCH_COLS = range(0, WIDTH - PATCH_SIZE + 1, PATCH_SIZE)


class SpatialSplitTests(unittest.TestCase):
    def test_default_split_has_expected_buffer_and_counts(self):
        counts = {"train": 0, "val": 0, "buffer": 0}
        for row in PATCH_ROWS:
            for col in PATCH_COLS:
                counts[
                    classify_patch(
                        row,
                        col,
                        PATCH_SIZE,
                        HEIGHT,
                        WIDTH,
                        DEFAULT_BUFFER_PIXELS,
                    )
                ] += 1
        self.assertEqual(counts, {"train": 1540, "val": 484, "buffer": 92})

    def test_training_patches_intersect_neither_validation_nor_buffer(self):
        for row in PATCH_ROWS:
            for col in PATCH_COLS:
                split = classify_patch(
                    row,
                    col,
                    PATCH_SIZE,
                    HEIGHT,
                    WIDTH,
                    DEFAULT_BUFFER_PIXELS,
                )
                if split == "train":
                    self.assertFalse(
                        patch_intersects_expanded_validation(
                            row,
                            col,
                            PATCH_SIZE,
                            HEIGHT,
                            WIDTH,
                            DEFAULT_BUFFER_PIXELS,
                        )
                    )
                    self.assertFalse(
                        patch_intersects_expanded_validation(
                            row,
                            col,
                            PATCH_SIZE,
                            HEIGHT,
                            WIDTH,
                            0,
                        )
                    )

    def test_validation_patches_are_entirely_inside_region(self):
        validation_count = 0
        for row in PATCH_ROWS:
            for col in PATCH_COLS:
                split = classify_patch(
                    row,
                    col,
                    PATCH_SIZE,
                    HEIGHT,
                    WIDTH,
                    DEFAULT_BUFFER_PIXELS,
                )
                if split == "val":
                    validation_count += 1
                    self.assertTrue(
                        patch_inside_validation(
                            row,
                            col,
                            PATCH_SIZE,
                            HEIGHT,
                            WIDTH,
                        )
                    )
        self.assertEqual(validation_count, 484)

    def test_patch_ids_are_unique_and_splits_are_disjoint(self):
        train_ids = set()
        val_ids = set()
        for row in PATCH_ROWS:
            for col in PATCH_COLS:
                patch_id = f"s2_2021_r{row:05d}_c{col:05d}"
                self.assertEqual(parse_patch_id(patch_id), (row, col))
                split = classify_patch(
                    row,
                    col,
                    PATCH_SIZE,
                    HEIGHT,
                    WIDTH,
                    DEFAULT_BUFFER_PIXELS,
                )
                if split == "train":
                    train_ids.add(patch_id)
                elif split == "val":
                    val_ids.add(patch_id)
        self.assertEqual(len(train_ids), 1540)
        self.assertEqual(len(val_ids), 484)
        self.assertFalse(train_ids.intersection(val_ids))
        self.assertEqual(len(train_ids | val_ids), 2024)

    def test_destination_guard_preserves_existing_user_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            destination = Path(temp_dir) / dataset_name(DEFAULT_BUFFER_PIXELS)
            destination.mkdir()
            sentinel = destination / "keep.txt"
            sentinel.write_text("unchanged", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                ensure_absent(destination)
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "unchanged")

    def test_invalid_buffer_is_rejected(self):
        with self.assertRaises(ValueError):
            dataset_name(-1)
        with self.assertRaises(TypeError):
            dataset_name(True)


if __name__ == "__main__":
    unittest.main()
