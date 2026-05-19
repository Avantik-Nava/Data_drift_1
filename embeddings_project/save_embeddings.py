import numpy as np
import pickle
import torch


def save_npy(
    embedding,
    path
):

    if torch.is_tensor(embedding):

        embedding = (
            embedding
            .detach()
            .cpu()
            .numpy()
        )

    np.save(path, embedding)


def save_pkl(
    embedding,
    path
):

    if torch.is_tensor(embedding):

        embedding = (
            embedding
            .detach()
            .cpu()
            .numpy()
        )

    with open(path, "wb") as f:

        pickle.dump(
            embedding,
            f
        )