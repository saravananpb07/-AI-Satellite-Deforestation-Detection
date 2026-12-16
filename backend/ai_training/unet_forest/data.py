"""Shard-backed dataset and deterministic shard-aware batch sampling."""

import math
import random
from bisect import bisect_right
from pathlib import Path
from typing import Iterator

import numpy as np
import torch
from torch.utils.data import DataLoader, Dataset, Sampler

from .config import load_config, workspace_path
from .normalization import load_normalization, normalize_image


class ForestPatchDataset(Dataset):
    def __init__(
        self,
        split: str,
        config: dict | None = None,
        normalization: dict | None = None,
    ):
        if split not in {"train", "val"}:
            raise ValueError("split must be 'train' or 'val'.")
        self.config = config or load_config()
        self.split = split
        self.dataset_root = workspace_path(self.config["dataset_root"])
        self.normalization = normalization or load_normalization(
            workspace_path(self.config["normalization_file"])
        )
        self.shard_paths = sorted((self.dataset_root / split).glob(f"{split}_*.npz"))
        if not self.shard_paths:
            raise FileNotFoundError(f"No {split} shards found in {self.dataset_root}.")

        self.shard_sizes = []
        for path in self.shard_paths:
            with np.load(path, allow_pickle=False) as shard:
                patch_count = len(shard["patch_ids"])
                if patch_count == 0:
                    raise ValueError(f"Empty shard: {path}")
                self.shard_sizes.append(patch_count)

        self.shard_starts = []
        running_total = 0
        for size in self.shard_sizes:
            self.shard_starts.append(running_total)
            running_total += size
        self.total_patches = running_total
        self._cached_shard_index = None
        self._cached_arrays = None

    def __len__(self) -> int:
        return self.total_patches

    def _load_shard(self, shard_index: int) -> None:
        with np.load(self.shard_paths[shard_index], allow_pickle=False) as shard:
            self._cached_arrays = {
                key: shard[key]
                for key in ("images", "masks", "valid_masks", "patch_ids")
            }
        self._cached_shard_index = shard_index

    def __getitem__(self, index: int):
        if index < 0:
            index += self.total_patches
        if index < 0 or index >= self.total_patches:
            raise IndexError(index)

        shard_index = bisect_right(self.shard_starts, index) - 1
        local_index = index - self.shard_starts[shard_index]
        if shard_index != self._cached_shard_index:
            self._load_shard(shard_index)

        arrays = self._cached_arrays
        raw_image = arrays["images"][local_index]
        mask = arrays["masks"][local_index]
        valid = arrays["valid_masks"][local_index]
        normalized = normalize_image(raw_image, valid, self.normalization)
        return (
            torch.from_numpy(normalized),
            torch.from_numpy(mask.astype(np.float32, copy=False)[None, ...]),
            torch.from_numpy(valid.astype(np.float32, copy=False)[None, ...]),
        )


class ShardBatchSampler(Sampler[list[int]]):
    """Keep each batch inside one compressed shard to avoid repeated decoding."""

    def __init__(
        self,
        dataset: ForestPatchDataset,
        batch_size: int,
        shuffle: bool,
        seed: int,
        drop_last: bool = False,
    ):
        if batch_size < 1:
            raise ValueError("batch_size must be positive.")
        self.dataset = dataset
        self.batch_size = batch_size
        self.shuffle = shuffle
        self.seed = seed
        self.drop_last = drop_last
        self.epoch = 0

    def set_epoch(self, epoch: int) -> None:
        self.epoch = epoch

    def __iter__(self) -> Iterator[list[int]]:
        rng = random.Random(self.seed + self.epoch)
        shard_indices = list(range(len(self.dataset.shard_paths)))
        if self.shuffle:
            rng.shuffle(shard_indices)

        for shard_index in shard_indices:
            start = self.dataset.shard_starts[shard_index]
            indices = list(
                range(start, start + self.dataset.shard_sizes[shard_index])
            )
            if self.shuffle:
                rng.shuffle(indices)
            for offset in range(0, len(indices), self.batch_size):
                batch = indices[offset : offset + self.batch_size]
                if len(batch) < self.batch_size and self.drop_last:
                    continue
                yield batch

    def __len__(self) -> int:
        if self.drop_last:
            return sum(size // self.batch_size for size in self.dataset.shard_sizes)
        return sum(
            math.ceil(size / self.batch_size) for size in self.dataset.shard_sizes
        )


def make_loader(
    dataset: ForestPatchDataset,
    batch_size: int,
    shuffle: bool,
    seed: int,
    pin_memory: bool,
) -> DataLoader:
    sampler = ShardBatchSampler(
        dataset,
        batch_size=batch_size,
        shuffle=shuffle,
        seed=seed,
    )
    return DataLoader(
        dataset,
        batch_sampler=sampler,
        num_workers=0,
        pin_memory=pin_memory,
    )
