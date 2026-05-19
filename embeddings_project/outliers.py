import os
import numpy as np
import shutil
from sklearn.neighbors import LocalOutlierFactor

# -----------------------------
# PATHS
# -----------------------------

EMB_DIR = "saved_embeddings/npy"
IMAGES_DIR = "datasets/VOCdevkit/VOC2012/JPEGImages"
OUTLIERS_DIR = "outliers_images"

os.makedirs(OUTLIERS_DIR, exist_ok=True)

# -----------------------------
# LOAD 512-D EMBEDDINGS
# -----------------------------

embeddings = []
image_names = []

files = sorted([f for f in os.listdir(EMB_DIR) if f.endswith(".npy")])

for file in files:
    path = os.path.join(EMB_DIR, file)
    #emb = np.load(path).squeeze()
    emb = np.load(path).reshape(-1)

    embeddings.append(emb)
    image_names.append(file)

embeddings = np.array(embeddings)

print("Embedding Shape:", embeddings.shape)

# -----------------------------
# LOF ON FULL DIMENSION (IMPORTANT FIX)
# -----------------------------

lof = LocalOutlierFactor(n_neighbors=20, contamination=0.01)
labels = lof.fit_predict(embeddings)

outlier_indices = np.where(labels == -1)[0]

print(f"Found {len(outlier_indices)} outliers")

# -----------------------------
# COPY OUTLIER IMAGES (SAFE MATCHING)
# -----------------------------

for idx in outlier_indices:

    image_file = image_names[idx].replace(".npy", ".jpg")
    img_path = os.path.join(IMAGES_DIR, image_file)

    if os.path.exists(img_path):
        shutil.copy(img_path, OUTLIERS_DIR)

# -----------------------------
# SUMMARY
# -----------------------------

print("✅ Outliers copied successfully")