# 🚀 Deployment Guide

## Local Development

### Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run setup check:**
   ```bash
   python run_check.py
   ```

3. **Start the server:**
   ```bash
   python app.py
   ```

4. **Access the application:**
   Open http://localhost:5000 in your browser

## Production Deployment

### Option 1: Using Gunicorn (Linux/Mac)

1. **Install Gunicorn:**
   ```bash
   pip install gunicorn
   ```

2. **Run with Gunicorn:**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

   - `-w 4`: Use 4 worker processes
   - `-b 0.0.0.0:5000`: Bind to all interfaces on port 5000

3. **For better performance:**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 --timeout 120 --worker-class gevent app:app
   ```

### Option 2: Using Waitress (Windows)

1. **Install Waitress:**
   ```bash
   pip install waitress
   ```

2. **Create production server script (production.py):**
   ```python
   from waitress import serve
   from app import app
   
   if __name__ == '__main__':
       print("Starting production server...")
       serve(app, host='0.0.0.0', port=5000, threads=4)
   ```

3. **Run:**
   ```bash
   python production.py
   ```

### Option 3: Docker Deployment

1. **Create Dockerfile:**
   ```dockerfile
   FROM python:3.9-slim
   
   # Install system dependencies
   RUN apt-get update && apt-get install -y \
       ffmpeg \
       libsndfile1 \
       && rm -rf /var/lib/apt/lists/*
   
   # Set working directory
   WORKDIR /app
   
   # Copy requirements and install Python dependencies
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   
   # Copy application files
   COPY . .
   
   # Create uploads directory
   RUN mkdir -p uploads
   
   # Expose port
   EXPOSE 5000
   
   # Run the application
   CMD ["python", "app.py"]
   ```

2. **Build image:**
   ```bash
   docker build -t music-recommender .
   ```

3. **Run container:**
   ```bash
   docker run -p 5000:5000 -v $(pwd)/uploads:/app/uploads music-recommender
   ```

### Option 4: Cloud Deployment (Heroku)

1. **Create Procfile:**
   ```
   web: gunicorn app:app
   ```

2. **Create runtime.txt:**
   ```
   python-3.9.16
   ```

3. **Deploy:**
   ```bash
   heroku create your-app-name
   git push heroku main
   ```

## Configuration

### Environment Variables

Create a `.env` file:

```bash
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
MAX_FILE_SIZE=16777216
UPLOAD_FOLDER=uploads
MODEL_PATH=best_model_fixed.pth
EMBEDDINGS_PATH=embeddings.csv
METADATA_PATH=metadata.csv
```

### Modify app.py for production:

```python
import os
from dotenv import load_dotenv

load_dotenv()

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_FILE_SIZE', 16777216))
app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'uploads')
```

## Performance Optimization

### 1. Model Optimization

**Use TorchScript:**
```python
# In model.py
def save_torchscript_model(model, save_path='model_scripted.pt'):
    model.eval()
    example_input = torch.randn(1, 1, 128, 1293)
    traced_model = torch.jit.trace(model, example_input)
    traced_model.save(save_path)

# Load in production
scripted_model = torch.jit.load('model_scripted.pt')
```

**Use half-precision (if GPU available):**
```python
model = model.half()  # Convert to FP16
input_tensor = input_tensor.half()
```

### 2. Caching

Add Redis for caching embeddings:

```python
import redis
import pickle

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def get_or_compute_embedding(audio_hash):
    # Check cache
    cached = redis_client.get(audio_hash)
    if cached:
        return pickle.loads(cached)
    
    # Compute and cache
    embedding = extract_embedding(model, audio_path)
    redis_client.setex(audio_hash, 3600, pickle.dumps(embedding))
    return embedding
```

### 3. Database Optimization

Use FAISS for faster similarity search:

```python
import faiss
import numpy as np

# Build index (one-time)
embeddings_matrix = embeddings_df.iloc[:, 1:].values.astype('float32')
index = faiss.IndexFlatIP(256)  # Inner product (cosine similarity with normalized vectors)
index.add(embeddings_matrix)

# Search
def find_similar_songs_fast(input_embedding, top_k=5):
    query = input_embedding.reshape(1, -1).astype('float32')
    distances, indices = index.search(query, top_k)
    return indices[0], distances[0]
```

## Security

### 1. File Upload Security

Already implemented:
- File type validation
- File size limits
- Secure filename sanitization

Additional measures:
```python
from werkzeug.security import safe_join

# Validate file content
import magic
def validate_audio_file(filepath):
    mime = magic.from_file(filepath, mime=True)
    return mime.startswith('audio/')
```

### 2. Rate Limiting

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/api/upload', methods=['POST'])
@limiter.limit("10 per minute")
def upload_file():
    # ... existing code
```

### 3. HTTPS

Use a reverse proxy (Nginx):

```nginx
server {
    listen 443 ssl;
    server_name yourdomain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## Monitoring

### 1. Logging

```python
import logging
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler('app.log', maxBytes=10000000, backupCount=5)
handler.setLevel(logging.INFO)
formatter = logging.Formatter(
    '[%(asctime)s] %(levelname)s in %(module)s: %(message)s'
)
handler.setFormatter(formatter)
app.logger.addHandler(handler)
```

### 2. Metrics

```python
from prometheus_flask_exporter import PrometheusMetrics

metrics = PrometheusMetrics(app)

# Custom metrics
processing_time = metrics.histogram(
    'audio_processing_seconds',
    'Time spent processing audio'
)
```

## Backup

### Database Backup

```bash
# Backup embeddings and metadata
cp embeddings.csv embeddings_backup_$(date +%Y%m%d).csv
cp metadata.csv metadata_backup_$(date +%Y%m%d).csv
```

### Model Backup

```bash
# Backup model weights
cp best_model_fixed.pth model_backup_$(date +%Y%m%d).pth
```

## Troubleshooting Production Issues

### High Memory Usage
- Reduce batch size
- Clear temporary files regularly
- Use model quantization

### Slow Response Times
- Add caching
- Use FAISS for similarity search
- Deploy on GPU instance
- Increase worker processes

### File Upload Timeouts
- Increase timeout settings
- Add progress indicators
- Implement async processing with Celery

## Maintenance

### Regular Tasks

1. **Clean up temporary files:**
   ```bash
   find uploads/ -type f -mtime +1 -delete
   ```

2. **Monitor disk space:**
   ```bash
   df -h
   ```

3. **Update dependencies:**
   ```bash
   pip list --outdated
   pip install -U package-name
   ```

4. **Check logs:**
   ```bash
   tail -f app.log
   ```

## Scaling

### Horizontal Scaling

Use a load balancer (Nginx/HAProxy):

```nginx
upstream music_app {
    server 127.0.0.1:5000;
    server 127.0.0.1:5001;
    server 127.0.0.1:5002;
}

server {
    location / {
        proxy_pass http://music_app;
    }
}
```

### Database Scaling

Move to PostgreSQL for metadata:
```python
from sqlalchemy import create_engine
engine = create_engine('postgresql://user:pass@localhost/musicdb')
```

Store embeddings in a vector database (Pinecone, Weaviate, Milvus)

## Cost Optimization

### Cloud Resources

- **Development:** Use CPU instances ($10-30/month)
- **Production:** Use GPU instances for better performance ($50-200/month)
- **Storage:** S3/GCS for model and embeddings (~$5/month)

### Reduce Costs

1. Use spot/preemptible instances
2. Implement request batching
3. Cache frequent queries
4. Optimize model size (pruning, quantization)

## Support

For production deployment assistance:
- Check logs for errors
- Monitor system resources
- Set up alerts for failures
- Maintain backup and recovery procedures
