from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import os
import inspect
import shutil
import numpy as np
from sklearn.neighbors import LocalOutlierFactor
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from scipy.spatial.distance import cosine
import cv2
from pydantic import BaseModel
import uvicorn

# =====================================================
# FASTAPI APP
# =====================================================

app = FastAPI(title="YOLOX Drift Dashboard API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================================================
# CONFIGURATION
# =====================================================

REF_DIR = "data/reference"
PROD_DIR = "data/production"
UI_DIR = "UI"

EMBEDDINGS_CACHE = {}

os.makedirs(REF_DIR, exist_ok=True)
os.makedirs(PROD_DIR, exist_ok=True)

# =====================================================
# OPTIONAL YOLOX MODEL LOAD
# =====================================================

def load_yolox_model():

    try:
        import sys

        sys.path.insert(0, "YOLOX")

        from yolox.exp import get_exp

        exp = get_exp(exp_name="yolox_s")

        model = exp.get_model()

        print("✅ YOLOX model loaded")

        return model

    except Exception as e:

        print("⚠️ YOLOX model not loaded")
        print(e)

        return None


model = load_yolox_model()

# =====================================================
# FEATURE EXTRACTION
# =====================================================

def extract_features_opencv(image_path):

    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)

    if img is None:
        return np.random.rand(512)

    try:
        sift = cv2.SIFT_create()

        kp, des = sift.detectAndCompute(img, None)

        if des is None:
            return np.random.rand(512)

        descriptor = np.mean(des, axis=0)

        if len(descriptor) < 512:
            descriptor = np.pad(
                descriptor,
                (0, 512 - len(descriptor))
            )

        return descriptor[:512]

    except Exception:
        return np.random.rand(512)

# =====================================================
# LOAD EMBEDDINGS
# =====================================================

def get_dataset_records(folder, use_cache=True):

    if use_cache and folder in EMBEDDINGS_CACHE:
        return EMBEDDINGS_CACHE[folder]

    files = [
        f for f in os.listdir(folder)
        if f.lower().endswith(
            (".jpg", ".jpeg", ".png", ".bmp")
        )
    ]

    if len(files) == 0:

        result = (
            np.array([]),
            [],
            []
        )

        EMBEDDINGS_CACHE[folder] = result

        return result

    embeddings = []
    metadata = []

    print(f"\n[INFO] Extracting embeddings from {folder}")

    for fname in files[:1000]:

        path = os.path.join(folder, fname)

        emb = extract_features_opencv(path)

        embeddings.append(emb)

        metadata.append({
            "name": fname,
            "size_kb": round(
                os.path.getsize(path) / 1024,
                2
            )
        })

    embeddings = np.array(embeddings)

    result = (
        embeddings,
        files,
        metadata
    )

    EMBEDDINGS_CACHE[folder] = result

    print(f"[INFO] {len(files)} embeddings extracted")

    return result


def get_embeddings(folder, use_cache=True):

    embeddings, files, _ = get_dataset_records(
        folder,
        use_cache
    )

    return embeddings, files


def get_embeddings_with_metadata(folder, use_cache=True):

    return get_dataset_records(folder, use_cache)

# =====================================================
# RESET DATASET
# =====================================================

def reset_dataset_folder(folder):

    if os.path.isdir(folder):
        shutil.rmtree(folder)

    os.makedirs(folder, exist_ok=True)

# =====================================================
# CREATE TSNE / PCA PROJECTION
# =====================================================

def create_projection(ref_emb, prod_emb):

    ref_sample = ref_emb[:100]
    prod_sample = prod_emb[:100]

    combined = np.vstack([
        ref_sample,
        prod_sample
    ])

    # Fallback PCA
    if combined.shape[0] < 4:

        pca = PCA(n_components=3)

        projection = pca.fit_transform(combined)

        return (
            projection[:len(ref_sample)],
            projection[len(ref_sample):],
            "PCA"
        )

    perplexity = min(
        30,
        max(5, combined.shape[0] - 1)
    )

    tsne_kwargs = {
        "n_components": 3,
        "init": "pca",
        "perplexity": perplexity,
        "learning_rate": "auto",
        "random_state": 42,
    }

    tsne_params = inspect.signature(TSNE).parameters

    if "max_iter" in tsne_params:
        tsne_kwargs["max_iter"] = 1000
    else:
        tsne_kwargs["n_iter"] = 1000

    tsne = TSNE(**tsne_kwargs)

    projection = tsne.fit_transform(combined)

    return (
        projection[:len(ref_sample)],
        projection[len(ref_sample):],
        "TSNE"
    )

# =====================================================
# IMAGE SIZE SUMMARY
# =====================================================

def summarize_image_sizes(metadata):

    if not metadata:

        return {
            "total_size_kb": 0,
            "avg_size_kb": 0
        }

    sizes = [
        float(item["size_kb"])
        for item in metadata
    ]

    return {
        "total_size_kb": round(
            float(sum(sizes)),
            2
        ),

        "avg_size_kb": round(
            float(np.mean(sizes)),
            2
        )
    }

# =====================================================
# IDENTIFY DRIFTED IMAGES
# =====================================================

def identify_drifted_images(
    ref_emb,
    prod_emb,
    prod_files,
    prod_meta,
    ref_avg_size_kb,
    threshold=0.30
):

    ref_norm = ref_emb / (
        np.linalg.norm(
            ref_emb,
            axis=1,
            keepdims=True
        ) + 1e-10
    )

    prod_norm = prod_emb / (
        np.linalg.norm(
            prod_emb,
            axis=1,
            keepdims=True
        ) + 1e-10
    )

    ref_mean = np.mean(ref_norm, axis=0)

    ref_mean = ref_mean / (
        np.linalg.norm(ref_mean) + 1e-10
    )

    similarities = np.dot(prod_norm, ref_mean)

    distances = 1 - similarities

    drifted = []

    for idx, distance in enumerate(distances):

        if float(distance) > threshold:

            size_kb = float(
                prod_meta[idx]["size_kb"]
            )

            delta = round(
                size_kb - ref_avg_size_kb,
                2
            )

            drifted.append({

                "name": prod_files[idx],

                "size_kb": round(size_kb, 2),

                "distance": round(
                    float(distance),
                    4
                ),

                "delta_from_reference_avg_kb": delta,

                "size_relation":
                    "larger than reference average"
                    if delta >= 0
                    else "smaller than reference average"
            })

    drifted.sort(
        key=lambda item: item["distance"],
        reverse=True
    )

    return drifted

# =====================================================
# BUILD PRODUCTION IMAGE DETAILS
# =====================================================

def build_production_image_details(
    prod_files,
    prod_meta,
    drifted_images,
    ref_avg_size_kb
):

    drift_lookup = {
        item["name"]: item
        for item in drifted_images
    }

    details = []

    for idx, name in enumerate(prod_files):

        size_kb = float(
            prod_meta[idx]["size_kb"]
        )

        delta = round(
            size_kb - ref_avg_size_kb,
            2
        )

        drift_item = drift_lookup.get(name)

        details.append({

            "name": name,

            "size_kb": round(size_kb, 2),

            "delta_from_reference_avg_kb": delta,

            "size_relation":
                "larger than reference average"
                if delta >= 0
                else "smaller than reference average",

            "is_drifted":
                drift_item is not None,

            "drift_distance":
                round(
                    float(drift_item["distance"]),
                    4
                ) if drift_item else 0.0
        })

    return details

# =====================================================
# HOME & STATIC FILES
# =====================================================

@app.get("/")
async def home():
    index_path = os.path.join(UI_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path, media_type="text/html")
    raise HTTPException(status_code=404, detail="index.html not found")

@app.get("/static/{file_path:path}")
async def static_files(file_path: str):
    file_full_path = os.path.join(UI_DIR, file_path)
    if os.path.exists(file_full_path):
        return FileResponse(file_full_path)
    raise HTTPException(status_code=404, detail="File not found")

# =====================================================
# UPLOAD REFERENCE
# =====================================================

@app.post("/api/upload-reference")
async def upload_reference(files: list[UploadFile] = File(...)):
    
    if not files:
        return JSONResponse(
            status_code=400,
            content={
                "status": "error",
                "message": "No files provided"
            }
        )

    reset_dataset_folder(REF_DIR)
    
    count = 0
    
    for f in files:
        if f.filename.lower().endswith((".jpg", ".jpeg", ".png", ".bmp")):
            file_path = os.path.join(REF_DIR, f.filename)
            
            # Save file
            contents = await f.read()
            with open(file_path, "wb") as file_obj:
                file_obj.write(contents)
            
            count += 1

    EMBEDDINGS_CACHE.pop(REF_DIR, None)

    return {
        "status": "success",
        "uploaded": count,
        "message": f"{count} reference images uploaded"
    }

# =====================================================
# UPLOAD PRODUCTION
# =====================================================

@app.post("/api/upload-production")
async def upload_production(files: list[UploadFile] = File(...)):
    
    if not files:
        return JSONResponse(
            status_code=400,
            content={
                "status": "error",
                "message": "No files provided"
            }
        )

    reset_dataset_folder(PROD_DIR)

    count = 0

    for f in files:
        if f.filename.lower().endswith((".jpg", ".jpeg", ".png", ".bmp")):
            file_path = os.path.join(PROD_DIR, f.filename)
            
            # Save file
            contents = await f.read()
            with open(file_path, "wb") as file_obj:
                file_obj.write(contents)
            
            count += 1

    EMBEDDINGS_CACHE.pop(PROD_DIR, None)

    return {
        "status": "success",
        "uploaded": count,
        "message": f"{count} production images uploaded"
    }

# =====================================================
# STATS
# =====================================================

@app.get("/api/stats")
async def get_stats():
    
    ref_emb, ref_files = get_embeddings(REF_DIR)
    prod_emb, prod_files = get_embeddings(PROD_DIR)

    return {
        "reference": {
            "count": len(ref_files),
            "samples": len(ref_emb)
        },
        "production": {
            "count": len(prod_files),
            "samples": len(prod_emb)
        }
    }

# =====================================================
# RUN DRIFT
# =====================================================

class HyperParams(BaseModel):
    drift_threshold: float = 0.30
    lof_neighbors: int = 20
    lof_contamination: float = 0.1
    pca_components: int = 3
    binomial_n: int = 100
    binomial_p: float = 0.5

@app.post("/api/run-drift")
async def run_drift(params: HyperParams = None):
    
    try:
        
        ref_emb, ref_files, ref_meta = \
            get_embeddings_with_metadata(REF_DIR)

        prod_emb, prod_files, prod_meta = \
            get_embeddings_with_metadata(PROD_DIR)

        if len(ref_emb) == 0 or len(prod_emb) == 0:
            return {
                "status": "error",
                "message": "Upload reference and production images first"
            }

        # =================================================
        # DRIFT SCORE
        # =================================================

        ref_mean = np.mean(ref_emb, axis=0)
        prod_mean = np.mean(prod_emb, axis=0)

        ref_mean = ref_mean / (
            np.linalg.norm(ref_mean) + 1e-10
        )

        prod_mean = prod_mean / (
            np.linalg.norm(prod_mean) + 1e-10
        )

        drift_score = cosine(
            ref_mean,
            prod_mean
        )

        # =================================================
        # LOF OUTLIERS
        # =================================================

        combined = np.vstack([
            ref_emb,
            prod_emb
        ])

        # Use hyperparams if provided
        lof_neighbors = params.lof_neighbors if params else 20
        lof_contamination = params.lof_contamination if params else 0.1

        lof = LocalOutlierFactor(
            n_neighbors=min(
                lof_neighbors,
                len(combined) // 2
            ),
            contamination=lof_contamination
        )

        labels = lof.fit_predict(combined)

        ref_labels = labels[:len(ref_emb)]
        prod_labels = labels[len(ref_emb):]

        ref_outliers = int(
            np.sum(ref_labels == -1)
        )

        prod_outliers = int(
            np.sum(prod_labels == -1)
        )

        # =================================================
        # TSNE
        # =================================================

        ref_3d, prod_3d, projection_type = \
            create_projection(
                ref_emb,
                prod_emb
            )

        # =================================================
        # IMAGE ANALYSIS
        # =================================================

        ref_size_summary = \
            summarize_image_sizes(ref_meta)

        prod_size_summary = \
            summarize_image_sizes(prod_meta)

        # Use hyperparams if provided
        drift_threshold = params.drift_threshold if params else 0.30
        
        drifted_images = identify_drifted_images(
            ref_emb,
            prod_emb,
            prod_files,
            prod_meta,
            ref_size_summary["avg_size_kb"],
            threshold=drift_threshold
        )

        production_images = \
            build_production_image_details(
                prod_files,
                prod_meta,
                drifted_images,
                ref_size_summary["avg_size_kb"]
            )

        total_sample_count = len(combined)

        outlier_ratio = round(
            (
                ref_outliers + prod_outliers
            ) / total_sample_count,
            4
        )

        data_quality = round(
            100 * (1 - outlier_ratio),
            2
        )

        production_drift_percent = round(
            (
                len(drifted_images)
                / len(prod_files)
            ) * 100,
            2
        )

        # =================================================
        # RESPONSE
        # =================================================

        return {
            "status": "success",
            "drift_score": float(drift_score),
            "drift_detected": float(drift_score) > drift_threshold,
            "drift_threshold": drift_threshold,
            "reference": {
                "count": len(ref_files),
                "outliers": ref_outliers
            },
            "production": {
                "count": len(prod_files),
                "outliers": prod_outliers
            },
            "visualization": {
                "ref_3d": ref_3d.tolist(),
                "prod_3d": prod_3d.tolist(),
                "ref_labels": ref_labels.tolist(),
                "prod_labels": prod_labels.tolist(),
                "projection_type": projection_type
            },
            "statistics": {
                "total_drift_samples": total_sample_count,
                "outlier_ratio": outlier_ratio,
                "data_quality": data_quality,
                "drifted_count": len(drifted_images),
                "production_drift_percent": production_drift_percent,
                "drifted_images": drifted_images,
                "production_images": production_images,
                "ref_total_size_kb": ref_size_summary["total_size_kb"],
                "ref_avg_size_kb": ref_size_summary["avg_size_kb"],
                "prod_total_size_kb": prod_size_summary["total_size_kb"],
                "prod_avg_size_kb": prod_size_summary["avg_size_kb"]
            }
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

# =====================================================
# CLEAR DATA
# =====================================================

@app.post("/api/clear")
async def clear_data():
    
    try:
        
        shutil.rmtree(REF_DIR, ignore_errors=True)
        shutil.rmtree(PROD_DIR, ignore_errors=True)

        os.makedirs(REF_DIR, exist_ok=True)
        os.makedirs(PROD_DIR, exist_ok=True)

        EMBEDDINGS_CACHE.clear()

        return {
            "status": "success",
            "message": "All data cleared"
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

# =====================================================
# MAIN
# =====================================================

if __name__ == "__main__":
    import uvicorn

    print("\n🚀 YOLOX DRIFT DASHBOARD")
    print("👉 http://127.0.0.1:8000")
    print("📦 Backend ready\n")

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        reload=False
    )

'''
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware

import os
import shutil
import numpy as np
import cv2

from sklearn.neighbors import LocalOutlierFactor
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from scipy.spatial.distance import cosine
import inspect

# =========================
# APP
# =========================

app = FastAPI(title="YOLOX Drift Dashboard")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# PATHS (IMPORTANT FIX)
# =========================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

REF_DIR = os.path.join(BASE_DIR, "data", "reference")
PROD_DIR = os.path.join(BASE_DIR, "data", "production")

os.makedirs(REF_DIR, exist_ok=True)
os.makedirs(PROD_DIR, exist_ok=True)

EMBEDDINGS_CACHE = {}

# =========================
# FEATURE EXTRACTION
# =========================

def extract_features(image_path):
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)

    if img is None:
        return np.random.rand(512)

    try:
        sift = cv2.SIFT_create()
        kp, des = sift.detectAndCompute(img, None)

        if des is None:
            return np.random.rand(512)

        vec = np.mean(des, axis=0)

        if len(vec) < 512:
            vec = np.pad(vec, (0, 512 - len(vec)))

        return vec[:512]

    except:
        return np.random.rand(512)

# =========================
# LOAD EMBEDDINGS
# =========================

def load_embeddings(folder):
    if folder in EMBEDDINGS_CACHE:
        return EMBEDDINGS_CACHE[folder]

    files = [
        f for f in os.listdir(folder)
        if f.lower().endswith((".jpg", ".png", ".jpeg", ".bmp"))
    ]

    embeddings = []
    meta = []

    for f in files:
        path = os.path.join(folder, f)
        emb = extract_features(path)

        embeddings.append(emb)
        meta.append({
            "name": f,
            "size_kb": round(os.path.getsize(path) / 1024, 2)
        })

    embeddings = np.array(embeddings)

    EMBEDDINGS_CACHE[folder] = (embeddings, files, meta)
    return embeddings, files, meta

# =========================
# TSNE (YOU ASKED THIS)
# =========================

def create_projection(ref_emb, prod_emb):

    ref = ref_emb[:100]
    prod = prod_emb[:100]

    combined = np.vstack([ref, prod])

    if combined.shape[0] < 4:
        pca = PCA(n_components=3)
        proj = pca.fit_transform(combined)

        return proj[:len(ref)], proj[len(ref):], "PCA"

    tsne = TSNE(
        n_components=3,
        perplexity=min(30, len(combined) - 1),
        init="pca",
        random_state=42
    )

    proj = tsne.fit_transform(combined)

    return proj[:len(ref)], proj[len(ref):], "TSNE"

# =========================
# HOME (FIXED FOR YOUR UI FILES)
# =========================

@app.get("/")
def home():
    return FileResponse(os.path.join(BASE_DIR, "index.html"))

# =========================
# UPLOADS
# =========================

@app.post("/api/upload-reference")
async def upload_reference(files: list[UploadFile] = File(...)):

    shutil.rmtree(REF_DIR, ignore_errors=True)
    os.makedirs(REF_DIR, exist_ok=True)

    count = 0

    for f in files:
        path = os.path.join(REF_DIR, f.filename)
        with open(path, "wb") as buffer:
            shutil.copyfileobj(f.file, buffer)
        count += 1

    EMBEDDINGS_CACHE.pop(REF_DIR, None)

    return {"status": "success", "uploaded": count}


@app.post("/api/upload-production")
async def upload_production(files: list[UploadFile] = File(...)):

    shutil.rmtree(PROD_DIR, ignore_errors=True)
    os.makedirs(PROD_DIR, exist_ok=True)

    count = 0

    for f in files:
        path = os.path.join(PROD_DIR, f.filename)
        with open(path, "wb") as buffer:
            shutil.copyfileobj(f.file, buffer)
        count += 1

    EMBEDDINGS_CACHE.pop(PROD_DIR, None)

    return {"status": "success", "uploaded": count}

# =========================
# STATS
# =========================

@app.get("/api/stats")
def stats():
    ref_emb, ref_files, _ = load_embeddings(REF_DIR)
    prod_emb, prod_files, _ = load_embeddings(PROD_DIR)

    return {
        "reference": len(ref_files),
        "production": len(prod_files)
    }

# =========================
# DRIFT ANALYSIS
# =========================

@app.post("/api/run-drift")
def run_drift():

    ref_emb, ref_files, ref_meta = load_embeddings(REF_DIR)
    prod_emb, prod_files, prod_meta = load_embeddings(PROD_DIR)

    if len(ref_emb) == 0 or len(prod_emb) == 0:
        return {"error": "Upload images first"}

    # drift score
    r = np.mean(ref_emb, axis=0)
    p = np.mean(prod_emb, axis=0)

    r = r / (np.linalg.norm(r) + 1e-10)
    p = p / (np.linalg.norm(p) + 1e-10)

    drift_score = cosine(r, p)

    # LOF
    combined = np.vstack([ref_emb, prod_emb])
    lof = LocalOutlierFactor(n_neighbors=20, contamination=0.1)
    labels = lof.fit_predict(combined)

    ref_out = np.sum(labels[:len(ref_emb)] == -1)
    prod_out = np.sum(labels[len(ref_emb):] == -1)

    # TSNE  ✔ YOU WANTED THIS
    ref_3d, prod_3d, proj_type = create_projection(ref_emb, prod_emb)

    return {
        "drift_score": float(drift_score),
        "drift_detected": drift_score > 0.30,
        "outliers": {
            "reference": int(ref_out),
            "production": int(prod_out)
        },
        "visualization": {
            "ref_3d": ref_3d.tolist(),
            "prod_3d": prod_3d.tolist(),
            "projection_type": proj_type
        }
    }

# =========================
# CLEAR
# =========================

@app.post("/api/clear")
def clear():
    shutil.rmtree(REF_DIR, ignore_errors=True)
    shutil.rmtree(PROD_DIR, ignore_errors=True)

    os.makedirs(REF_DIR, exist_ok=True)
    os.makedirs(PROD_DIR, exist_ok=True)

    EMBEDDINGS_CACHE.clear()

    return {"status": "cleared"}'''