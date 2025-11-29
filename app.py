"""
Flask Backend API for Music Recommendation System
Handles audio upload, processing, and recommendations
"""

from flask import Flask, request, jsonify, render_template, send_from_directory, url_for
from flask_cors import CORS
import os
import pandas as pd
import torch
from werkzeug.utils import secure_filename
import traceback
from pathlib import Path

# Import custom modules
from model import load_model
from utils import extract_embedding, find_similar_songs

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'mp3', 'wav', 'ogg', 'flac', 'm4a', 'aac'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB max file size

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Global variables for model and data
model = None
embeddings_df = None
metadata_df = None
device = None


def _collect_songs(limit: int, query: str = ""):
    """Internal helper to gather song items available for playback.
    Returns list of dicts: {id, name, stem, url}
    """
    if metadata_df is None:
        raise RuntimeError("System not initialized")

    audio_dir = Path('fma_small_dataset')
    available_stems = {p.stem for p in audio_dir.glob('*.mp3')}
    print(f"[songs] available mp3 stems: {len(available_stems)}")

    # Determine a stem column to use
    stem_col = 'stem' if 'stem' in metadata_df.columns else None
    df = None
    if stem_col:
        df = metadata_df[[ 'id', stem_col ]].copy()
        df = df[df[stem_col].astype(str).isin(available_stems)]
    else:
        # Fallback: derive stem from filename without _v*.pt if present
        print("[songs] 'stem' column missing in metadata; deriving from filename")
        tmp = metadata_df[['id']].copy()
        if 'filename' in metadata_df.columns:
            tmp['stem'] = metadata_df['filename'].astype(str).str.replace(r'_v\d+\.pt$', '', regex=True).str.replace(r'\.pt$', '', regex=True)
        else:
            tmp['stem'] = metadata_df['id'].astype(str).str.zfill(6)
        df = tmp[tmp['stem'].isin(available_stems)]

    if query:
        q = query.strip().lower()
        df = df[df['stem'].astype(str).str.lower().str.contains(q)]

    total = len(df)
    if total == 0:
        print("[songs] no matching stems after filtering")
        return []

    if total > limit:
        df = df.sample(n=limit)

    items = []
    for _, row in df.iterrows():
        stem = str(row['stem'])
        items.append({
            'id': int(row['id']),
            'name': stem,
            'stem': stem,
            'url': url_for('serve_audio', stem=stem)
        })

    print(f"[songs] returning {len(items)} items")
    return items


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def initialize_system():
    """Initialize the model and load data"""
    global model, embeddings_df, metadata_df, device
    
    try:
        # Set device
        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        print(f"Using device: {device}")
        
        # Load model
        model_path = 'best_model_fixed.pth'
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found: {model_path}")
        
        print("Loading model...")
        model = load_model(model_path, device=device)
        print("Model loaded successfully!")
        
        # Load embeddings
        embeddings_path = 'embeddings.csv'
        if not os.path.exists(embeddings_path):
            raise FileNotFoundError(f"Embeddings file not found: {embeddings_path}")
        
        print("Loading embeddings...")
        embeddings_df = pd.read_csv(embeddings_path)
        print(f"Loaded {len(embeddings_df)} song embeddings")
        
        # Load metadata
        metadata_path = 'metadata.csv'
        if not os.path.exists(metadata_path):
            raise FileNotFoundError(f"Metadata file not found: {metadata_path}")
        
        print("Loading metadata...")
        metadata_df = pd.read_csv(metadata_path)
        print(f"Loaded metadata for {len(metadata_df)} songs")
        
        print("System initialized successfully!")
        return True
    
    except Exception as e:
        print(f"Error initializing system: {str(e)}")
        traceback.print_exc()
        return False


@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')


@app.route('/audio/<string:stem>', methods=['GET'])
def serve_audio(stem: str):
    """Serve audio file by stem (e.g., 000010 -> fma_small_dataset/000010.mp3)"""
    audio_dir = 'fma_small_dataset'
    try:
        if stem.isdigit() and len(stem) < 6:
            stem = stem.zfill(6)
    except Exception:
        pass
    filename = f"{stem}.mp3"
    return send_from_directory(audio_dir, filename, as_attachment=False)


@app.route('/api/songs', methods=['GET'])
def list_songs():
    """List available songs from the small FMA folder, optionally limited or filtered"""
    try:
        limit = int(request.args.get('limit', 100))
        query = (request.args.get('q') or '')
        items = _collect_songs(limit=limit, query=query)
        return jsonify({'success': True, 'songs': items})
    except Exception as e:
        print(f"Error listing songs: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/random_songs', methods=['GET'])
def random_songs():
    """Return a random subset of songs for the homepage grid"""
    try:
        limit = int(request.args.get('limit', 10))
        items = _collect_songs(limit=limit)
        return jsonify({'success': True, 'songs': items})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'embeddings_loaded': embeddings_df is not None,
        'metadata_loaded': metadata_df is not None,
        'device': str(device)
    })


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload and return recommendations"""
    try:
        # Check if model is loaded
        if model is None or embeddings_df is None or metadata_df is None:
            return jsonify({
                'success': False,
                'error': 'System not initialized. Please restart the server.'
            }), 500
        
        # Check if file is in request
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No file provided'
            }), 400
        
        file = request.files['file']
        
        # Check if file is selected
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400
        
        # Check if file type is allowed
        if not allowed_file(file.filename):
            return jsonify({
                'success': False,
                'error': f'File type not allowed. Supported formats: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400
        
        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            # Extract embedding from uploaded audio
            print(f"Processing file: {filename}")
            embedding = extract_embedding(model, filepath, device=device)
            print(f"Embedding extracted: shape {embedding.shape}")
            
            # Find similar songs
            recommendations = find_similar_songs(
                embedding, 
                embeddings_df, 
                metadata_df, 
                top_k=5
            )
            print(f"Found {len(recommendations)} recommendations")
            
            # Clean up uploaded file
            os.remove(filepath)
            
            return jsonify({
                'success': True,
                'recommendations': recommendations
            })
        
        except Exception as e:
            # Clean up uploaded file on error
            if os.path.exists(filepath):
                os.remove(filepath)
            raise e
    
    except Exception as e:
        print(f"Error processing request: {str(e)}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/recommend_by_id', methods=['POST'])
def recommend_by_id():
    """Return recommendations given a seed song_id from the dataset"""
    try:
        if model is None or embeddings_df is None or metadata_df is None:
            return jsonify({'success': False, 'error': 'System not initialized'}), 500

        data = request.get_json(silent=True) or {}
        seed_id = data.get('song_id')
        top_k = int(data.get('top_k', 5))
        if seed_id is None:
            return jsonify({'success': False, 'error': 'song_id is required'}), 400

        # Locate seed embedding
        row = embeddings_df[embeddings_df['song_id'] == int(seed_id)]
        if row.empty:
            return jsonify({'success': False, 'error': f'Embedding not found for song_id {seed_id}'}), 404

        emb_cols = [c for c in embeddings_df.columns if c != 'song_id']
        seed_embedding = row.iloc[0][emb_cols].values.astype('float32')

        # Compute similarities
        recs = find_similar_songs(seed_embedding, embeddings_df, metadata_df, top_k=top_k + 1)
        # Remove the seed itself if present
        recs = [r for r in recs if int(r.get('song_id')) != int(seed_id)]
        recs = recs[:top_k]

        return jsonify({'success': True, 'recommendations': recs})

    except Exception as e:
        print(f"Error recommend_by_id: {e}")
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get system statistics"""
    return jsonify({
        'total_songs': len(embeddings_df) if embeddings_df is not None else 0,
        'embedding_dimension': embeddings_df.shape[1] - 1 if embeddings_df is not None else 0,
        'device': str(device),
        'allowed_formats': list(ALLOWED_EXTENSIONS)
    })


if __name__ == '__main__':
    print("="*60)
    print("Music Recommendation System - Backend Server")
    print("="*60)
    
    # Initialize system
    if initialize_system():
        print("\nStarting Flask server...")
        print("Access the app at: http://localhost:5000")
        print("="*60)
        app.run(debug=True, host='0.0.0.0', port=5000)
    else:
        print("\nFailed to initialize system. Please check the error messages above.")
