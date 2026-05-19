import os
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.decomposition import PCA
from sklearn.neighbors import LocalOutlierFactor
import plotly.express as px

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="YOLOX Embeddings Dashboard", layout="wide")

st.title("🚀 YOLOX Embeddings Web Dashboard")

# -----------------------------
# LOAD EMBEDDINGS
# -----------------------------
embeddings = []
image_names = []

emb_dir = "saved_embeddings/npy"

for file in os.listdir(emb_dir):
    if file.endswith(".npy"):
        emb = np.load(os.path.join(emb_dir, file)).squeeze()
        embeddings.append(emb)
        image_names.append(file)

embeddings = np.array(embeddings)

st.write("Shape:", embeddings.shape)

# -----------------------------
# PCA -> 3D
# -----------------------------
pca = PCA(n_components=3)
embeddings_3d = pca.fit_transform(embeddings)

# -----------------------------
# OUTLIER DETECTION
# -----------------------------
lof = LocalOutlierFactor(n_neighbors=10, contamination=0.01)
labels = lof.fit_predict(embeddings)

types = ["Outlier 🔴" if l == -1 else "Normal 🔵" for l in labels]

st.write(f"Outliers found: {(labels == -1).sum()}")

# -----------------------------
# DATAFRAME
# -----------------------------
df = pd.DataFrame({
    "x": embeddings_3d[:, 0],
    "y": embeddings_3d[:, 1],
    "z": embeddings_3d[:, 2],
    "type": types,
    "name": image_names
})

# -----------------------------
# SPEED OPTIMIZATION (IMPORTANT)
# -----------------------------
df = df.sample(n=min(15000, len(df)), random_state=42)

# -----------------------------
# 3D PLOT (FIXED COLORS + SMOOTH ROTATION)
# -----------------------------
fig = px.scatter_3d(
    df,
    x="x",
    y="y",
    z="z",
    color="type",
    color_discrete_map={
        "Outlier 🔴": "red",
        "Normal 🔵": "blue"
    },
    hover_name="name",
    title="YOLOX Embeddings (3D + Outliers)"
)

fig.update_traces(marker=dict(size=3, opacity=0.8))

fig.update_layout(
    scene=dict(
        xaxis=dict(showbackground=False),
        yaxis=dict(showbackground=False),
        zaxis=dict(showbackground=False)
    ),
    margin=dict(l=0, r=0, t=40, b=0)
)

# -----------------------------
# SHOW IN STREAMLIT
# -----------------------------
st.plotly_chart(fig, use_container_width=True)