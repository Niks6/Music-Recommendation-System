# 🧪 Testing Guide

## Pre-Flight Check

Run the system check script:

```bash
python run_check.py
```

This will verify all required files and dependencies are present.

## Testing Steps

### 1. Test Model Loading

```python
# test_model.py
from model import load_model, AudioEncoderCNN
import torch

# Test model creation
print("Testing model creation...")
model = AudioEncoderCNN(embedding_dim=256, n_mels=128)
print(f"✅ Model created with {sum(p.numel() for p in model.parameters()):,} parameters")

# Test forward pass
print("\nTesting forward pass...")
dummy_input = torch.randn(1, 1, 128, 1293)
with torch.no_grad():
    output = model(dummy_input)
print(f"✅ Output shape: {output.shape}")

# Test model loading (if model file exists)
try:
    print("\nTesting model loading...")
    loaded_model = load_model('best_model_fixed.pth', device='cpu')
    print("✅ Model loaded successfully")
except Exception as e:
    print(f"❌ Error loading model: {e}")
```

### 2. Test Audio Processing

```python
# test_audio.py
from utils import audio_to_spectrogram_image
import numpy as np

# Test with a sample audio file
audio_path = "path/to/your/test/audio.mp3"

print("Testing audio to spectrogram conversion...")
try:
    spectrogram = audio_to_spectrogram_image(audio_path, duration=30, n_mels=128)
    print(f"✅ Spectrogram shape: {spectrogram.shape}")
    print(f"✅ Spectrogram dtype: {spectrogram.dtype}")
    print(f"✅ Value range: [{spectrogram.min()}, {spectrogram.max()}]")
except Exception as e:
    print(f"❌ Error: {e}")
```

### 3. Test Embedding Extraction

```python
# test_embeddings.py
from model import load_model
from utils import extract_embedding

model = load_model('best_model_fixed.pth', device='cpu')
audio_path = "path/to/your/test/audio.mp3"

print("Testing embedding extraction...")
try:
    embedding = extract_embedding(model, audio_path, device='cpu')
    print(f"✅ Embedding shape: {embedding.shape}")
    print(f"✅ Embedding norm: {np.linalg.norm(embedding):.4f}")
    print(f"✅ Sample values: {embedding[:5]}")
except Exception as e:
    print(f"❌ Error: {e}")
```

### 4. Test Similarity Search

```python
# test_similarity.py
import pandas as pd
from utils import find_similar_songs
import numpy as np

# Load data
embeddings_df = pd.read_csv('embeddings.csv')
metadata_df = pd.read_csv('metadata.csv')

# Create a dummy embedding (in real test, use extract_embedding)
dummy_embedding = np.random.randn(256).astype(np.float32)

print("Testing similarity search...")
try:
    recommendations = find_similar_songs(
        dummy_embedding,
        embeddings_df,
        metadata_df,
        top_k=5
    )
    print(f"✅ Found {len(recommendations)} recommendations")
    for i, rec in enumerate(recommendations, 1):
        print(f"\n{i}. Song ID: {rec['song_id']}")
        print(f"   Similarity: {rec['similarity_score']:.4f}")
except Exception as e:
    print(f"❌ Error: {e}")
```

### 5. Test Backend API

Start the server:
```bash
python app.py
```

Then test the endpoints:

#### Health Check
```bash
curl http://localhost:5000/api/health
```

Expected response:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "embeddings_loaded": true,
  "metadata_loaded": true,
  "device": "cpu"
}
```

#### Stats
```bash
curl http://localhost:5000/api/stats
```

Expected response:
```json
{
  "total_songs": 7999,
  "embedding_dimension": 256,
  "device": "cpu",
  "allowed_formats": ["mp3", "wav", "ogg", "flac", "m4a", "aac"]
}
```

#### Upload (use a tool like Postman or curl)
```bash
curl -X POST -F "file=@/path/to/audio.mp3" http://localhost:5000/api/upload
```

### 6. Test Frontend

1. Open browser to http://localhost:5000
2. Check that the page loads correctly
3. Try drag-and-drop upload
4. Try click-to-browse upload
5. Upload a test audio file
6. Verify loading animation appears
7. Verify recommendations are displayed
8. Check similarity scores
9. Try "Try Another Song" button

## Expected Behavior

### Successful Upload Flow:
1. File selected → File info displayed
2. Click "Analyze" → Loading animation
3. Processing steps animate (3 steps)
4. Results displayed with 5 recommendations
5. Each recommendation shows:
   - Rank (#1-5)
   - Song name/stem
   - File details
   - Similarity percentage

### Error Handling:
- Invalid file type → Error message
- File too large → Error message
- Server error → Error message with retry button
- Network error → Connection error message

## Performance Benchmarks

### Expected Processing Times:
- Audio to spectrogram: 1-2 seconds
- CNN inference: 0.5-2 seconds (CPU), 0.1-0.5 seconds (GPU)
- Similarity search: 0.5-1 second (7999 songs)
- Total: 2-5 seconds

### Memory Usage:
- Model: ~50MB
- Embeddings: ~60MB
- Runtime: ~200-300MB

## Common Issues

### Issue: Model fails to load
**Solution**: Check that `best_model_fixed.pth` exists and is not corrupted

### Issue: Audio processing fails
**Solution**: Ensure ffmpeg is installed and in PATH

### Issue: Slow inference
**Solution**: 
- Use GPU if available
- Reduce spectrogram resolution
- Use shorter audio duration

### Issue: Port already in use
**Solution**: 
```bash
# Change port in app.py
app.run(debug=True, host='0.0.0.0', port=5001)
```

### Issue: CORS errors
**Solution**: Flask-CORS is already configured, but check browser console

## Integration Testing

### Full End-to-End Test:
```python
# test_e2e.py
import requests
import time

BASE_URL = "http://localhost:5000"

print("Starting end-to-end test...")

# 1. Check health
print("\n1. Health check...")
response = requests.get(f"{BASE_URL}/api/health")
assert response.status_code == 200
assert response.json()['status'] == 'healthy'
print("✅ Health check passed")

# 2. Get stats
print("\n2. Get stats...")
response = requests.get(f"{BASE_URL}/api/stats")
assert response.status_code == 200
stats = response.json()
print(f"✅ Database has {stats['total_songs']} songs")

# 3. Upload and analyze
print("\n3. Upload and analyze...")
audio_file = 'path/to/test/audio.mp3'
with open(audio_file, 'rb') as f:
    files = {'file': f}
    start_time = time.time()
    response = requests.post(f"{BASE_URL}/api/upload", files=files)
    elapsed = time.time() - start_time

assert response.status_code == 200
result = response.json()
assert result['success'] == True
assert len(result['recommendations']) == 5

print(f"✅ Got {len(result['recommendations'])} recommendations in {elapsed:.2f}s")
print("\nTop recommendation:")
print(f"   Song ID: {result['recommendations'][0]['song_id']}")
print(f"   Similarity: {result['recommendations'][0]['similarity_score']:.4f}")

print("\n✅ All tests passed!")
```

## Load Testing

For production deployment, test with multiple concurrent requests:

```python
# test_load.py
import requests
import concurrent.futures
import time

def upload_request():
    with open('test_audio.mp3', 'rb') as f:
        files = {'file': f}
        response = requests.post('http://localhost:5000/api/upload', files=files)
        return response.status_code == 200

# Test with 10 concurrent requests
print("Load testing with 10 concurrent requests...")
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
    start = time.time()
    futures = [executor.submit(upload_request) for _ in range(10)]
    results = [f.result() for f in futures]
    elapsed = time.time() - start

success_rate = sum(results) / len(results) * 100
print(f"Success rate: {success_rate}%")
print(f"Total time: {elapsed:.2f}s")
print(f"Avg time per request: {elapsed/len(results):.2f}s")
```

## Automated Testing Script

Run all tests:
```bash
python run_tests.py
```

This will execute all the test scripts above in sequence.
