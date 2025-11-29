# 🎵 Music Recommendation System

A web-based music recommendation system that uses deep learning to find similar songs. The system converts audio files into mel-spectrograms, extracts embeddings using a trained CNN model, and recommends the top 5 most similar songs using cosine similarity.

## 🌟 Features

- **Audio Upload**: Support for multiple audio formats (MP3, WAV, OGG, FLAC, M4A, AAC)
- **Spectrogram Conversion**: Automatic conversion of audio to mel-spectrogram images
- **Deep Learning**: CNN-based feature extraction for audio embeddings
- **Similarity Matching**: Cosine similarity-based song recommendations
- **Modern UI**: Beautiful, responsive web interface with drag-and-drop support
- **Real-time Processing**: Fast inference and recommendations

## 📋 Requirements

- Python 3.8 or higher
- CUDA-capable GPU (optional, for faster inference)
- ffmpeg (for audio processing)

## 🚀 Installation

### 1. Clone or navigate to the project directory

```bash
cd "c:\Users\lenovo\Desktop\ML lab\ml_project"
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Install ffmpeg (if not already installed)

**Windows:**
- Download from https://ffmpeg.org/download.html
- Add to PATH environment variable

**Linux:**
```bash
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

## 📁 Project Structure

```
ml_project/
│
├── app.py                          # Flask backend server
├── model.py                        # CNN model architecture
├── utils.py                        # Audio processing utilities
├── audio_to_spectogram_mel.py      # Spectrogram conversion script
│
├── best_model_fixed.pth            # Trained CNN model weights
├── embeddings.csv                  # Pre-computed song embeddings
├── metadata.csv                    # Song metadata
│
├── templates/
│   └── index.html                  # Frontend HTML
│
├── static/
│   ├── style.css                   # Styling
│   └── script.js                   # Frontend JavaScript
│
├── uploads/                        # Temporary upload directory
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

## 🎯 Usage

### 1. Start the server

```bash
python app.py
```

The server will start on http://localhost:5000

### 2. Open your browser

Navigate to http://localhost:5000

### 3. Upload a song

- Click the upload area or drag and drop an audio file
- Supported formats: MP3, WAV, OGG, FLAC, M4A, AAC
- Maximum file size: 16MB

### 4. Get recommendations

- Click "Analyze & Get Recommendations"
- Wait for processing (usually 5-10 seconds)
- View your top 5 similar songs with similarity scores

## 🔧 API Endpoints

### Health Check
```
GET /api/health
```
Returns system status and model loading state.

### Upload and Analyze
```
POST /api/upload
Content-Type: multipart/form-data
Body: file (audio file)
```
Returns top 5 song recommendations with similarity scores.

### System Statistics
```
GET /api/stats
```
Returns database statistics and system information.

## 🧠 How It Works

1. **Audio Upload**: User uploads an audio file through the web interface

2. **Spectrogram Conversion**: 
   - Audio is loaded and resampled to 22050 Hz
   - Converted to mel-spectrogram using librosa
   - Spectrogram is normalized and saved as an image

3. **Feature Extraction**:
   - Spectrogram image is fed into the trained CNN model
   - Model extracts a 256-dimensional embedding vector
   - Embedding is L2-normalized

4. **Similarity Search**:
   - Input embedding is compared with pre-computed embeddings
   - Cosine similarity is calculated for each song in the database
   - Songs are ranked by similarity score

5. **Recommendations**:
   - Top 5 most similar songs are returned
   - Results include song metadata and similarity percentages

## 🎨 Model Architecture

The CNN model consists of:
- 4 convolutional blocks (64, 128, 256, 512 filters)
- Batch normalization and dropout layers
- Global average pooling
- 2-layer projection head
- 256-dimensional embedding output

## 📊 Dataset

The system uses a pre-computed database of 7,999 songs with:
- 256-dimensional embeddings
- Metadata (filename, dataset, stem)
- Support for augmented spectrograms

## 🛠️ Customization

### Change embedding dimension
Edit `model.py` and `utils.py` to modify the `embedding_dim` parameter.

### Adjust spectrogram parameters
Modify `utils.py` `audio_to_spectrogram_image()` function:
- `duration`: Audio length to process (default: 30s)
- `n_mels`: Number of mel bands (default: 128)
- `n_fft`: FFT window size (default: 2048)
- `hop_length`: Hop length for STFT (default: 512)

### Change number of recommendations
Modify `app.py` in the `/api/upload` endpoint:
```python
recommendations = find_similar_songs(
    embedding, 
    embeddings_df, 
    metadata_df, 
    top_k=10  # Change this value
)
```

## 🐛 Troubleshooting

### Model file not found
Ensure `best_model_fixed.pth` is in the project directory.

### Embeddings/Metadata not found
Ensure `embeddings.csv` and `metadata.csv` are in the project directory.

### ffmpeg not found
Install ffmpeg and add it to your system PATH.

### CUDA out of memory
The system will automatically fall back to CPU if GPU memory is insufficient.

### File upload fails
Check that:
- File format is supported
- File size is under 16MB
- Server has write permissions for the uploads directory

## 📝 License

This project is for educational purposes.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## 📧 Support

For questions or issues, please create an issue in the project repository.

## 🎉 Acknowledgments

- librosa for audio processing
- PyTorch for deep learning
- Flask for web framework
- OpenCV for image processing
