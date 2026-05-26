# 🏗️ System Architecture - YOLOX Drift Dashboard

## 📊 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER BROWSER (Frontend)                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │         Modern Responsive Web Dashboard (HTML/CSS/JS)   │   │
│  │                                                          │   │
│  │  ┌─────────────┐ ┌──────────────┐ ┌────────────────┐   │   │
│  │  │  Dashboard  │ │Upload Data   │ │Drift Analysis  │   │   │
│  │  │  (Overview) │ │(Drag & Drop) │ │(Run Analysis)  │   │   │
│  │  └─────────────┘ └──────────────┘ └────────────────┘   │   │
│  │                                                          │   │
│  │  ┌──────────────────┐ ┌─────────────────────────────┐  │   │
│  │  │ 3D Visualization │ │ Insights & Interpretation   │  │   │
│  │  │ (Plotly Charts)  │ │ (Data Quality & Guide)      │  │   │
│  │  └──────────────────┘ └─────────────────────────────┘  │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
                    HTTP/REST API Calls
                              │
┌─────────────────────────────────────────────────────────────────┐
│                      FLASK SERVER (Backend)                     │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              API Endpoints (6 total)                    │   │
│  │                                                          │   │
│  │  POST /api/upload-reference  ──→  Save images          │   │
│  │  POST /api/upload-production ──→  Save images          │   │
│  │  POST /api/run-drift         ──→  Run analysis         │   │
│  │  GET  /api/stats            ──→  Return metrics       │   │
│  │  POST /api/clear            ──→  Clear data           │   │
│  │  GET  /                     ──→  Serve dashboard      │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
            Data Processing Pipeline
                              │
┌─────────────────────────────────────────────────────────────────┐
│                    DATA PROCESSING ENGINE                       │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                 Image Processing                        │   │
│  │                                                          │   │
│  │  Reference Images → SIFT Features (512-dim) → Cache   │   │
│  │  Production Images → SIFT Features (512-dim) → Cache  │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              Drift Detection Pipeline                  │   │
│  │                                                          │   │
│  │  1. Normalize embeddings                               │   │
│  │  2. Calculate centroid drift (Cosine distance)         │   │
│  │  3. Apply LOF (Local Outlier Factor)                   │   │
│  │  4. Reduce to 3D with PCA                              │   │
│  │  5. Calculate statistics                               │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────────┐
│                        FILE SYSTEM                              │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  data/reference/       ← Reference images (uploaded)    │   │
│  │  data/production/      ← Production images (uploaded)   │   │
│  │  UI/                   ← Frontend files (static)        │   │
│  │  YOLOX/                ← Model library (optional)       │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Data Flow Pipeline

### 1. Upload Phase
```
User Drag & Drops Images
        ↓
Frontend (app.js) Validates Files
        ↓
Sends FormData to /api/upload-reference or /api/upload-production
        ↓
Backend (Flask) Receives & Saves to data/reference/ or data/production/
        ↓
Cache Cleared for Next Analysis
```

### 2. Analysis Phase
```
User Clicks "START ANALYSIS"
        ↓
Frontend Calls POST /api/run-drift
        ↓
Backend Loads Images from Both Directories
        ↓
Extract SIFT Features (512-dimensional)
        ↓
Normalize Embeddings
        ↓
Calculate Centroid Drift (Cosine Distance)
        ↓
Apply LOF for Outlier Detection
        ↓
Reduce to 3D using PCA
        ↓
Calculate Statistics & Data Quality
        ↓
Return JSON with All Results
        ↓
Frontend Displays Results in Dashboard
```

### 3. Visualization Phase
```
Backend Sends 3D Coordinates
        ↓
Frontend Receives Data
        ↓
Plotly Renders Interactive 3D Chart
        ↓
User Can Rotate, Zoom, Pan
        ↓
Color-coded: Blue (Reference) / Purple (Production)
```

---

## 📚 Component Breakdown

### Frontend Components

```javascript
// app.js - 400+ lines of professional code

STATE MANAGEMENT
  ├── appState = { refFiles, prodFiles, analysisResults }
  └── Tracks application state

TAB SWITCHING
  ├── switchTab(tabName)
  ├── Updates UI display
  └── Loads data as needed

FILE UPLOAD
  ├── setupDropZone()
  ├── handleFiles()
  ├── displayFileList()
  └── uploadDataset()

ANALYSIS
  ├── runAnalysis()
  ├── displayAnalysisResults()
  └── updateStats()

VISUALIZATION
  ├── loadVisualization()
  ├── Plotly rendering
  └── Interactive 3D chart

UTILITIES
  ├── showError() / showSuccess()
  ├── setStatusBadge()
  ├── clearAllData()
  └── formatSize()
```

### Backend Components

```python
# backend.py - 220+ lines of professional code

CONFIGURATION
  ├── REF_DIR = "data/reference"
  ├── PROD_DIR = "data/production"
  ├── UI_DIR = "UI"
  └── EMBEDDINGS_CACHE = {}

FEATURE EXTRACTION
  ├── extract_features_opencv()
  │   ├── Read image (cv2.imread)
  │   ├── Initialize SIFT detector
  │   ├── Extract keypoints & descriptors
  │   ├── Average descriptors → 512-dim
  │   └── Return embedding
  └── get_embeddings()
      ├── List images in folder
      ├── Extract features for each
      ├── Cache results
      └── Return numpy array

API ENDPOINTS (6 TOTAL)
  ├── GET / → Serve index.html
  ├── POST /api/upload-reference → Save images
  ├── POST /api/upload-production → Save images
  ├── GET /api/stats → Return dataset statistics
  ├── POST /api/run-drift → Run full analysis
  └── POST /api/clear → Delete all data

DRIFT ANALYSIS ENGINE
  ├── Load embeddings from both directories
  ├── Normalize embeddings
  ├── Calculate centroid drift
  │   ├── Compute mean of each set
  │   ├── Normalize vectors
  │   └── Calculate cosine distance
  ├── Apply LOF
  │   ├── Combine embeddings
  │   ├── Fit LOF model
  │   └── Identify outliers
  ├── PCA Reduction
  │   ├── Fit PCA (3 components)
  │   ├── Transform data
  │   └── Get variance explained
  └── Return comprehensive results

ERROR HANDLING
  ├── File validation
  ├── Try-catch blocks
  ├── JSON error responses
  └── Meaningful error messages
```

---

## 🔐 Security Architecture

```
┌──────────────────────────────────────────────┐
│        FRONTEND VALIDATION                   │
│  • File type checking (images only)         │
│  • File size validation                      │
│  • User feedback on errors                  │
└──────────────────────────────────────────────┘
                    ↓
┌──────────────────────────────────────────────┐
│        BACKEND VALIDATION                    │
│  • File type re-verification                │
│  • Path traversal prevention                │
│  • Error handling & logging                 │
│  • Max file size enforcement (500MB)        │
└──────────────────────────────────────────────┘
                    ↓
┌──────────────────────────────────────────────┐
│        FILE SYSTEM PROTECTION                │
│  • Files stored in safe directories         │
│  • Data separated by dataset type           │
│  • Cache management                         │
│  • Cleanup on clear operation               │
└──────────────────────────────────────────────┘
```

---

## ⚙️ Technology Stack Visualization

```
┌─ FRONTEND ─────────────────────────────────┐
│  HTML5                                      │
│  └─ Semantic markup                        │
│  CSS3                                       │
│  └─ Modern styling (gradients, flex)       │
│  JavaScript (Vanilla)                      │
│  └─ Fetch API, DOM manipulation            │
│  Plotly.js                                 │
│  └─ 3D interactive charts                  │
│  Font Awesome                              │
│  └─ Icons & visual elements                │
└─────────────────────────────────────────────┘

┌─ BACKEND ──────────────────────────────────┐
│  Python 3.8+                               │
│  Flask 2.3+                                │
│  └─ Web framework                          │
│  NumPy                                     │
│  └─ Numerical computing                    │
│  SciPy                                     │
│  └─ Scientific functions                   │
│  scikit-learn                              │
│  └─ Machine learning (LOF, PCA)            │
│  OpenCV                                    │
│  └─ SIFT feature extraction                │
│  Pillow                                    │
│  └─ Image handling                         │
└─────────────────────────────────────────────┘

┌─ DATA LAYER ───────────────────────────────┐
│  File System                               │
│  ├─ data/reference/     (uploaded images) │
│  ├─ data/production/    (uploaded images) │
│  └─ Cache              (computed features) │
│  Memory Cache                              │
│  └─ EMBEDDINGS_CACHE   (performance)      │
└─────────────────────────────────────────────┘
```

---

## 📈 Performance Optimization

```
┌─ UPLOAD OPTIMIZATION ──────────────────────┐
│  • Drag & drop (no page refresh)           │
│  • Batch file handling                     │
│  • Incremental upload feedback             │
└─────────────────────────────────────────────┘

┌─ PROCESSING OPTIMIZATION ──────────────────┐
│  • SIFT caching (avoid re-extraction)      │
│  • LOF parameters tuned                    │
│  • PCA limited to 500 samples for viz      │
│  • Vectorized NumPy operations             │
└─────────────────────────────────────────────┘

┌─ RENDERING OPTIMIZATION ──────────────────┐
│  • On-demand visualization                 │
│  • Lazy loading of tabs                    │
│  • Efficient DOM updates                   │
│  • Plotly WebGL rendering option           │
└─────────────────────────────────────────────┘

┌─ MEMORY OPTIMIZATION ──────────────────────┐
│  • Embedding cache reuse                   │
│  • 1000 image limit per dataset            │
│  • Efficient numpy arrays                  │
│  • Garbage collection on clear             │
└─────────────────────────────────────────────┘
```

---

## 🔌 Extension Points

### Easy to Add:

```
1. NEW METRICS
   • Modify displayAnalysisResults() in app.js
   • Add new metric cards

2. NEW DETECTION METHODS
   • Add functions to backend.py
   • Call from run_drift()

3. NEW VISUALIZATIONS
   • Add new tab in index.html
   • Create visualization function in app.js

4. DATABASE INTEGRATION
   • Add SQLite/PostgreSQL connection
   • Store results in database

5. AUTHENTICATION
   • Add Flask-Login
   • Protect endpoints with @login_required

6. NOTIFICATIONS
   • Add email/Slack alerts
   • Trigger on drift detection

7. YOLOX INTEGRATION
   • Replace SIFT with YOLOX features
   • Load YOLOX models
   • Extract embeddings from backbone
```

---

## 🚀 Deployment Architecture

### Local Development
```
User PC
  ├─ python ui_run.py
  ├─ Flask on :5000
  └─ Open http://localhost:5000
```

### Production (Docker)
```
Docker Image
  ├─ Base: python:3.10
  ├─ Install dependencies
  ├─ Copy application
  ├─ Expose port 5000
  └─ CMD: python ui_run.py

Container Instance
  ├─ Networking
  ├─ Volume mounts for data
  └─ Health checks
```

### Cloud Deployment
```
AWS / GCP / Azure
  ├─ App Service / App Engine
  ├─ Container Registry
  ├─ Load Balancer
  ├─ Cloud Storage (for uploads)
  ├─ Monitoring & Logging
  └─ Auto-scaling
```

---

## 📊 Scalability Considerations

```
CURRENT LIMITS
  ├─ Max images: 1,000 per dataset
  ├─ Max file size: 500MB total
  ├─ Processing time: 1-2 minutes
  └─ Single server

SCALING OPTIONS
  ├─ Batch processing system
  ├─ Distributed computing
  ├─ Database for persistence
  ├─ Message queue (Celery)
  ├─ Caching layer (Redis)
  └─ Microservices architecture
```

---

## 🎯 System Diagram Summary

```
USER INTERFACE LAYER
    ↓
FRONTEND (HTML/CSS/JS)
    ↓ (HTTP/REST)
API GATEWAY (Flask Routes)
    ↓
BUSINESS LOGIC LAYER
    ├─ Image Processing (SIFT)
    ├─ Drift Detection (Cosine + LOF)
    ├─ Visualization (PCA)
    └─ Analytics (Statistics)
    ↓
DATA ACCESS LAYER
    ├─ File System
    ├─ Memory Cache
    └─ Temporary Storage
```

---

**Architecture Version**: 1.0  
**Last Updated**: 2026-05-22  
**Status**: Production Ready ✅
