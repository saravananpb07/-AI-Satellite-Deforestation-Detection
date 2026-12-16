"""Versioned, workspace-confined checkpoint save and resume support."""

import hashlib
import json
import os
import random
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch

from .config import WORKSPACE
from .safe_paths_v2 import ensure_absent, require_within


CHECKPOINT_FORMAT_VERSION = 2
CHECKPOINT_FILENAMES = {"last.pt", "best.pt"}


def _config_fingerprint(config: dict) -> str:
    encoded = json.dumps(
        config,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def capture_rng_state() -> dict:
    numpy_state = np.random.get_state()
    return {
        "python": random.getstate(),
        "numpy": {
            "generator": numpy_state[0],
            "keys": torch.from_numpy(numpy_state[1].copy()),
            "position": int(numpy_state[2]),
            "has_gaussian": int(numpy_state[3]),
            "cached_gaussian": float(numpy_state[4]),
        },
        "torch_cpu": torch.get_rng_state(),
        "torch_cuda": (
            torch.cuda.get_rng_state_all()
            if torch.cuda.is_available() and torch.cuda.is_initialized()
            else []
        ),
    }


def restore_rng_state(state: dict) -> None:
    required = {"python", "numpy", "torch_cpu", "torch_cuda"}
    if not isinstance(state, dict) or set(state) != required:
        raise ValueError("Checkpoint RNG state is incomplete.")
    numpy_state = state["numpy"]
    numpy_required = {
        "generator",
        "keys",
        "position",
        "has_gaussian",
        "cached_gaussian",
    }
    if not isinstance(numpy_state, dict) or set(numpy_state) != numpy_required:
        raise ValueError("Checkpoint NumPy RNG state is incomplete.")

    random.setstate(state["python"])
    np.random.set_state(
        (
            numpy_state["generator"],
            numpy_state["keys"].cpu().numpy().astype(np.uint32, copy=False),
            numpy_state["position"],
            numpy_state["has_gaussian"],
            numpy_state["cached_gaussian"],
        )
    )
    torch.set_rng_state(state["torch_cpu"].cpu())
    cuda_states = state["torch_cuda"]
    if cuda_states:
        if not torch.cuda.is_available():
            raise RuntimeError("Checkpoint contains CUDA RNG state but CUDA is unavailable.")
        if len(cuda_states) != torch.cuda.device_count():
            raise RuntimeError("CUDA device count does not match checkpoint RNG state.")
        torch.cuda.set_rng_state_all([s.cpu().to(torch.uint8) for s in cuda_states])


def create_checkpoint_payload(
    model,
    optimizer,
    epoch_completed: int,
    config: dict,
    scheduler=None,
    scaler=None,
    training_state: dict | None = None,
    metadata: dict | None = None,
    rng_state: dict | None = None,
) -> dict:
    if (
        isinstance(epoch_completed, bool)
        or not isinstance(epoch_completed, int)
        or epoch_completed < 0
    ):
        raise ValueError("epoch_completed must be a non-negative integer.")
    if not isinstance(config, dict):
        raise TypeError("config must be a dictionary.")
    training_state = training_state or {}
    metadata = metadata or {}
    json.dumps(training_state, allow_nan=False)
    json.dumps(metadata, allow_nan=False)
    reserved_metadata = {"created_utc", "model_class", "config_sha256"}
    if reserved_metadata.intersection(metadata):
        raise ValueError("metadata cannot override checkpoint identity fields.")

    payload = {
        "format_version": CHECKPOINT_FORMAT_VERSION,
        "epoch_completed": int(epoch_completed),
        "model_state": model.state_dict(),
        "optimizer_state": optimizer.state_dict(),
        "scheduler_state": scheduler.state_dict() if scheduler is not None else None,
        "scaler_state": scaler.state_dict() if scaler is not None else None,
        "rng_state": rng_state if rng_state is not None else capture_rng_state(),
        "config": config,
        "training_state": training_state,
        "metadata": {
            "created_utc": datetime.now(timezone.utc).isoformat(),
            "model_class": model.__class__.__name__,
            "config_sha256": _config_fingerprint(config),
            **metadata,
        },
    }
    validate_checkpoint_payload(payload)
    return payload


def validate_checkpoint_payload(payload: dict) -> None:
    required = {
        "format_version",
        "epoch_completed",
        "model_state",
        "optimizer_state",
        "scheduler_state",
        "scaler_state",
        "rng_state",
        "config",
        "training_state",
        "metadata",
    }
    if not isinstance(payload, dict) or set(payload) != required:
        raise ValueError("Checkpoint payload has missing or unexpected fields.")
    if payload["format_version"] != CHECKPOINT_FORMAT_VERSION:
        raise ValueError("Unsupported checkpoint format version.")
    if not isinstance(payload["epoch_completed"], int) or payload["epoch_completed"] < 0:
        raise ValueError("Invalid completed epoch in checkpoint.")
    if not isinstance(payload["model_state"], dict):
        raise ValueError("Invalid model state in checkpoint.")
    if not isinstance(payload["optimizer_state"], dict):
        raise ValueError("Invalid optimizer state in checkpoint.")
    if not isinstance(payload["config"], dict):
        raise ValueError("Invalid config in checkpoint.")
    if not isinstance(payload["training_state"], dict):
        raise ValueError("Invalid training state in checkpoint.")
    if not isinstance(payload["metadata"], dict):
        raise ValueError("Invalid metadata in checkpoint.")
    if payload["metadata"].get("config_sha256") != _config_fingerprint(payload["config"]):
        raise ValueError("Checkpoint configuration fingerprint is invalid.")
    restore_shape = {"python", "numpy", "torch_cpu", "torch_cuda"}
    if not isinstance(payload["rng_state"], dict) or set(payload["rng_state"]) != restore_shape:
        raise ValueError("Checkpoint RNG state is incomplete.")


class CheckpointManagerV2:
    def __init__(self, run_dir: Path):
        candidate = Path(run_dir)
        if not candidate.is_absolute():
            candidate = WORKSPACE / candidate
        self.run_dir = require_within(candidate, WORKSPACE)

    def create_new_run(self) -> None:
        ensure_absent(self.run_dir)
        self.run_dir.parent.mkdir(parents=True, exist_ok=True)
        self.run_dir.mkdir()

    def save(self, payload: dict, filename: str = "last.pt", replace: bool = False) -> Path:
        if filename not in CHECKPOINT_FILENAMES:
            raise ValueError("Only last.pt and best.pt are managed checkpoints.")
        validate_checkpoint_payload(payload)
        if not self.run_dir.is_dir():
            raise FileNotFoundError(f"Run directory does not exist: {self.run_dir}")
        if replace and filename not in {"last.pt", "best.pt"}:
            raise ValueError("Only managed checkpoint files may be replaced.")

        destination = self.run_dir / filename
        if destination.exists() and not replace:
            raise FileExistsError(f"Refusing to overwrite checkpoint: {destination}")
        temp_handle = tempfile.NamedTemporaryFile(
            prefix=f".{filename}.",
            suffix=".tmp",
            dir=self.run_dir,
            delete=False,
        )
        temp_path = Path(temp_handle.name)
        temp_handle.close()
        try:
            torch.save(payload, temp_path)
            with temp_path.open("rb+") as stream:
                stream.flush()
                os.fsync(stream.fileno())
            if destination.exists() and not replace:
                raise FileExistsError(f"Refusing to overwrite checkpoint: {destination}")
            os.replace(temp_path, destination)
        finally:
            if temp_path.exists():
                temp_path.unlink()
        return destination

    def restore(
        self,
        checkpoint_path: Path,
        model,
        optimizer,
        config: dict,
        scheduler=None,
        scaler=None,
        map_location="cpu",
    ) -> dict:
        path = Path(checkpoint_path)
        if not path.is_absolute():
            path = self.run_dir / path
        path = require_within(path, self.run_dir)
        if path.name not in CHECKPOINT_FILENAMES or not path.is_file():
            raise FileNotFoundError(f"Managed checkpoint not found: {path}")
        payload = torch.load(path, map_location=map_location, weights_only=True)
        validate_checkpoint_payload(payload)
        if payload["metadata"]["config_sha256"] != _config_fingerprint(config):
            raise ValueError("Current training config differs from the saved checkpoint.")

        model.load_state_dict(payload["model_state"], strict=True)
        optimizer.load_state_dict(payload["optimizer_state"])
        if payload["scheduler_state"] is not None:
            if scheduler is None:
                raise ValueError("Checkpoint has scheduler state but no scheduler was supplied.")
            scheduler.load_state_dict(payload["scheduler_state"])
        if payload["scaler_state"] is not None:
            if scaler is None:
                raise ValueError("Checkpoint has scaler state but no scaler was supplied.")
            scaler.load_state_dict(payload["scaler_state"])
        restore_rng_state(payload["rng_state"])
        return payload
