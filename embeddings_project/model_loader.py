'''import torch
from yolox.exp import get_exp

def load_model(exp_file, ckpt_path, device="cpu"):
    exp = get_exp(exp_file, None)
    model = exp.get_model()

    ckpt = torch.load(ckpt_path, map_location="cpu")
    model.load_state_dict(ckpt["model"])

    model.eval()
    model.to(device)

    return model'''


import torch

from yolox.exp import get_exp


def load_model(
    exp_file,
    ckpt_path,
    device="cpu"
):

    exp = get_exp(
        exp_file,
        None
    )

    model = exp.get_model()

    ckpt = torch.load(
        ckpt_path,
        map_location="cpu",
        weights_only=False
    )

    model.load_state_dict(
        ckpt["model"]
    )

    model.eval()

    model.to(device)

    return model