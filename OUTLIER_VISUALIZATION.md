# 🔴 3D Visualization Update - Outliers in Red

## New Feature: Outlier Highlighting in 3D Visualization

Your dashboard now shows **anomalies/outliers in RED** directly on the 3D embedding visualization!

### What Changed

#### ✅ Backend (backend.py)
- Modified `/api/run-drift` endpoint to include outlier labels
- Added `ref_labels` and `prod_labels` to visualization data
- Labels indicate whether each point is normal (1) or outlier (-1)

#### ✅ Frontend (UI/app.js)
- Completely rewrote `loadVisualization()` function
- Now separates points into 4 categories:
  1. **Reference (Normal)** - Blue circles
  2. **Reference (Outliers)** - Red diamonds
  3. **Production (Normal)** - Purple circles
  4. **Production (Outliers)** - Red diamonds

#### ✅ HTML (UI/index.html)
- Updated legend to show all 4 categories
- Added diamond icons for outliers
- Clear visual separation of anomalies

### Visual Features

**Normal Points**:
- Size: 3px
- Reference: Blue (#3b82f6)
- Production: Purple (#8b5cf6)
- Opacity: 0.7

**Outlier Points**:
- Size: 5px (larger, easier to see)
- Color: Red (#ef4444)
- Symbol: Diamond (different from circles)
- Opacity: 0.9 (more visible)

### How to Use

1. Upload reference and production images
2. Click **Analysis** tab → "START ANALYSIS"
3. Click **3D Viz** tab
4. **Red diamonds** = Anomalies detected
5. **Blue circles** = Reference normal data
6. **Purple circles** = Production normal data

### Interactive Features

- **Hover**: See exact coordinates and category
- **Rotate**: Click and drag to rotate 3D view
- **Zoom**: Scroll to zoom in/out
- **Pan**: Right-click and drag to pan
- **Legend**: Click legend items to show/hide categories

### Example Interpretation

```
Looking at 3D Viz:

✅ Good: Most production points cluster with reference
         Few red diamonds (outliers)

⚠️ Warning: Red diamonds scattered among production data
            Indicates drift or data quality issues

🚨 Alert: Majority of production in red
          Possible significant drift detected
```

### Performance

- Works with up to 100 points per dataset (default)
- Smooth 60fps rendering on most machines
- Interactive legend for filtering
- Real-time updates during rotation/zoom

### Files Modified

1. **backend.py** - Added outlier labels to response
2. **UI/app.js** - Enhanced visualization with 4 trace types
3. **UI/index.html** - Updated legend with new categories

### Browser Support

✅ All modern browsers:
- Chrome 90+
- Firefox 88+
- Edge 90+
- Safari 14+

### Tips

**To spot anomalies quickly:**
1. Focus on red diamond shapes
2. Use legend to toggle categories
3. Rotate view to see 3D patterns
4. Zoom in on clusters of red points

**To understand distribution:**
1. Hide outliers (click legend) to see normal distribution
2. Compare reference vs production positioning
3. Use hyperparameter tuning if too many false positives

### API Response

Now includes outlier information:

```json
{
  "visualization": {
    "ref_3d": [[x, y, z], ...],
    "prod_3d": [[x, y, z], ...],
    "ref_labels": [-1, 1, 1, -1, ...],  // NEW: -1=outlier, 1=normal
    "prod_labels": [1, 1, -1, ...],      // NEW: -1=outlier, 1=normal
    "pca_variance": [0.5, 0.3, 0.2]
  }
}
```

### Legend Reference

| Symbol | Color | Meaning |
|--------|-------|---------|
| 🔵 Circle | Blue | Reference normal data |
| 🔵 Circle | Purple | Production normal data |
| 🔷 Diamond | Red | Anomaly/Outlier detected |

---

**Ready to visualize anomalies! 🎉**

Run analysis and check the 3D Viz tab to see outliers highlighted in red.
