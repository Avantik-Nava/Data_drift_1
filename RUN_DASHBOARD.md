# 🚀 Run Your Professional YOLOX Dashboard

## ✅ Fixed & Ready to Go!

The error has been fixed. Your server is now ready to start.

---

## 🎯 How to Run (3 Simple Steps)

### Step 1: Open Command Prompt/PowerShell

Navigate to the project folder:
```bash
cd "C:\Users\AvantikArunBawne\Desktop\Avantik_Extracted\Avantik\Avantik_Tasks"
```

### Step 2: Start the Server

Run this command:
```bash
python ui_run.py
```

You should see:
```
🚀 Professional YOLOX Drift Dashboard Running
👉 http://127.0.0.1:5000
```

### Step 3: Open in Browser

Open your web browser and go to:
```
http://localhost:5000
```

✅ **Your dashboard is live!**

---

## 📊 What You Should See

Once the server starts and you open the dashboard:

1. **Sidebar** on the left with navigation buttons
   - Dashboard (selected by default)
   - Upload Data
   - Drift Analysis
   - 3D Visualization
   - Insights

2. **Dashboard Tab** showing:
   - Reference Dataset count (0 initially)
   - Production Dataset count (0 initially)
   - Drift Score (-- initially)
   - Total Outliers (0 initially)

3. **Upload Data Tab** ready for:
   - Drag & drop reference images
   - Drag & drop production images

---

## 🎬 First Time Usage

### Quick Test Workflow

1. **Upload Test Images**
   - Go to **Upload Data** tab
   - Drag some test images into **Reference Dataset** area
   - Click **Upload Reference**
   - Drag more images into **Production Dataset** area
   - Click **Upload Production**

2. **Run Analysis**
   - Go to **Drift Analysis** tab
   - Click **START ANALYSIS**
   - Wait 1-2 minutes for results

3. **View Results**
   - Check **Dashboard** tab for metrics
   - View **3D Visualization** for interactive chart
   - Read **Insights** tab for interpretation

---

## ⚙️ If Server Won't Start

### Issue: Port 5000 Already in Use

```bash
# Find what's using port 5000
netstat -ano | findstr :5000

# Kill the process (replace <PID> with the number)
taskkill /PID <PID> /F

# Then try again
python ui_run.py
```

### Issue: Module Not Found

```bash
# Reinstall all dependencies
pip install -r requirements-ui.txt --force-reinstall

# Or install manually
pip install flask numpy scipy scikit-learn opencv-python pillow
```

### Issue: Permission Denied

- Make sure you're in the correct directory
- Try running Command Prompt as Administrator

---

## 🖥️ Server Status

Once running, you'll see:
```
 * Serving Flask app 'backend'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

✅ Server is ready for requests

---

## 🛑 Stopping the Server

Press `Ctrl + C` in the terminal:
```
^C
```

Then press `Y` to confirm stopping.

---

## 🔄 Restarting the Server

1. Stop it: `Ctrl + C`
2. Start it: `python ui_run.py`
3. Refresh browser: `F5` or `Ctrl + R`

---

## 📊 Common Tasks Once Running

### Upload Images
1. Go to **Upload Data** tab
2. Drag images into the drop zones
3. Click upload buttons

### Run Drift Detection
1. Go to **Drift Analysis** tab
2. Click **"START ANALYSIS"**
3. Wait for results

### View 3D Chart
1. Go to **3D Visualization** tab
2. Rotate the chart with mouse
3. Zoom with scroll wheel

### Clear All Data
1. Click **Clear Data** button (bottom of sidebar)
2. Confirm when asked

---

## ✅ Verification Checklist

- [ ] Command prompt open in correct directory
- [ ] All dependencies installed (`pip install -r requirements-ui.txt`)
- [ ] Server started with `python ui_run.py`
- [ ] See "Running on http://127.0.0.1:5000" message
- [ ] Browser opened to `http://localhost:5000`
- [ ] Dashboard loaded successfully
- [ ] Can see 5 tabs in sidebar

✅ If all checked, you're good to go!

---

## 📚 Next Steps

1. **Test it out** - Upload some images and run analysis
2. **Read the guide** - Open START_HERE.md
3. **Customize** - Adjust threshold, colors, etc.
4. **Deploy** - Set up on a server

---

## 💡 Tips

- **First run?** Start with 20-50 images per dataset
- **Faster analysis?** Use fewer images
- **Better results?** Use consistent image sizes
- **Multiple uploads?** Data accumulates (use Clear to reset)

---

## 🎉 You're All Set!

Your professional YOLOX drift dashboard is ready to use.

**Start it now:**
```bash
python ui_run.py
```

**Open it:**
```
http://localhost:5000
```

**Enjoy!** 🚀

---

**Status**: ✅ Ready to Use  
**Version**: 1.0 Professional  
**Last Updated**: 2026-05-22
