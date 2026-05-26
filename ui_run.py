from backend import app

if __name__ == "__main__":
    print("🚀 Professional YOLOX Drift Dashboard Running")
    print("👉 http://127.0.0.1:5000")
    app.run(port=5000, debug=True, threaded=True)