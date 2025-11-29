# 🚀 Quick Start Guide

## Welcome!

This guide will help you get the Music Recommendation System up and running in **under 5 minutes**.

## Prerequisites

✅ **Python 3.8+** installed  
✅ **pip** package manager  
✅ **ffmpeg** (for audio processing)

### Installing ffmpeg

**Windows:**
1. Download from https://ffmpeg.org/download.html
2. Extract and add to PATH
3. Test: Open PowerShell and run `ffmpeg -version`

**Linux:**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

## Step-by-Step Setup

### Step 1: Navigate to Project Directory

Open a terminal/PowerShell and navigate to the project:

```bash
cd "c:\Users\lenovo\Desktop\ML lab\ml_project"
```

### Step 2: Install Dependencies

**Option A - Automatic (Windows):**
```bash
.\setup.bat
```

**Option B - Manual:**
```bash
pip install -r requirements.txt
```

This will install:
- Flask (web framework)
- PyTorch (deep learning)
- librosa (audio processing)
- pandas, numpy (data handling)
- opencv-python (image processing)
- And other dependencies...

### Step 3: Verify Installation

Run the system check:

```bash
python run_check.py
```

You should see:
```
✅ All required files found
✅ All required packages installed
✅ Upload directory ready
```

### Step 4: Start the Server

```bash
python app.py
```

You should see:
```
====================================================
Music Recommendation System - Backend Server
====================================================
Using device: cpu (or cuda)
Loading model...
Model loaded successfully!
Loading embeddings...
Loaded 7999 song embeddings
Loading metadata...
Loaded metadata for 7999 songs
System initialized successfully!

Starting Flask server...
Access the app at: http://localhost:5000
====================================================
```

### Step 5: Open Your Browser

Navigate to: **http://localhost:5000**

You should see the beautiful purple gradient UI!

### Step 6: Test with an Audio File

1. Click the upload area or drag-and-drop an audio file
2. Supported formats: MP3, WAV, OGG, FLAC, M4A, AAC
3. Click "Analyze & Get Recommendations"
4. Wait 3-5 seconds
5. See your top 5 similar songs!

## Troubleshooting

### ❌ "Module not found" error
**Solution:** Install dependencies again
```bash
pip install -r requirements.txt
```

### ❌ "Model file not found"
**Solution:** Ensure `best_model_fixed.pth` is in the project directory

### ❌ "Port 5000 already in use"
**Solution:** Stop other Flask apps or change port in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

### ❌ "ffmpeg not found"
**Solution:** Install ffmpeg and add to PATH (see prerequisites)

### ❌ Audio processing fails
**Solution:** 
- Check file is valid audio
- Try a different audio file
- Ensure ffmpeg is installed

### ❌ Slow processing
**Solution:**
- First run is always slower (model loading)
- Use GPU if available (automatic)
- Reduce audio duration in `config.py`

## What's Next?

### Test Different Songs
Try uploading different genres and see how the recommendations change!

### Explore the Code
- `app.py` - Backend API
- `model.py` - CNN architecture  
- `utils.py` - Audio processing
- `templates/index.html` - Frontend UI
- `static/style.css` - Styling
- `static/script.js` - Client logic

### Read the Documentation
- **README.md** - Full documentation
- **TESTING.md** - Testing guide
- **DEPLOYMENT.md** - Production deployment
- **PROJECT_SUMMARY.md** - Architecture overview

### Customize
Edit `config.py` to change:
- Number of recommendations (TOP_K)
- Audio duration
- File size limits
- And more...

## Common Questions

**Q: How long does processing take?**  
A: Usually 3-5 seconds on CPU, 1-2 seconds on GPU

**Q: What's the maximum file size?**  
A: 16MB by default (configurable in `config.py`)

**Q: Can I use this commercially?**  
A: Check licenses of dependencies; this is primarily educational

**Q: How accurate are the recommendations?**  
A: Depends on the training data; typically 60-95% similarity for good matches

**Q: Can I add more songs to the database?**  
A: Yes! Generate embeddings for new songs and add to `embeddings.csv`

**Q: Does it work offline?**  
A: Yes, once dependencies are installed. No internet required.

## System Requirements

### Minimum
- CPU: Any modern processor
- RAM: 2GB free
- Disk: 5GB free
- OS: Windows, Linux, or macOS

### Recommended
- CPU: Intel i5 or AMD Ryzen 5
- RAM: 4GB free
- Disk: 10GB free
- GPU: NVIDIA with CUDA support (optional)

## Performance Tips

1. **Use GPU:** Automatically detected if available
2. **Reduce duration:** Edit `AUDIO_DURATION` in config.py
3. **Clear uploads:** Delete old files in uploads/ directory
4. **Close other apps:** Free up memory

## Getting Help

If you encounter issues:

1. **Check logs:** Look at terminal output
2. **Verify files:** Run `python run_check.py`
3. **Test components:** See TESTING.md
4. **Check documentation:** README.md has detailed info

## Quick Commands Reference

```bash
# Install
pip install -r requirements.txt

# Check system
python run_check.py

# Start server
python app.py

# Test model
python model.py

# Test in new terminal (server must be running)
curl http://localhost:5000/api/health
```

## Success Indicators

✅ Server starts without errors  
✅ Browser loads the UI  
✅ Status indicator is green  
✅ File upload works  
✅ Recommendations appear  
✅ Similarity scores shown  

## Screenshot of Expected UI

```
┌─────────────────────────────────────────────────┐
│  🎵 Music Recommendation System                 │
│  Upload your music and discover similar songs   │
├─────────────────────────────────────────────────┤
│                                                 │
│        [Drag & Drop Area]                       │
│     Drop your music file here                   │
│         or click to browse                      │
│                                                 │
│  Supported: MP3, WAV, OGG, FLAC, M4A, AAC      │
│                                                 │
├─────────────────────────────────────────────────┤
│  System Status: ● Online                        │
└─────────────────────────────────────────────────┘
```

## Enjoy!

You're all set! Upload a song and discover similar music. 🎵🎶

---

**Need more help?** Check the other documentation files or examine the code.

**Found a bug?** Note it down and review the troubleshooting section.

**Want to contribute?** The code is well-documented and modular!
