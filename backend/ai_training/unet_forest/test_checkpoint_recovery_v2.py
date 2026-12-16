"""Safe structural and temporary-directory tests for checkpoint recovery v2."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import torch

from . import checkpoint_recovery_v2 as recovery
from .checkpoint_recovery_v2 import (
    CheckpointManagerV2,
    create_checkpoint_payload,
    validate_checkpoint_payload,
)


class StubState:
    def __init__(self, state=None):
        self.state = state or {"weight": torch.tensor([1.0, 2.0])}

    def state_dict(self):
        return self.state

    def load_state_dict(self, state, **kwargs):
        self.state = state


class CheckpointRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.config = {"seed": 2021, "input_channels": 4}
        self.model = StubState()
        self.optimizer = StubState({"step": 4})
        self.scheduler = StubState({"last_epoch": 2})
        self.scaler = StubState({"scale": 128.0})
        self.payload = create_checkpoint_payload(
            self.model,
            self.optimizer,
            epoch_completed=3,
            config=self.config,
            scheduler=self.scheduler,
            scaler=self.scaler,
            training_state={
                "best_iou": 0.6,
                "epochs_without_improvement": 0,
            },
            metadata={"dataset_version": "dataset_v2_spatial_buffer_256px"},
        )

    def test_checkpoint_metadata_is_structurally_complete(self):
        validate_checkpoint_payload(self.payload)
        self.assertEqual(self.payload["format_version"], 2)
        self.assertEqual(self.payload["epoch_completed"], 3)
        self.assertIsNotNone(self.payload["scheduler_state"])
        self.assertIsNotNone(self.payload["scaler_state"])
        self.assertEqual(
            set(self.payload["rng_state"]),
            {"python", "numpy", "torch_cpu", "torch_cuda"},
        )
        self.assertTrue(self.payload["metadata"]["config_sha256"])

    def test_save_and_resume_round_trip_in_temporary_workspace(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            workspace = Path(temp_dir)
            with patch.object(recovery, "WORKSPACE", workspace):
                manager = CheckpointManagerV2(workspace / "run_v2")
                manager.create_new_run()
                saved_path = manager.save(self.payload)
                restored_model = StubState({"weight": torch.tensor([0.0])})
                restored_optimizer = StubState({"step": 0})
                restored_scheduler = StubState({"last_epoch": 0})
                restored_scaler = StubState({"scale": 1.0})
                restored = manager.restore(
                    saved_path,
                    restored_model,
                    restored_optimizer,
                    self.config,
                    scheduler=restored_scheduler,
                    scaler=restored_scaler,
                )
                self.assertEqual(restored["epoch_completed"], 3)
                self.assertEqual(restored_model.state["weight"].tolist(), [1.0, 2.0])
                self.assertEqual(restored_optimizer.state["step"], 4)
                self.assertEqual(restored_scheduler.state["last_epoch"], 2)
                self.assertEqual(restored_scaler.state["scale"], 128.0)

    def test_existing_checkpoint_is_not_overwritten_by_default(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            workspace = Path(temp_dir)
            with patch.object(recovery, "WORKSPACE", workspace):
                run_dir = workspace / "run_v2"
                run_dir.mkdir()
                checkpoint = run_dir / "last.pt"
                checkpoint.write_bytes(b"existing-checkpoint")
                manager = CheckpointManagerV2(run_dir)
                with self.assertRaises(FileExistsError):
                    manager.save(self.payload)
                self.assertEqual(checkpoint.read_bytes(), b"existing-checkpoint")

    def test_existing_run_directory_is_not_reused_for_new_run(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            workspace = Path(temp_dir)
            with patch.object(recovery, "WORKSPACE", workspace):
                run_dir = workspace / "run_v2"
                run_dir.mkdir()
                marker = run_dir / "user-file.txt"
                marker.write_text("preserve", encoding="utf-8")
                manager = CheckpointManagerV2(run_dir)
                with self.assertRaises(FileExistsError):
                    manager.create_new_run()
                self.assertEqual(marker.read_text(encoding="utf-8"), "preserve")

    def test_resume_rejects_mismatched_configuration(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            workspace = Path(temp_dir)
            with patch.object(recovery, "WORKSPACE", workspace):
                manager = CheckpointManagerV2(workspace / "run_v2")
                manager.create_new_run()
                saved_path = manager.save(self.payload)
                with self.assertRaises(ValueError):
                    manager.restore(
                        saved_path,
                        StubState(),
                        StubState(),
                        {"seed": 7, "input_channels": 4},
                    )


if __name__ == "__main__":
    unittest.main()
