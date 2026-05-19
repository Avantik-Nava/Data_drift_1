import os
import numpy as np
import matplotlib.pyplot as plt

from sklearn.decomposition import PCA
from sklearn.manifold import TSNE

# ----------------------------
# LOAD 512-D EMBEDDINGS
# ----------------------------

emb_dir = "saved_embeddings/npy"

embeddings = []
image_names = []

for file in sorted(os.listdir(emb_dir)):
    if file.endswith(".npy"):
        path = os.path.join(emb_dir, file)
        emb = np.load(path).squeeze()

        embeddings.append(emb)
        image_names.append(file)

embeddings = np.array(embeddings)

print("Original shape:", embeddings.shape)  # (N, 512)

# ----------------------------
# STEP 1: PCA (512 → 50)
# ----------------------------

print("Running PCA...")

pca = PCA(n_components=50)
emb_50 = pca.fit_transform(embeddings)

print("PCA shape:", emb_50.shape)

# ----------------------------
# STEP 2: t-SNE (50 → 2)
# ----------------------------

print("Running t-SNE... (this may take time)")

tsne = TSNE(
    n_components=2,
    perplexity=30,
    learning_rate="auto",
    init="pca",
    random_state=42
)

emb_2d = tsne.fit_transform(emb_50)

print("2D shape:", emb_2d.shape)

# ----------------------------
# SAVE 2D EMBEDDINGS
# ----------------------------

os.makedirs("saved_embeddings", exist_ok=True)

np.save("saved_embeddings/embeddings_2d.npy", emb_2d)

print("Saved 2D embeddings")

# ----------------------------
# PLOT
# ----------------------------

plt.figure(figsize=(10, 10))

plt.scatter(
    emb_2d[:, 0],
    emb_2d[:, 1],
    s=5
)

plt.title("YOLOX t-SNE 2D Embeddings")
plt.savefig("saved_embeddings/tsne_plot.png")

print("Saved plot → saved_embeddings/tsne_plot.png")