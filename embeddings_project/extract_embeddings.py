import os
import time
import torch
import numpy as np

from model_loader import load_model
from embedding import EmbeddingExtractor
from save_embeddings import save_npy, save_pkl

print("🚀 Starting YOLOX Embedding Pipeline")

# ---------------------------------------
# CONFIG
# ---------------------------------------

exp_file = "exps/example/yolox_voc/yolox_voc_s.py"
ckpt_path = "weights/best_ckpt.pth"
images_dir = "/home/navavision/Desktop/Avantik_Tasks/YOLOX/sample_em"

device = "cuda" if torch.cuda.is_available() else "cpu"

print(f"🖥 Device: {device}")

# ---------------------------------------
# LOAD MODEL
# ---------------------------------------

model = load_model(exp_file, ckpt_path, device)
model.eval()

print("✅ Model loaded")

# ---------------------------------------
# EMBEDDING EXTRACTOR
# ---------------------------------------

extractor = EmbeddingExtractor(
    model=model,
    device=device
)

# ---------------------------------------
# CREATE SAVE FOLDERS
# ---------------------------------------

os.makedirs("saved_embeddings/npy", exist_ok=True)
os.makedirs("saved_embeddings/pkl", exist_ok=True)

# ---------------------------------------
# LOAD IMAGES
# ---------------------------------------

image_files = sorted([
    f for f in os.listdir(images_dir)
    if f.lower().endswith((".jpg", ".jpeg", ".png"))
])

print(f"📁 Total Images: {len(image_files)}")

start_time = time.time()

# ---------------------------------------
# STEP 1 STORAGE (IMPORTANT)
# ---------------------------------------

all_embeddings = []
all_image_names = []

# ---------------------------------------
# LOOP
# ---------------------------------------

for idx, image_name in enumerate(image_files):

    image_path = os.path.join(images_dir, image_name)

    try:
        embedding = extractor.extract_embedding(image_path)

        # convert tensor → numpy
        if torch.is_tensor(embedding):
            embedding = embedding.detach().cpu().numpy()

        embedding = embedding.squeeze()   # IMPORTANT

        base_name = os.path.splitext(image_name)[0]

        npy_path = f"saved_embeddings/npy/{base_name}.npy"
        pkl_path = f"saved_embeddings/pkl/{base_name}.pkl"

        save_npy(embedding, npy_path)
        save_pkl(embedding, pkl_path)

        # -----------------------------
        # STEP 1: COLLECT FOR MASTER FILE
        # -----------------------------
        all_embeddings.append(embedding)
        all_image_names.append(image_name)

        print(f"✅ {idx+1}/{len(image_files)} {image_name}")

    except Exception as e:
        print(f"❌ Error: {image_name}")
        print(e)

        

all_embeddings = []
all_image_names = []

for idx, image_name in enumerate(image_files):

    image_path = os.path.join(images_dir, image_name)

    try:
        embedding = extractor.extract_embedding(image_path)

        if torch.is_tensor(embedding):
            embedding = embedding.detach().cpu().numpy()

        embedding = embedding.squeeze()

        base_name = os.path.splitext(image_name)[0]

        npy_path = f"saved_embeddings/npy/{base_name}.npy"
        pkl_path = f"saved_embeddings/pkl/{base_name}.pkl"

        save_npy(embedding, npy_path)
        save_pkl(embedding, pkl_path)

        # collect for master file
        all_embeddings.append(embedding)
        all_image_names.append(image_name)

        print(f"✅ {idx+1}/{len(image_files)} {image_name}")

    except Exception as e:
        print(f"❌ Error: {image_name}")
        print(e)


# ---------------------------------------
# MASTER FILE (FIXED)
# ---------------------------------------

all_embeddings = np.array(all_embeddings)

print("Final embedding shape:", all_embeddings.shape)

np.save("saved_embeddings/embeddings_512.npy", all_embeddings)

print("✅ MASTER FILE CREATED: embeddings_512.npy")