import numpy as np
from scipy.spatial.distance import cosine

# ----------------------------
# LOAD EMBEDDINGS
# ----------------------------

v1 = np.load("saved_embeddings/embeddings_v1.npy")
v2 = np.load("saved_embeddings/embeddings_512.npy")

print("V1 shape:", v1.shape)
print("V2 shape:", v2.shape)

# ----------------------------
# DRIFT (CENTROID SHIFT)
# ----------------------------

v1_mean = np.mean(v1, axis=0)
v2_mean = np.mean(v2, axis=0)

drift_score = cosine(v1_mean, v2_mean)

print("\n📊 Drift Score:", drift_score)

# ----------------------------
# VARIANCE CHECK
# ----------------------------

print("V1 STD:", np.std(v1))
print("V2 STD:", np.std(v2))

# ----------------------------
# OUTLIER DETECTION
# ----------------------------

dist = np.linalg.norm(v2 - v2_mean, axis=1)
threshold = np.mean(dist) + 2 * np.std(dist)

outliers = np.where(dist > threshold)[0]

print("🚨 Outliers:", len(outliers))
