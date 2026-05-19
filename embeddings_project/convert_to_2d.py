import os
import numpy as np
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE

# -----------------------------
# LOAD 512-D EMBEDDINGS
# -----------------------------

emb_path = "saved_embeddings/embeddings_512.npy"
embeddings = np.load(emb_path)

print("Original Shape:", embeddings.shape)  # (N, 512)

# -----------------------------
# STEP 1: PCA (512 → 50)
# -----------------------------

print("Running PCA...")

pca = PCA(n_components=50)
embeddings_50d = pca.fit_transform(embeddings)

print("PCA Shape:", embeddings_50d.shape)

# -----------------------------
# STEP 2: t-SNE (50 → 2)
# -----------------------------

print("Running t-SNE... (this may take time)")

tsne = TSNE(
    n_components=2,
    perplexity=30,
    learning_rate="auto",
    init="pca",
    random_state=42
)

embeddings_2d = tsne.fit_transform(embeddings_50d)

print("2D Shape:", embeddings_2d.shape)

# -----------------------------
# SAVE 2D EMBEDDINGS
# -----------------------------

out_path = "saved_embeddings/embeddings_2d.npy"
np.save(out_path, embeddings_2d)

print("Saved:", out_path)

# -----------------------------
# PLOT
# -----------------------------

plt.figure(figsize=(10, 10))
plt.scatter(embeddings_2d[:, 0], embeddings_2d[:, 1], s=5)
plt.title("YOLOX t-SNE Embeddings (2D)")
plt.savefig("saved_embeddings/tsne_plot.png")

print("Plot saved")