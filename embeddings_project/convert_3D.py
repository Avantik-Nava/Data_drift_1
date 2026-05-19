import os
import numpy as np
from sklearn.decomposition import PCA
import plotly.express as px

# ----------------------------------------
# LOAD EMBEDDINGS
# ----------------------------------------

embeddings = []
image_names = []

emb_dir = "saved_embeddings/npy"

for file in os.listdir(emb_dir):
    if file.endswith(".npy"):
        path = os.path.join(emb_dir, file)

        emb = np.load(path).squeeze()
        embeddings.append(emb)
        image_names.append(file)

embeddings = np.array(embeddings)

print("Original Shape:", embeddings.shape)

# ----------------------------------------
# PCA -> 3D
# ----------------------------------------

pca = PCA(n_components=3)
embeddings_3d = pca.fit_transform(embeddings)

print("3D Shape:", embeddings_3d.shape)

# ----------------------------------------
# PLOTLY 3D VISUALIZATION
# ----------------------------------------

fig = px.scatter_3d(
    x=embeddings_3d[:, 0],
    y=embeddings_3d[:, 1],
    z=embeddings_3d[:, 2],
    hover_name=image_names,
    title="YOLOX Embeddings - Interactive 3D (PCA)"
)

fig.update_traces(marker=dict(size=3))

# ----------------------------------------
# SAVE HTML (NO AUTO OPEN)
# ----------------------------------------

output_file = "saved_embeddings/embeddings_3d_plot.html"

fig.write_html(output_file, include_plotlyjs="cdn")

print(f"✅ 3D Plot saved: {output_file}")