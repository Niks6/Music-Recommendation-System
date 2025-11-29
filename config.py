# Configuration file for Music Recommendation System

# Server Configuration
SERVER_HOST = '0.0.0.0'
SERVER_PORT = 5000
DEBUG = True

# File Upload Configuration
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB
ALLOWED_EXTENSIONS = {'mp3', 'wav', 'ogg', 'flac', 'm4a', 'aac'}
UPLOAD_FOLDER = 'uploads'

# Model Configuration
MODEL_PATH = 'best_model_fixed.pth'
EMBEDDINGS_PATH = 'embeddings.csv'
METADATA_PATH = 'metadata.csv'

# Audio Processing Configuration
AUDIO_DURATION = 30  # seconds
SAMPLE_RATE = 22050  # Hz
N_MELS = 128  # Number of mel bands
N_FFT = 2048  # FFT window size
HOP_LENGTH = 512  # Hop length for STFT

# Model Configuration
EMBEDDING_DIM = 256
DEVICE = 'auto'  # 'auto', 'cpu', or 'cuda'

# Recommendation Configuration
TOP_K = 5  # Number of recommendations to return

# Security Configuration
SECRET_KEY = 'change-this-in-production'

# Logging Configuration
LOG_LEVEL = 'INFO'
LOG_FILE = 'app.log'
LOG_MAX_BYTES = 10 * 1024 * 1024  # 10MB
LOG_BACKUP_COUNT = 5
