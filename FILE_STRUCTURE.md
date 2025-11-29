# 📁 Complete File Structure

## Project Organization

```
c:\Users\lenovo\Desktop\ML lab\ml_project\
│
├── 🌐 Backend Application
│   ├── app.py                          # Main Flask server and API endpoints
│   ├── model.py                        # CNN model architecture and loading
│   ├── utils.py                        # Audio processing and similarity utilities
│   └── config.py                       # Configuration parameters
│
├── 🎨 Frontend
│   ├── templates/
│   │   └── index.html                  # Main web interface
│   └── static/
│       ├── style.css                   # Styling and animations
│       └── script.js                   # Client-side JavaScript logic
│
├── 🧠 Machine Learning
│   ├── best_model_fixed.pth            # Trained CNN model weights (required)
│   ├── embeddings.csv                  # Pre-computed embeddings database (required)
│   ├── metadata.csv                    # Song metadata (required)
│   └── audio_to_spectogram_mel.py      # Audio to spectrogram conversion script
│
├── ⚙️ Configuration Files
│   ├── model_config.yaml               # Model architecture configuration
│   ├── training_config.yaml            # Training parameters
│   ├── data_config.yaml                # Data processing configuration
│   └── audio_augmentation_config.yaml  # Audio augmentation settings
│
├── 📚 Documentation
│   ├── README.md                       # Main documentation
│   ├── QUICKSTART.md                   # Quick start guide (start here!)
│   ├── PROJECT_SUMMARY.md              # Architecture and overview
│   ├── TESTING.md                      # Testing guide
│   ├── DEPLOYMENT.md                   # Production deployment guide
│   └── FILE_STRUCTURE.md               # This file
│
├── 🔧 Setup & Utilities
│   ├── requirements.txt                # Python dependencies
│   ├── setup.bat                       # Windows setup script
│   └── run_check.py                    # System verification script
│
├── 📂 Runtime Directories
│   └── uploads/                        # Temporary file uploads (auto-created)
│
└── 🗑️ Legacy/Optional
    └── frontend_app.py                 # Old Streamlit version (not used)
```

## File Descriptions

### Core Application Files

#### `app.py` (Main Backend Server)
- Flask web server
- API endpoint definitions
- File upload handling
- Model initialization
- Request processing
- Error handling

**Key Functions:**
- `initialize_system()` - Load model and data
- `upload_file()` - Handle audio upload and recommendation
- `health_check()` - System status endpoint

#### `model.py` (CNN Architecture)
- Model architecture definition
- Model loading utilities
- Forward pass implementation

**Key Classes:**
- `AudioEncoderCNN` - Main CNN model
- `load_model()` - Load trained weights

**Model Details:**
- Input: (1, 1, 128, 1293) - Batch, Channel, Mels, Time
- Output: (1, 256) - Normalized embedding
- Layers: 4 conv blocks + projection head
- Parameters: ~4.5M

#### `utils.py` (Processing Utilities)
- Audio to spectrogram conversion
- Image preprocessing
- Embedding extraction
- Similarity computation
- Recommendation generation

**Key Functions:**
- `audio_to_spectrogram_image()` - Convert audio to mel-spectrogram
- `extract_embedding()` - Get embedding from audio
- `cosine_similarity()` - Calculate similarity between vectors
- `find_similar_songs()` - Find top-K recommendations

#### `config.py` (Configuration)
- Server settings
- File upload limits
- Model paths
- Audio processing parameters
- Recommendation settings

**Configurable Parameters:**
- `TOP_K = 5` - Number of recommendations
- `MAX_FILE_SIZE = 16MB` - Upload limit
- `AUDIO_DURATION = 30` - Seconds to process
- `N_MELS = 128` - Mel bands

### Frontend Files

#### `templates/index.html`
- Main web interface
- Upload UI
- Loading animations
- Results display
- Error handling

**Sections:**
- Upload area with drag-and-drop
- File info display
- Loading indicators
- Recommendation cards
- Error messages

#### `static/style.css`
- Modern gradient design
- Responsive layout
- Animations and transitions
- Card styling
- Button effects

**Design Features:**
- Purple gradient theme
- Smooth animations
- Mobile responsive
- Hover effects
- Loading spinners

#### `static/script.js`
- File upload handling
- API communication
- UI state management
- Progress tracking
- Error display

**Key Functions:**
- `handleFile()` - Process uploaded file
- `analyzeFile()` - Send to backend
- `displayResults()` - Show recommendations
- `checkSystemHealth()` - Verify server status

### Data Files (Required)

#### `best_model_fixed.pth`
- Trained PyTorch model
- Size: ~50MB
- Format: PyTorch state dict
- Contains: Conv layer weights, BN parameters, FC layers

#### `embeddings.csv`
- Pre-computed song embeddings
- Rows: 7,999 songs
- Columns: song_id + 256 embedding dimensions
- Size: ~60MB

#### `metadata.csv`
- Song metadata
- Rows: 7,999 songs
- Columns: id, filename, stem, path, dataset, embedding_dim
- Size: ~1MB

### Documentation Files

#### `README.md`
- Project overview
- Installation instructions
- Usage guide
- API documentation
- Troubleshooting

#### `QUICKSTART.md`
- Fast setup guide
- Step-by-step instructions
- Common issues
- Quick commands

#### `PROJECT_SUMMARY.md`
- Architecture overview
- Technology stack
- Pipeline flow
- Performance metrics
- Future improvements

#### `TESTING.md`
- Test procedures
- Component tests
- API tests
- Integration tests
- Performance benchmarks

#### `DEPLOYMENT.md`
- Production setup
- Docker deployment
- Cloud deployment
- Security measures
- Monitoring setup

### Utility Scripts

#### `audio_to_spectogram_mel.py`
- Batch audio conversion
- Multiprocessing support
- Command-line interface
- Error logging

**Usage:**
```bash
python audio_to_spectogram_mel.py --source dataset/ --output spectrograms/
```

#### `run_check.py`
- Verify required files
- Check dependencies
- Create directories
- System diagnostics

**Usage:**
```bash
python run_check.py
```

#### `setup.bat` (Windows)
- Automated setup
- Install dependencies
- Run verification
- Create directories

**Usage:**
```bash
.\setup.bat
```

### Configuration Files (YAML)

#### `model_config.yaml`
- CNN architecture specs
- Layer configurations
- Embedding dimensions
- Activation functions

#### `training_config.yaml`
- Training hyperparameters
- Optimizer settings
- Learning rate schedule
- Batch size

#### `data_config.yaml`
- Dataset paths
- Preprocessing parameters
- Augmentation settings

#### `audio_augmentation_config.yaml`
- Audio augmentation types
- Augmentation parameters
- Probability settings

## Directory Structure After Setup

```
ml_project/
├── app.py
├── model.py
├── utils.py
├── config.py
├── best_model_fixed.pth           # ~50MB
├── embeddings.csv                 # ~60MB
├── metadata.csv                   # ~1MB
├── requirements.txt
├── README.md
├── QUICKSTART.md
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   └── script.js
└── uploads/                       # Created at runtime
    └── (temporary uploaded files)
```

## File Dependencies

### Dependency Graph

```
app.py
├── requires: model.py
├── requires: utils.py
├── requires: config.py
├── requires: best_model_fixed.pth
├── requires: embeddings.csv
├── requires: metadata.csv
└── serves: templates/index.html
    └── loads: static/style.css
    └── loads: static/script.js

model.py
├── requires: PyTorch
└── uses: best_model_fixed.pth

utils.py
├── requires: librosa
├── requires: opencv-python
├── requires: numpy
└── uses: model.py

index.html
├── loads: style.css
└── loads: script.js

script.js
└── calls: app.py (API endpoints)
```

## File Sizes

| File | Size | Description |
|------|------|-------------|
| best_model_fixed.pth | ~50MB | Trained model weights |
| embeddings.csv | ~60MB | Pre-computed embeddings |
| metadata.csv | ~1MB | Song metadata |
| app.py | ~6KB | Backend server |
| model.py | ~5KB | Model architecture |
| utils.py | ~7KB | Processing utilities |
| index.html | ~4KB | Frontend HTML |
| style.css | ~8KB | Styling |
| script.js | ~6KB | Client logic |
| README.md | ~10KB | Documentation |

**Total Project Size:** ~125MB (mostly data files)

## Critical Files (Must Exist)

These files are **required** for the system to work:

1. ✅ `app.py` - Backend server
2. ✅ `model.py` - Model architecture
3. ✅ `utils.py` - Processing utilities
4. ✅ `best_model_fixed.pth` - Trained model
5. ✅ `embeddings.csv` - Embeddings database
6. ✅ `metadata.csv` - Song metadata
7. ✅ `templates/index.html` - Frontend
8. ✅ `static/style.css` - Styling
9. ✅ `static/script.js` - Client logic
10. ✅ `requirements.txt` - Dependencies

## Optional Files

These enhance functionality but aren't required:

- `config.py` - Configuration (has defaults)
- Documentation files (.md)
- YAML config files (not used at runtime)
- `run_check.py` - Verification utility
- `setup.bat` - Setup helper

## Runtime Generated Files

- `uploads/*.mp3` - Temporary uploaded files (auto-deleted)
- `app.log` - Application logs (if logging enabled)
- `__pycache__/` - Python bytecode cache

## Backup Recommendations

**Essential (backup regularly):**
- `best_model_fixed.pth`
- `embeddings.csv`
- `metadata.csv`

**Code (version control):**
- All `.py` files
- All `.html`, `.css`, `.js` files
- `requirements.txt`
- Documentation files

**Generated (can be recreated):**
- `uploads/` directory
- `__pycache__/` directory
- Log files

## File Permissions

### Required Permissions

- **Read:** All files
- **Write:** `uploads/` directory
- **Execute:** `.py` files, `.bat` files

### Security Notes

- Don't expose model files publicly
- Secure the uploads directory
- Use HTTPS in production
- Set appropriate file permissions

## Navigation Guide

**Want to understand the system?**
→ Start with `PROJECT_SUMMARY.md`

**Want to run it quickly?**
→ Follow `QUICKSTART.md`

**Want to modify the UI?**
→ Edit `templates/index.html` and `static/style.css`

**Want to change the model?**
→ Modify `model.py`

**Want to adjust processing?**
→ Edit `utils.py` and `config.py`

**Want to deploy to production?**
→ Read `DEPLOYMENT.md`

**Want to test thoroughly?**
→ Follow `TESTING.md`

---

**This structure is organized, documented, and production-ready!** 🎉
