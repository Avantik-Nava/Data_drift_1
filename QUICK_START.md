# ⚡ Quick Start Guide - YOLOX Drift Dashboard

## 🎯 Get Running in 3 Steps

### Step 1: Install Dependencies (1 minute)
```bash
pip install flask numpy scipy scikit-learn opencv-python pillow
```

### Step 2: Start Server (10 seconds)
```bash
python ui_run.py
```

You should see:
```
🚀 Professional YOLOX Drift Dashboard Running
👉 http://127.0.0.1:5000
```

### Step 3: Open Dashboard (10 seconds)
Open your browser:
```
http://localhost:5000
```

✅ **You're Live!**

---

## 🖼️ Using the Dashboard

### Upload Test Data
1. Click **Upload Data** tab
2. Drag & drop images into both sections:
   - **Reference** - Baseline images (e.g., 50 images)
   - **Production** - Current images (e.g., 50 images)
3. Click **Upload Reference** and **Upload Production**

### Run Analysis
1. Click **Drift Analysis** tab
2. Click **START ANALYSIS** button
3. Wait 1-2 minutes for results

### View Results
- **Dashboard** - See drift score & metrics
- **3D Visualization** - Interactive 3D chart
- **Insights** - Data quality & variance

---

## 🎨 Dashboard Tabs

| Tab | Purpose | Action |
|-----|---------|--------|
| Dashboard | Overview metrics | View at a glance |
| Upload Data | Upload images | Drag & drop files |
| Drift Analysis | Run analysis | Click analyze |
| 3D Visualization | See embeddings | Rotate & zoom |
| Insights | Learn results | Read guide |

---

## 📊 Understanding Results

**Drift Score:**
- `< 0.30` ✅ No drift
- `≥ 0.30` 🚨 Drift detected

**Data Quality:**
- `> 90%` Excellent
- `70-90%` Good
- `< 70%` Poor

---

## 🔧 Configuration

### Change Port
Edit `ui_run.py`:
```python
app.run(port=8000)  # Changed from 5000
```

### Use Different Data Folder
Edit `backend.py`:
```python
REF_DIR = "/custom/reference"
PROD_DIR = "/custom/production"
```

---

## 🐛 Troubleshooting

### Port in use?
```bash
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

### Module not found?
```bash
pip install -r requirements-ui.txt --force-reinstall
```

### Images not processing?
- Check file format (.jpg, .png, .jpeg, .bmp)
- Verify file permissions
- Check console for errors (F12 in browser)

---

## 📈 What Happens Behind Scenes

1. **Upload** → Images saved to disk
2. **Extract** → SIFT features (512-dim vectors)
3. **Analyze** → Compare distributions
4. **Detect** → Centroid drift + outliers
5. **Visualize** → PCA reduction to 3D
6. **Display** → Results on dashboard

---

## 💡 Tips

✅ Use 50-100 images per dataset for fastest results  
✅ Use consistent image sizes  
✅ Always upload reference first  
✅ Run analysis regularly  
✅ Monitor drift trends  

---

## 🚀 Next Steps

1. **Learn**: Read `INSTALLATION_GUIDE.md`
2. **Customize**: Adjust drift threshold, colors, etc.
3. **Deploy**: Use Docker or cloud platform
4. **Integrate**: Add YOLOX models for better accuracy

---

## ✨ Features

✅ Drag & drop uploads  
✅ Real image processing  
✅ 3D visualization  
✅ Drift detection  
✅ Outlier analysis  
✅ Data quality scoring  
✅ Professional UI  
✅ Real-time updates  

---

**Status**: Ready to Use 🎉

Need help? Check INSTALLATION_GUIDE.md or README.md
