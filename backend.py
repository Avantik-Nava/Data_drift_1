from flask import Flask, request, jsonify, send_from_directory
import os
import numpy as np
from sklearn.neighbors import LocalOutlierFactor
from sklearn.decomposition import PCA
from scipy.spatial.distance import cosine
from scipy.stats import binom
import cv2
from pathlib import Path
import json

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024

# =====================================================
# CONFIGURATION & HYPERPARAMETERS
# =====================================================
REF_DIR = "data/reference"
PROD_DIR = "data/production"
UI_DIR = "UI"
EMBEDDINGS_CACHE = {}

# Hyperparameter storage
HYPERPARAMS = {
    "drift_threshold": 0.30,
    "lof_n_neighbors": 20,
    "lof_contamination": 0.1,
    "pca_components": 3,
    "binomial_n": 100,
    "binomial_p": 0.5
}

os.makedirs(REF_DIR, exist_ok=True)
os.makedirs(PROD_DIR, exist_ok=True)

# =====================================================
# UTILITY: Extract Features from Images
# =====================================================
def extract_features_opencv(image_path):
    """Extract features using OpenCV SIFT"""
    try:
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            return np.random.rand(512)
        
        sift = cv2.SIFT_create()
        kp, des = sift.detectAndCompute(img, None)
        
        if des is None:
            return np.random.rand(512)
        
        descriptor = np.mean(des, axis=0)
        if len(descriptor) < 512:
            descriptor = np.pad(descriptor, (0, 512 - len(descriptor)))
        return descriptor[:512]
    except:
        return np.random.rand(512)

# =====================================================
# UTILITY: Load and Cache Embeddings
# =====================================================
def get_embeddings(folder, use_cache=True):
    """Extract embeddings from images in a folder"""
    if use_cache and folder in EMBEDDINGS_CACHE:
        return EMBEDDINGS_CACHE[folder]
    
    files = [
        f for f in os.listdir(folder) if os.path.isfile(os.path.join(folder, f))
        and f.lower().endswith((".jpg", ".png", ".jpeg", ".bmp"))
    ]
    
    if len(files) == 0:
        return np.array([]), []
    
    embeddings = []
    for fname in files[:1000]:
        path = os.path.join(folder, fname)
        emb = extract_features_opencv(path)
        embeddings.append(emb)
    
    embeddings = np.array(embeddings)
    EMBEDDINGS_CACHE[folder] = (embeddings, files)
    return embeddings, files

# =====================================================
# API: SERVE MAIN PAGE
# =====================================================
@app.route("/")
def home():
    return send_from_directory(UI_DIR, "index.html")

@app.route("/<path:filename>")
def serve_static(filename):
    if filename.endswith(('.css', '.js')):
        return send_from_directory(UI_DIR, filename)
    return send_from_directory(UI_DIR, "index.html")

# =====================================================
# API: UPLOAD FILES (SINGLE OR FOLDER)
# =====================================================
@app.route("/api/upload-reference", methods=["POST"])
def upload_reference():
    files = request.files.getlist("files")
    if not files:
        return jsonify({"status": "error", "message": "No files provided"}), 400
    
    count = 0
    for f in files:
        if f.filename and f.filename.lower().endswith((".jpg", ".png", ".jpeg", ".bmp")):
            f.save(os.path.join(REF_DIR, f.filename))
            count += 1
    
    EMBEDDINGS_CACHE.pop(REF_DIR, None)
    return jsonify({
        "status": "success",
        "uploaded": count,
        "message": f"Uploaded {count} images to reference dataset"
    })

@app.route("/api/upload-production", methods=["POST"])
def upload_production():
    files = request.files.getlist("files")
    if not files:
        return jsonify({"status": "error", "message": "No files provided"}), 400
    
    count = 0
    for f in files:
        if f.filename and f.filename.lower().endswith((".jpg", ".png", ".jpeg", ".bmp")):
            f.save(os.path.join(PROD_DIR, f.filename))
            count += 1
    
    EMBEDDINGS_CACHE.pop(PROD_DIR, None)
    return jsonify({
        "status": "success",
        "uploaded": count,
        "message": f"Uploaded {count} images to production dataset"
    })

# =====================================================
# API: GET/SET HYPERPARAMETERS
# =====================================================
@app.route("/api/hyperparams", methods=["GET"])
def get_hyperparams():
    """Get current hyperparameters"""
    return jsonify(HYPERPARAMS)

@app.route("/api/hyperparams", methods=["POST"])
def set_hyperparams():
    """Update hyperparameters"""
    data = request.json
    for key in data:
        if key in HYPERPARAMS:
            HYPERPARAMS[key] = data[key]
    return jsonify({"status": "success", "hyperparams": HYPERPARAMS})

# =====================================================
# API: STATISTICS & BINOMIAL ANALYSIS
# =====================================================
@app.route("/api/statistics", methods=["GET"])
def get_statistics():
    """Calculate statistical metrics including binomial distribution"""
    try:
        ref_emb, ref_files = get_embeddings(REF_DIR)
        prod_emb, prod_files = get_embeddings(PROD_DIR)
        
        if ref_emb.size == 0 or prod_emb.size == 0:
            return jsonify({"status": "error", "message": "No data available"}), 400
        
        # Basic statistics
        ref_mean = np.mean(ref_emb, axis=0)
        ref_std = np.std(ref_emb, axis=0)
        prod_mean = np.mean(prod_emb, axis=0)
        prod_std = np.std(prod_emb, axis=0)
        
        # Binomial distribution analysis
        n_trials = HYPERPARAMS["binomial_n"]
        p_success = HYPERPARAMS["binomial_p"]
        
        # Generate binomial distribution
        x = np.arange(0, n_trials + 1)
        binomial_pmf = binom.pmf(x, n_trials, p_success)
        binomial_cdf = binom.cdf(x, n_trials, p_success)
        
        # Outlier ratio as binomial parameter
        outlier_ratio = len(prod_files) * HYPERPARAMS["lof_contamination"]
        
        return jsonify({
            "status": "success",
            "reference": {
                "count": len(ref_files),
                "mean": float(np.mean(ref_emb)),
                "std": float(np.std(ref_emb)),
                "min": float(np.min(ref_emb)),
                "max": float(np.max(ref_emb)),
                "median": float(np.median(ref_emb))
            },
            "production": {
                "count": len(prod_files),
                "mean": float(np.mean(prod_emb)),
                "std": float(np.std(prod_emb)),
                "min": float(np.min(prod_emb)),
                "max": float(np.max(prod_emb)),
                "median": float(np.median(prod_emb))
            },
            "binomial": {
                "n_trials": n_trials,
                "p_success": p_success,
                "expected_value": float(n_trials * p_success),
                "variance": float(n_trials * p_success * (1 - p_success)),
                "std_dev": float(np.sqrt(n_trials * p_success * (1 - p_success))),
                "pmf_x": x.tolist()[:50],
                "pmf_values": binomial_pmf.tolist()[:50],
                "cdf_x": x.tolist()[:50],
                "cdf_values": binomial_cdf.tolist()[:50]
            },
            "hyperparams": HYPERPARAMS
        })
    
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# =====================================================
# API: GET DATASET STATS
# =====================================================
@app.route("/api/stats", methods=["GET"])
def get_stats():
    ref_emb, ref_files = get_embeddings(REF_DIR)
    prod_emb, prod_files = get_embeddings(PROD_DIR)
    
    return jsonify({
        "reference": {
            "count": len(ref_files),
            "samples": len(ref_emb)
        },
        "production": {
            "count": len(prod_files),
            "samples": len(prod_emb)
        }
    })

# =====================================================
# API: RUN DRIFT ANALYSIS
# =====================================================
@app.route("/api/run-drift", methods=["POST"])
def run_drift():
    try:
        ref_emb, ref_files = get_embeddings(REF_DIR)
        prod_emb, prod_files = get_embeddings(PROD_DIR)
        
        if ref_emb.size == 0 or prod_emb.size == 0:
            return jsonify({
                "status": "error",
                "message": "Upload reference & production images first"
            }), 400
        
        # -------- CENTROID DRIFT --------
        ref_mean = np.mean(ref_emb, axis=0)
        prod_mean = np.mean(prod_emb, axis=0)
        
        ref_mean = ref_mean / (np.linalg.norm(ref_mean) + 1e-10)
        prod_mean = prod_mean / (np.linalg.norm(prod_mean) + 1e-10)
        
        drift_score = cosine(ref_mean, prod_mean)
        
        # -------- LOF OUTLIERS (with hyperparams) --------
        combined = np.vstack([ref_emb, prod_emb])
        lof = LocalOutlierFactor(
            n_neighbors=HYPERPARAMS["lof_n_neighbors"],
            contamination=HYPERPARAMS["lof_contamination"]
        )
        labels = lof.fit_predict(combined)
        
        prod_outliers = int(np.sum(labels[len(ref_emb):] == -1))
        ref_outliers = int(np.sum(labels[:len(ref_emb)] == -1))
        
        # -------- PCA 3D PROJECTION --------
        pca = PCA(n_components=HYPERPARAMS["pca_components"])
        combined_3d = pca.fit_transform(combined)
        
        ref_3d = combined_3d[:len(ref_emb)]
        prod_3d = combined_3d[len(ref_emb):]
        
        # Get outlier labels for visualization
        ref_labels = labels[:len(ref_emb)]
        prod_labels = labels[len(ref_emb):]
        
        return jsonify({
            "status": "success",
            "drift_score": float(drift_score),
            "drift_detected": float(drift_score) > HYPERPARAMS["drift_threshold"],
            "drift_threshold": HYPERPARAMS["drift_threshold"],
            "reference": {
                "count": len(ref_files),
                "outliers": ref_outliers,
                "centroid": ref_mean.tolist()[:10]
            },
            "production": {
                "count": len(prod_files),
                "outliers": prod_outliers,
                "centroid": prod_mean.tolist()[:10]
            },
            "visualization": {
                "ref_3d": ref_3d[:100].tolist(),
                "prod_3d": prod_3d[:100].tolist(),
                "ref_labels": ref_labels[:100].tolist(),
                "prod_labels": prod_labels[:100].tolist(),
                "pca_variance": pca.explained_variance_ratio_.tolist()
            },
            "statistics": {
                "total_drift_samples": len(combined),
                "outlier_ratio": round((prod_outliers + ref_outliers) / len(combined), 4),
                "data_quality": round(100 * (1 - (prod_outliers + ref_outliers) / len(combined)), 2)
            },
            "hyperparams": HYPERPARAMS
        })
    
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

# =====================================================
# API: CLEAR CACHE
# =====================================================
@app.route("/api/clear", methods=["POST"])
def clear_data():
    import shutil
    try:
        if os.path.exists(REF_DIR):
            shutil.rmtree(REF_DIR)
        if os.path.exists(PROD_DIR):
            shutil.rmtree(PROD_DIR)
        os.makedirs(REF_DIR, exist_ok=True)
        os.makedirs(PROD_DIR, exist_ok=True)
        EMBEDDINGS_CACHE.clear()
        return jsonify({"status": "success", "message": "All data cleared"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

# =====================================================
# RUN SERVER
# =====================================================
if __name__ == "__main__":
    print("🚀 Professional YOLOX Drift Dashboard with Advanced Statistics")
    print("👉 http://127.0.0.1:5000")
    app.run(debug=True, port=5000, threaded=True)