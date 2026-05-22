# Model Training

## Dataset

PitchVision uses a YOLOv8n model fine-tuned on cricket ball detection.

### Getting data from Roboflow Universe

1. Go to https://universe.roboflow.com
2. Search **"cricket ball"** — choose a dataset with 500+ images
3. Export as **YOLOv8 format**
4. Unzip into `models/training/data/`:

```
models/training/data/
├── images/
│   ├── train/
│   └── val/
└── labels/
    ├── train/
    └── val/
```

### Fine-tune

```bash
python models/training/train.py --epochs 100 --batch 16
```

Best weights are auto-saved to `models/weights/yolov8n_cricket_ball.pt`.

### Evaluate

```bash
yolo val model=models/weights/yolov8n_cricket_ball.pt \
          data=models/training/dataset.yaml
```

Target: **mAP@0.5 > 0.80**

## Using Base Weights (no fine-tuning)

If you don't have a dataset, the pipeline will fall back to base `yolov8n.pt`
(COCO-pretrained). Detection quality for cricket balls will be reduced but
the pipeline remains functional.

```bash
python models/download_weights.py
```

## Exporting to ONNX (for deployment)

```bash
yolo export model=models/weights/yolov8n_cricket_ball.pt format=onnx
```
