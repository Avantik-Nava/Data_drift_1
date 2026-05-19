import os
import numpy as np
import torch

from model_loader import load_model
from embedding import EmbeddingExtractor
from save_embeddings import save_npy

from sklearn.neighbors import LocalOutlierFactor
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE

import matplotlib.pyplot as plt

# -----------------------------
# CONFIG
# -----------------------------

images_dir = "datasets/VOCdevkit/VOC2012/JPEGImages"
save_dir = "saved_embeddings"

os.makedirs(save_dir, exist_ok=True)

device = "cuda" if torch.cuda.is_available() else "cpu"

# -----------------------------
# LOAD MODEL
# -----------------------------

model = load_model(
    "exps/example/yolox_voc/yolox_voc_s.py",
    "weights/best_ckpt.pth",
    device
)

extractor = EmbeddingExtractor(model, device)

# -----------------------------
# EXTRACT EMBEDDINGS
# -----------------------------

embeddings = []
image_names = []

for img in sorted(os.listdir(images_dir)):

    if not img.endswith((".jpg", ".png", ".jpeg")):
        continue

    path = os.path.join(images_dir, img)

    emb = extractor.extract_embedding(path)

    if torch.is_tensor(emb):
        emb = emb.cpu().numpy()

    embeddings.append(emb)
    image_names.append(img)

embeddings = np.array(embeddings)

# -----------------------------
# SAVE MASTER FILE
# -----------------------------

master_path = f"{save_dir}/embeddings_512.npy"
np.save(master_path, embeddings)

print("Saved master embeddings:", master_path)

# -----------------------------
# LOF (ANOMALY DETECTION)
# -----------------------------

lof = LocalOutlierFactor(n_neighbors=20, contamination=0.01)
labels = lof.fit_predict(embeddings)

print("Outliers:", np.sum(labels == -1))

# -----------------------------
# PCA (512 → 50)
# -----------------------------

pca = PCA(n_components=50)
emb_50 = pca.fit_transform(embeddings)

# -----------------------------
# t-SNE (50 → 2)
# -----------------------------

tsne = TSNE(
    n_components=2,
    perplexity=30,
    learning_rate="auto",
    init="pca",
    random_state=42
)

emb_2d = tsne.fit_transform(emb_50)

np.save(f"{save_dir}/embeddings_2d.npy", emb_2d)

# -----------------------------
# PLOT
# -----------------------------

plt.figure(figsize=(10, 10))
plt.scatter(emb_2d[:, 0], emb_2d[:, 1], s=5)
plt.title("YOLOX Embeddings t-SNE")
plt.savefig(f"{save_dir}/tsne_plot.png")

print("Pipeline complete")