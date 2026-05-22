"""Download YOLOv8 weights for cricket ball detection.

Usage:
    python models/download_weights.py                        # base YOLOv8n
    python models/download_weights.py --model yolov8n        # same
    python models/download_weights.py --model yolov8s        # larger model
"""

import argparse
from pathlib import Path


def download_base_weights(model: str = "yolov8n") -> Path:
    """Download base YOLOv8 weights via ultralytics (auto-cached to ~/.cache)."""
    from ultralytics import YOLO

    print(f"[download_weights] Downloading {model}.pt ...")
    m = YOLO(f"{model}.pt")  # downloads if not cached

    # Copy to models/weights/ for project-local access
    dest = Path("models/weights") / f"{model}.pt"
    dest.parent.mkdir(parents=True, exist_ok=True)

    import shutil
    src = Path(m.ckpt_path)
    if src.exists() and not dest.exists():
        shutil.copy(src, dest)
        print(f"[download_weights] Saved to {dest}")
    else:
        print(f"[download_weights] Already at {dest}")

    return dest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="yolov8n", choices=["yolov8n", "yolov8s", "yolov8m"])
    args = parser.parse_args()
    path = download_base_weights(args.model)
    print(f"\nWeights ready: {path}")
    print("Next step: fine-tune with  python models/training/train.py")


if __name__ == "__main__":
    main()
