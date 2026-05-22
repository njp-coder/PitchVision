# Models

## Quick start — use base YOLOv8n weights

```bash
python models/download_weights.py
```

This downloads `yolov8n.pt` (COCO-pretrained) into `models/weights/`.
The detection pipeline will use it immediately — it will detect round objects,
but accuracy on cricket balls is improved by fine-tuning (below).

## Fine-tuning on cricket ball data

### 1. Get the dataset

Go to [Roboflow Universe](https://universe.roboflow.com) → search **"cricket ball"**.
Export as **YOLOv8 format** and unzip into:

```
models/training/data/
  images/train/
  images/val/
  labels/train/
  labels/val/
```

### 2. Train

```bash
python models/training/train.py --epochs 100 --batch 16
# Best weights auto-saved to models/weights/yolov8n_cricket_ball.pt
```

### 3. Evaluate

```bash
yolo val model=models/weights/yolov8n_cricket_ball.pt data=models/training/dataset.yaml
```

Target: **mAP@0.5 > 0.80** before using in production.
