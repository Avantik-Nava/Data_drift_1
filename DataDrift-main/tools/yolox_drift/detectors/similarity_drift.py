import os
import pickle
import shutil
import numpy as np

from embeddings_project.similarity import (
    compare_embeddings,
    normalize_embedding
)


class SimilarityDriftDetector:
    """
    Drift detection layer ONLY

    Responsibilities:
    - load reference embeddings
    - compute similarity using shared utility
    - apply threshold
    - dump drift images
    """

    def __init__(self,
                 reference_embedding_path: str,
                 threshold: float = 0.80,
                 drift_folder: str = "data_drift/drifted_images"):

        self.threshold = threshold
        self.drift_folder = drift_folder

        os.makedirs(self.drift_folder, exist_ok=True)

        with open(reference_embedding_path, "rb") as f:
            self.reference_embeddings = np.array(pickle.load(f))

        print(f"[INFO] Loaded {len(self.reference_embeddings)} reference embeddings")

    # -----------------------------
    # similarity computation
    # -----------------------------
    def compute_similarity(self, embedding):

        embedding = normalize_embedding(embedding)

        best_score = -1

        for ref in self.reference_embeddings:

            ref = normalize_embedding(ref)

            score = compare_embeddings(embedding, ref)

            if score > best_score:
                best_score = score

        return float(best_score)

    # -----------------------------
    # drift check
    # -----------------------------
    def check_drift(self, image_path, embedding):

        score = self.compute_similarity(embedding)

        drift = score < self.threshold

        result = {
            "image_path": image_path,
            "similarity": score,
            "drift": drift
        }

        if drift:
            self._dump(image_path)

        return result

    # -----------------------------
    # dump drifted images
    # -----------------------------
    def _dump(self, image_path):
        try:
            name = os.path.basename(image_path)
            dest = os.path.join(self.drift_folder, name)

            shutil.copy(image_path, dest)

            print(f"[DRIFT] Saved → {dest}")

        except Exception as e:
            print(f"[ERROR] {e}")