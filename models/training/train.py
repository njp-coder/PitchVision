"""Fine-tune YOLOv8n on the cricket ball dataset.

Usage:
    python models/training/train.py
    python models/training/train.py --model yolov8s --epochs 150 --batch 32
"""

import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="yolov8n.pt")
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()

    from ultralytics import YOLO

    dataset_yaml = Path("models/training/cricket_dataset/dataset.yaml")
    if not dataset_yaml.exists():
        # Fall back to legacy path
        dataset_yaml = Path("models/training/dataset.yaml")
    if not dataset_yaml.exists():
        raise FileNotFoundError("dataset.yaml not found. Run the dataset conversion script first.")

    model = YOLO(args.model)
    results = model.train(
        data=str(dataset_yaml),
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        project="models/runs",
        name="cricket_ball",
        exist_ok=True,
        # Augmentations suited for fast-moving cricket balls
        degrees=0.0,
        translate=0.1,
        scale=0.3,
        fliplr=0.5,
        mosaic=1.0,
    )

    # Copy best weights to project weights dir
    best = Path(results.save_dir) / "weights" / "best.pt"
    if best.exists():
        dest = Path("models/weights/yolov8n_cricket_ball.pt")
        import shutil
        shutil.copy(best, dest)
        print(f"\nBest weights saved to {dest}")


if __name__ == "__main__":
    main()
