"""Train, evaluate, and export the YOLOv8 forest segmentation model."""

import argparse
import json
import logging
import shutil
from pathlib import Path

from ultralytics import YOLO


ROOT = Path(__file__).resolve().parent
DATASET_CONFIG = ROOT / "dataset.yaml"
RUNS = ROOT / "runs"
MODEL_OUTPUT = ROOT.parent / "models" / "trained_model.pt"
RUN_NAME = "forest_segmentation"

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def _metric_value(metrics, section: str, name: str):
    values = getattr(metrics, section, None)
    value = getattr(values, name, None) if values is not None else None
    return float(value) if value is not None else None


def main(args):
    if not DATASET_CONFIG.is_file():
        raise FileNotFoundError(f"Dataset configuration not found: {DATASET_CONFIG}")
    if not args.cpu:
        import torch

        if not torch.cuda.is_available():
            raise RuntimeError("CUDA is unavailable; pass --cpu only to explicitly train on CPU.")

    if args.resume:
        resume_path = RUNS / RUN_NAME / "weights" / "last.pt"
        if not resume_path.is_file():
            raise FileNotFoundError(f"YOLO resume checkpoint not found: {resume_path}")
        model = YOLO(str(resume_path))
        results = model.train(resume=True)
    else:
        model = YOLO(args.weights)
        results = model.train(
            task="segment",
            data=str(DATASET_CONFIG),
            epochs=args.epochs,
            imgsz=args.image_size,
            batch=args.batch_size,
            device="cpu" if args.cpu else 0,
            workers=0,
            amp=args.amp,
            patience=args.patience,
            project=str(RUNS),
            name=RUN_NAME,
            exist_ok=True,
            plots=False,
            save=True,
        )

    trainer = model.trainer
    best_path = Path(trainer.best)
    if not best_path.is_file():
        raise FileNotFoundError(f"Training finished but best checkpoint is missing: {best_path}")

    best_model = YOLO(str(best_path))
    evaluation = best_model.val(
        data=str(DATASET_CONFIG),
        task="segment",
        imgsz=args.image_size,
        batch=args.batch_size,
        device="cpu" if args.cpu else 0,
        workers=0,
        plots=False,
    )
    MODEL_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(best_path, MODEL_OUTPUT)

    report = {
        "architecture": "YOLOv8n-seg",
        "pretrained_initialization": args.weights,
        "dataset": str(DATASET_CONFIG),
        "device": "cpu" if args.cpu else "cuda:0",
        "mixed_precision": bool(args.amp and not args.cpu),
        "epochs_requested": args.epochs,
        "resumed": args.resume,
        "best_checkpoint": str(MODEL_OUTPUT),
        "validation_metrics": {
            "box_precision": _metric_value(evaluation, "box", "mp"),
            "box_recall": _metric_value(evaluation, "box", "mr"),
            "box_map50": _metric_value(evaluation, "box", "map50"),
            "box_map50_95": _metric_value(evaluation, "box", "map"),
            "mask_precision": _metric_value(evaluation, "seg", "mp"),
            "mask_recall": _metric_value(evaluation, "seg", "mr"),
            "mask_map50": _metric_value(evaluation, "seg", "map50"),
            "mask_map50_95": _metric_value(evaluation, "seg", "map"),
        },
        "training_results": str(getattr(results, "save_dir", trainer.save_dir)),
    }
    report_path = RUNS / RUN_NAME / "evaluation.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    logger.info("Best segmentation checkpoint: %s", MODEL_OUTPUT)
    logger.info("Validation report: %s", report_path)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weights", default="yolov8n-seg.pt")
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--image-size", type=int, default=256)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--patience", type=int, default=10)
    parser.add_argument("--amp", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--cpu", action="store_true")
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Continue the existing forest_segmentation run from its last.pt checkpoint.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    main(parse_args())
