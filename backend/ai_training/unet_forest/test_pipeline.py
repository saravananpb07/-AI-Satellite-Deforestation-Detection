"""Safe unit tests for metadata, preprocessing, loss, and metric helpers."""

import unittest
from types import SimpleNamespace

import numpy as np
import torch

from .config import load_config, workspace_path
from .data import ForestPatchDataset, ShardBatchSampler
from .losses import masked_bce_dice_loss
from .metrics import confusion_counts, metrics_from_counts
from .normalization import load_normalization, normalize_image
from .prepare_dataset import EXPECTED_BANDS, _band_order


def metadata_dataset(bands: str | None):
    tags = {} if bands is None else {"bands": bands}
    return SimpleNamespace(
        tags=lambda: tags,
        name="metadata-example",
    )


VALID_BANDS = (
    "Band 1: B04 (Red), Band 2: B03 (Green), "
    "Band 3: B02 (Blue), Band 4: B08 (Infrared)"
)


class BandOrderTests(unittest.TestCase):
    def test_accepts_actual_expected_order(self):
        self.assertEqual(_band_order(metadata_dataset(VALID_BANDS)), EXPECTED_BANDS)

    def test_rejects_reordered_bands(self):
        wrong = (
            "Band 1: B03 (Green), Band 2: B04 (Red), "
            "Band 3: B02 (Blue), Band 4: B08 (Infrared)"
        )
        with self.assertRaises(ValueError):
            _band_order(metadata_dataset(wrong))

    def test_rejects_missing_band(self):
        missing = "Band 1: B04 (Red), Band 2: B03 (Green), Band 3: B02 (Blue)"
        with self.assertRaises(ValueError):
            _band_order(metadata_dataset(missing))

    def test_rejects_duplicate_band_number(self):
        duplicate = (
            "Band 1: B04 (Red), Band 2: B03 (Green), "
            "Band 3: B02 (Blue), Band 3: B08 (Infrared)"
        )
        with self.assertRaises(ValueError):
            _band_order(metadata_dataset(duplicate))

    def test_rejects_duplicate_spectral_band(self):
        duplicate = (
            "Band 1: B04 (Red), Band 2: B03 (Green), "
            "Band 3: B03 (Green), Band 4: B08 (Infrared)"
        )
        with self.assertRaises(ValueError):
            _band_order(metadata_dataset(duplicate))

    def test_rejects_missing_metadata(self):
        with self.assertRaises(ValueError):
            _band_order(metadata_dataset(None))


class NormalizationTests(unittest.TestCase):
    def test_invalid_pixels_are_zero_after_normalization(self):
        config = {
            "reflectance_scale": 0.0001,
            "rgb": {
                "mean": [0.485, 0.456, 0.406],
                "std": [0.229, 0.224, 0.225],
            },
            "nir": {"mean": 0.4, "std": 0.1},
        }
        image = np.full((4, 256, 256), 5000, dtype=np.uint16)
        valid = np.ones((256, 256), dtype=np.uint8)
        valid[0, 0] = 0
        image[:, 0, 0] = 0
        result = normalize_image(image, valid, config)
        self.assertEqual(result.shape, (4, 256, 256))
        self.assertEqual(result.dtype, np.float32)
        np.testing.assert_array_equal(result[:, 0, 0], np.zeros(4, dtype=np.float32))
        self.assertTrue(np.isfinite(result).all())

    def test_rejects_zero_dn_marked_valid(self):
        config = {
            "reflectance_scale": 0.0001,
            "rgb": {
                "mean": [0.485, 0.456, 0.406],
                "std": [0.229, 0.224, 0.225],
            },
            "nir": {"mean": 0.4, "std": 0.1},
        }
        image = np.full((4, 256, 256), 5000, dtype=np.uint16)
        image[2, 0, 0] = 0
        valid = np.ones((256, 256), dtype=np.uint8)
        with self.assertRaises(ValueError):
            normalize_image(image, valid, config)


class MaskedLossTests(unittest.TestCase):
    def test_invalid_pixels_do_not_affect_loss(self):
        target = torch.tensor([[[[1.0, 0.0], [1.0, 0.0]]]])
        valid = torch.tensor([[[[1.0, 1.0], [0.0, 0.0]]]])
        logits_a = torch.tensor([[[[2.0, -2.0], [float("nan"), -50.0]]]])
        logits_b = torch.tensor([[[[2.0, -2.0], [-50.0, float("nan")]]]])
        loss_a = masked_bce_dice_loss(logits_a, target, valid)
        loss_b = masked_bce_dice_loss(logits_b, target, valid)
        self.assertTrue(torch.allclose(loss_a, loss_b))

    def test_float16_batch_reductions_remain_finite(self):
        logits = torch.zeros((2, 1, 256, 256), dtype=torch.float16)
        target = torch.zeros_like(logits)
        valid = torch.ones_like(logits)
        loss = masked_bce_dice_loss(logits, target, valid)
        self.assertEqual(loss.dtype, torch.float32)
        self.assertTrue(torch.isfinite(loss))

    def test_rejects_empty_valid_mask(self):
        logits = torch.zeros((1, 1, 2, 2))
        target = torch.zeros_like(logits)
        valid = torch.zeros_like(logits)
        with self.assertRaises(ValueError):
            masked_bce_dice_loss(logits, target, valid)


class MetricTests(unittest.TestCase):
    def test_metrics_ignore_invalid_pixels(self):
        probabilities = torch.tensor([[[[0.9, 0.8], [0.9, 0.1]]]])
        targets = torch.tensor([[[[1.0, 0.0], [0.0, 1.0]]]])
        valid = torch.tensor([[[[1.0, 1.0], [0.0, 1.0]]]])
        counts = confusion_counts(probabilities, targets, valid, threshold=0.5)
        self.assertEqual(counts, {"tp": 1, "fp": 1, "fn": 1, "tn": 0})
        metrics = metrics_from_counts(counts)
        self.assertAlmostEqual(metrics["iou"], 1 / 3)
        self.assertAlmostEqual(metrics["dice"], 0.5)
        self.assertAlmostEqual(metrics["precision"], 0.5)
        self.assertAlmostEqual(metrics["recall"], 0.5)


class DatasetReadinessTests(unittest.TestCase):
    def test_config_and_saved_normalization(self):
        config = load_config()
        normalization = load_normalization(workspace_path(config["normalization_file"]))
        self.assertEqual(config["input_channels"], 4)
        self.assertEqual(normalization["nir"]["statistics_split"], "train")

    def test_loader_returns_normalized_four_band_tensors(self):
        config = load_config()
        dataset = ForestPatchDataset("val", config=config)
        image, mask, valid = dataset[0]
        self.assertEqual(tuple(image.shape), (4, 256, 256))
        self.assertEqual(tuple(mask.shape), (1, 256, 256))
        self.assertEqual(tuple(valid.shape), (1, 256, 256))
        self.assertTrue(torch.isfinite(image).all())
        self.assertTrue(torch.all(mask <= valid))

    def test_shard_sampler_visits_each_train_patch_once(self):
        config = load_config()
        dataset = ForestPatchDataset("train", config=config)
        sampler = ShardBatchSampler(
            dataset,
            batch_size=config["batch_size"],
            shuffle=True,
            seed=config["seed"],
        )
        indices = [index for batch in sampler for index in batch]
        self.assertEqual(len(indices), len(dataset))
        self.assertEqual(len(set(indices)), len(dataset))


if __name__ == "__main__":
    unittest.main()
