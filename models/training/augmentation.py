"""Albumentations augmentation pipeline for cricket ball training data."""

try:
    import albumentations as A
    from albumentations.pytorch import ToTensorV2

    train_transform = A.Compose(
        [
            A.RandomBrightnessContrast(brightness_limit=0.3, contrast_limit=0.3, p=0.5),
            A.GaussNoise(var_limit=(10, 50), p=0.3),
            A.MotionBlur(blur_limit=(3, 9), p=0.4),  # simulates fast ball
            A.HueSaturationValue(hue_shift_limit=10, sat_shift_limit=20, p=0.3),
            A.RandomShadow(p=0.2),
        ],
        bbox_params=A.BboxParams(format="yolo", label_fields=["class_labels"]),
    )
except ImportError:
    print("[augmentation] albumentations not installed — using ultralytics built-in augmentations only")
    train_transform = None
