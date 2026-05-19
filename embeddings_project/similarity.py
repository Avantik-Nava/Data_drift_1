import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


def normalize_embedding(embedding):
    """
    L2 normalize embedding vector
    """
    embedding = np.array(embedding, dtype=np.float32)

    norm = np.linalg.norm(embedding)

    if norm == 0:
        return embedding

    return embedding / norm


def compare_embeddings(e1, e2):
    """
    Compute cosine similarity between two embeddings
    """
    e1 = normalize_embedding(e1)
    e2 = normalize_embedding(e2)

    score = cosine_similarity(
        e1.reshape(1, -1),
        e2.reshape(1, -1)
    )[0][0]

    return float(score)


def find_most_similar(query_embedding, dataset_embeddings, image_paths):
    """
    Find most similar image from dataset
    """
    best_score = -1
    best_image = None

    for emb, path in zip(dataset_embeddings, image_paths):

        score = compare_embeddings(query_embedding, emb)

        if score > best_score:
            best_score = score
            best_image = path

    return best_score, best_image