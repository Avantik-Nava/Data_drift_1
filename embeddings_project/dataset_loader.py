'''import os
from PIL import Image

import torch
from torch.utils.data import Dataset
from torchvision import transforms


class ImageDataset(Dataset):

    def __init__(self, images_dir):

        self.images_dir = images_dir

        self.image_files = [
            f for f in os.listdir(images_dir)
            if f.endswith((".jpg", ".jpeg", ".png"))
        ]

        self.transform = transforms.Compose([
            transforms.Resize((640, 640)),
            transforms.ToTensor(),
        ])

    def __len__(self):

        return len(self.image_files)

    def __getitem__(self, idx):

        image_name = self.image_files[idx]

        img_path = os.path.join(self.images_dir, image_name)

        image = Image.open(img_path).convert("RGB")

        image = self.transform(image)

        return image, image_name'''




import os
import cv2
import torch

from torch.utils.data import Dataset

from yolox.data.data_augment import ValTransform


class ImageDataset(Dataset):

    def __init__(
        self,
        images_dir,
        input_size=(640, 640)
    ):

        self.images_dir = images_dir

        self.input_size = input_size

        self.image_files = sorted([
            f for f in os.listdir(images_dir)
            if f.lower().endswith(
                (".jpg", ".jpeg", ".png")
            )
        ])

        # SAME preprocessing as YOLOX inference
        self.transform = ValTransform(
            legacy=False
        )

    def __len__(self):

        return len(self.image_files)

    def __getitem__(self, idx):

        image_name = self.image_files[idx]

        img_path = os.path.join(
            self.images_dir,
            image_name
        )

        # OpenCV image read
        img = cv2.imread(img_path)

        if img is None:
            raise ValueError(
                f"Cannot read image: {img_path}"
            )

        # -----------------------------
        # YOLOX PREPROCESSING
        # -----------------------------
        img, _ = self.transform(
            img,
            None,
            self.input_size
        )

        # numpy -> tensor
        img = torch.from_numpy(img).float()

        return img, image_name