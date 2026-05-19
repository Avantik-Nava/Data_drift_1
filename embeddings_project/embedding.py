import cv2
import torch
import torch.nn.functional as F
import numpy as np
from yolox.data.data_augment import preproc


class EmbeddingExtractor:

    def __init__(self, model, input_size=(640, 640), device="cuda"):

        self.model = model
        self.device = device

        # ✅ force correct type
        if isinstance(input_size, str):
            raise ValueError("input_size should be tuple (640, 640), not string")

        self.input_size = (
            int(input_size[0]),
            int(input_size[1])
        )

        self.model.to(self.device)
        self.model.eval()

    def preprocess_image(self, image_path):

        img = cv2.imread(image_path)

        if img is None:
            raise ValueError(f"Cannot read image: {image_path}")

        # YOLOX preprocessing (BGR → resized → normalized)
        img, _ = preproc(img, self.input_size)

        img = torch.from_numpy(img).float()

        # (H, W, C) → (1, C, H, W) if needed
        if img.ndim == 3:
            img = img.permute(2, 0, 1)

        img = img.unsqueeze(0).to(self.device)

        return img

    def get_embedding(self, feature_map):

        # Global Average Pooling → (B, C, 1, 1)
        emb = F.adaptive_avg_pool2d(feature_map, (1, 1))

        # Flatten → (B, C)
        emb = emb.view(emb.size(0), -1)

        return emb

    def extract_embedding(self, image_path):

        img = self.preprocess_image(image_path)

        with torch.no_grad():

            backbone_features = self.model.backbone(img)

            # safety handling
            if isinstance(backbone_features, (list, tuple)):
                final_feat = backbone_features[-1]
            else:
                final_feat = backbone_features

            embedding = self.get_embedding(final_feat)

        return embedding.squeeze(0).detach().cpu().numpy()