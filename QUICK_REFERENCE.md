# 🎯 Quick Reference - YOLOX Drift Dashboard v2.0

## 🚀 Start Here

### 1. Start the Server
```bash
python ui_run.py
```
Expected output:
```
🚀 Professional YOLOX Drift Dashboard Running
👉 http://127.0.0.1:5000
```

### 2. Open Dashboard
```
http://localhost:5000
```

## 📋 Main Workflows

### Workflow 1: Upload & Analyze (Single Images)
1. Click **Upload** tab
2. Make sure "Single Images" is selected
3. Drag & drop images or click to browse
   - **Reference Dataset**: Upload baseline images
   - **Production Dataset**: Upload current data
4. Click "Upload Reference" / "Upload Production"
5. Go to **Analysis** tab
6. Click "START ANALYSIS"
7. View results in tabs:
   - **Dashboard**: KPI cards showing metrics
   - **Visualization**: 3D embedding plot
   - **Insights**: Drifted images list

### Workflow 2: Upload & Analyze (Entire Folder)
1. Click **Upload** tab
2. Select "Entire Folder" radio button
3. Click drop zone and select a folder
4. Browser will upload all images in folder
5. Follow same steps as Workflow 1

### Workflow 3: Statistical Analysis
1. Upload datasets (single or folder)
2. Run analysis first (to generate statistics)
3. Go to **Statistics** tab
4. Click "Calculate Statistics"
5. View results:
   - **Reference Stats**: Mean, Std Dev, Min, Max, Count
   - **Production Stats**: Same for comparison
   - **Binomial Chart**: PMF (bar) + CDF (line)

### Workflow 4: Hyperparameter Tuning
1. Go to **Hyperparameters** tab
2. Adjust sliders:
   - **Drift Threshold**: Higher = fewer false alarms (0-1)
   - **LOF n_neighbors**: Neighbors for outlier detection (5-50)
   - **LOF Contamination**: Expected outlier % (0-50%)
   - **PCA Components**: 3D viz dimensions (2-10)
   - **Binomial n**: Distribution trials (10-500)
   - **Binomial p**: Success probability (0-1)
3. Click "Save Hyperparameters"
4. Go to **Analysis** tab
5. Click "START ANALYSIS" to apply new settings
6. Compare results

## 📊 Key Metrics Explained

| Metric | Range | Meaning |
|--------|-------|---------|
| **Drift Score** | 0-1 | Cosine distance between data centroids. Higher = more drift |
| **Threshold** | 0-1 | If Drift Score > Threshold, drift is detected |
| **Outliers** | Count | Number of anomalous samples detected by LOF |
| **Data Quality** | 0-100% | % of samples that are NOT outliers |
| **Binomial p** | 0-1 | Expected proportion of anomalies |

## 🎛️ Parameter Guide

### Drift Threshold
- **Lower (0.1-0.2)**: Sensitive, catches small drift
- **Default (0.3)**: Balanced
- **Higher (0.5-0.7)**: Conservative, fewer false alerts
- **Use case**: Increase if too many false positives

### LOF n_neighbors
- **Smaller (5-10)**: More sensitive to local variations
- **Default (20)**: Balanced
- **Larger (40-50)**: Smoother, less sensitive
- **Use case**: Increase if catching too much noise

### LOF Contamination
- **Lower (0.05)**: Assume mostly good data
- **Default (0.1)**: 10% outliers expected
- **Higher (0.3)**: Expect more anomalies
- **Use case**: Adjust based on data characteristics

### Binomial n_trials
- **Small (10-50)**: Quick analysis, lower resolution
- **Default (100)**: Balanced
- **Large (300-500)**: Detailed analysis, slower
- **Use case**: Match expected sample counts

### Binomial p_success
- **0.05-0.1**: Few anomalies expected
- **0.5**: Equal chance of normal/anomaly
- **Usually matches LOF contamination**

## 🎨 UI Elements

### Sidebar Navigation
- 📊 **Dashboard**: KPI overview
- ☁️ **Upload**: Upload data (single or folder)
- 🧪 **Analysis**: Run drift detection
- 📈 **Statistics**: View statistical analysis
- 🎚️ **Hyperparameters**: Tune model parameters
- 🎲 **3D Viz**: Interactive 3D visualization
- 💡 **Insights**: Detailed insights & interpretation

### Dashboard Cards
- **Reference**: Count of reference images
- **Production**: Count of production images
- **Drift Score**: Overall drift metric
- **Outliers**: Total anomalous samples

### Status Badge (Top Right)
- 🟢 **Ready**: System idle, ready for input
- 🟡 **Uploading/Analyzing**: Operation in progress
- 🔴 **Error**: Something went wrong

## 📁 Upload Modes

### Single Images Mode
- Select multiple individual files
- Good for: Comparing specific samples
- Browser: All modern browsers
- Limit: Manual file selection

### Entire Folder Mode
- Select a folder, all images included
- Good for: Batch processing
- Browser: Chrome, Firefox, Edge (not Safari)
- Limit: Requires webkitdirectory support
- Fallback: Use single image mode on Safari

## 💾 Data Locations

```
C:\Users\AvantikArunBawne\Desktop\Avantik_Extracted\Avantik\Avantik_Tasks\
├── data/
│   ├── reference/        # Reference dataset images
│   └── production/       # Production dataset images
├── UI/
│   ├── index.html        # Main dashboard
│   ├── app.js            # JavaScript logic
│   ├── style.css         # Main styles
│   └── hyperparams-stats.css  # New hyperparameter styles
├── backend.py            # Flask server + analytics
└── ui_run.py            # Entry point
```

## ⚙️ API Reference

### Upload Data
```bash
POST /api/upload-reference
POST /api/upload-production
Form: files[] (multipart)
Response: {status, uploaded count, message}
```

### Run Analysis
```bash
POST /api/run-drift
Response: {
  drift_score, 
  drift_detected,
  reference: {count, outliers},
  production: {count, outliers},
  statistics: {...},
  visualization: {...}
}
```

### Get Statistics
```bash
GET /api/statistics
Response: {
  reference: {mean, std, min, max, count},
  production: {mean, std, min, max, count},
  binomial: {n, p, mean, std, pmf_x, pmf_y, cdf_x, cdf_y}
}
```

### Manage Hyperparameters
```bash
GET /api/hyperparams
Response: {drift_threshold, lof_n_neighbors, ...}

POST /api/hyperparams
Body: {drift_threshold: 0.35, ...}
Response: {status, hyperparams}
```

## 🔧 Troubleshooting

### Server won't start
```bash
# Check Python installation
python --version

# Verify venv is activated
# For Windows: venv\Scripts\activate

# Run directly
python -m flask --app backend run --port 5000
```

### Folder upload not working
- **Problem**: Browser doesn't support webkitdirectory
- **Solution**: Use single image mode instead
- **Browsers that work**: Chrome 40+, Firefox 50+, Edge 79+
- **Browsers that don't**: Safari, IE11

### Statistics not loading
- **Check**: Have you run analysis first?
- **Solution**: Upload data → Run Analysis → Load Statistics

### Changes not applying
- **Problem**: Hyperparameters saved but no effect
- **Solution**: After saving, run analysis again
- **Note**: Settings are in-memory, lost on restart

### Binomial chart looks weird
- **Problem**: Too many trials (n > 300) might be slow
- **Solution**: Reduce n_trials to 100-200

## 📞 Support Tips

1. **Check status badge** (top right):
   - Red = Error (check browser console)
   - Yellow = Still processing
   - Green = Ready for next action

2. **Open browser console** (F12):
   - Check for JavaScript errors
   - View network requests
   - See API responses

3. **Clear browser cache** (Ctrl+Shift+Del):
   - Sometimes old CSS/JS cached
   - Force refresh (Ctrl+F5)

4. **Check file formats**:
   - Only supports: .jpg, .png, .jpeg, .bmp
   - Other formats silently skipped
   - Max file size: 500 MB total

## 🎓 Best Practices

1. **Upload enough data**:
   - Reference: 50+ images minimum
   - Production: 20+ for meaningful comparison

2. **Tune parameters gradually**:
   - Change one parameter at a time
   - Run analysis after each change
   - Compare results

3. **Use appropriate thresholds**:
   - Start with defaults
   - Increase threshold if too many false positives
   - Decrease if missing real drift

4. **Monitor trends**:
   - Save results periodically
   - Track drift over time
   - Use 3D visualization to understand patterns

## 🚀 Performance Tips

- **Large datasets**: Use folder upload (faster)
- **Memory**: Close other apps
- **Network**: Run locally for best speed
- **Charts**: Reload if slow (F5)

---

**Last Updated**: Version 2.0 with Hyperparameter Tuning & Binomial Statistics
