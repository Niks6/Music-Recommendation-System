"""
Utilities for audio processing and embedding extraction
"""

import os
import tempfile
import numpy as np
import cv2
import librosa
import torch
from PIL import Image
from pathlib import Path


def audio_to_spectrogram_image(audio_path, duration=30, n_mels=128):
    """
    Convert audio file to mel-spectrogram image
    
    Args:
        audio_path: Path to audio file
        duration: Duration to process (seconds)
        n_mels: Number of mel bands
    
    Returns:
        spectrogram_array: Numpy array of spectrogram image
    """
    try:
        # Load audio file
        y, sr = librosa.load(audio_path, sr=22050, duration=duration, mono=True, res_type='kaiser_fast')
        
        # Compute mel-spectrogram
        S = librosa.feature.melspectrogram(y=y, sr=sr, n_fft=2048, hop_length=512, n_mels=n_mels)
        S_dB = librosa.power_to_db(S, ref=np.max)
        
        # Normalize to 0-255 range
        S_dB = cv2.normalize(S_dB, None, 0, 255, cv2.NORM_MINMAX, dtype=cv2.CV_8U)
        
        # Convert to RGB
        S_dB = cv2.cvtColor(S_dB, cv2.COLOR_GRAY2RGB)
        
        return S_dB
    
    except Exception as e:
        raise Exception(f"Error converting audio to spectrogram: {str(e)}")


def save_spectrogram_temp(spectrogram_array):
    """
    Save spectrogram array to a temporary file
    
    Args:
        spectrogram_array: Numpy array of spectrogram
    
    Returns:
        temp_path: Path to temporary file
    """
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.png')
    cv2.imwrite(temp_file.name, spectrogram_array)
    return temp_file.name


def load_spectrogram_for_model(image_path):
    """
    Load and preprocess spectrogram image for model input
    
    Args:
        image_path: Path to spectrogram image
    
    Returns:
        tensor: Preprocessed tensor ready for model input (1, 1, H, W)
    """
    # Load image
    image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    
    if image is None:
        raise ValueError(f"Could not load image from {image_path}")
    
    # Convert to float32 and normalize to [0, 1]
    image = image.astype(np.float32) / 255.0
    
    # Convert to tensor and add batch and channel dimensions
    tensor = torch.from_numpy(image).unsqueeze(0).unsqueeze(0)  # (1, 1, H, W)
    
    return tensor


def extract_embedding(model, audio_path, device='cpu'):
    """
    Extract embedding from audio file using the trained model
    
    Args:
        model: Trained PyTorch model
        audio_path: Path to audio file
        device: Device to run inference on
    
    Returns:
        embedding: 1D numpy array of embedding vector
    """
    try:
        # Convert audio to spectrogram
        spectrogram = audio_to_spectrogram_image(audio_path)
        
        # Save to temporary file
        temp_path = save_spectrogram_temp(spectrogram)
        
        try:
            # Load and preprocess for model
            input_tensor = load_spectrogram_for_model(temp_path)
            input_tensor = input_tensor.to(device)
            
            # Extract embedding
            with torch.no_grad():
                embedding = model(input_tensor)
            
            # Convert to numpy
            embedding_np = embedding.cpu().numpy().flatten()
            
            return embedding_np
        
        finally:
            # Clean up temporary file
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    except Exception as e:
        raise Exception(f"Error extracting embedding: {str(e)}")


def cosine_similarity(vec1, vec2):
    """
    Calculate cosine similarity between two vectors
    
    Args:
        vec1: First vector (numpy array)
        vec2: Second vector (numpy array)
    
    Returns:
        similarity: Cosine similarity score
    """
    dot_product = np.dot(vec1, vec2)
    norm1 = np.linalg.norm(vec1)
    norm2 = np.linalg.norm(vec2)
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
    
    return dot_product / (norm1 * norm2)


def find_similar_songs(input_embedding, embeddings_df, metadata_df, top_k=5):
    """
    Find most similar songs using cosine similarity
    
    Args:
        input_embedding: Embedding vector of input song (numpy array)
        embeddings_df: DataFrame containing pre-computed embeddings
        metadata_df: DataFrame containing song metadata
        top_k: Number of recommendations to return
    
    Returns:
        recommendations: List of dictionaries with song info and similarity scores
    """
    similarities = []
    
    # Calculate similarity with each song in database
    for idx, row in embeddings_df.iterrows():
        song_id = row['song_id']
        # Get embedding columns (all except 'song_id')
        embedding_cols = [col for col in embeddings_df.columns if col != 'song_id']
        song_embedding = row[embedding_cols].values.astype(np.float32)
        
        # Calculate cosine similarity
        similarity = cosine_similarity(input_embedding, song_embedding)
        similarities.append({
            'song_id': song_id,
            'similarity': similarity
        })
    
    # Sort by similarity (descending)
    similarities.sort(key=lambda x: x['similarity'], reverse=True)
    
    # Get top K recommendations
    top_recommendations = similarities[:top_k]
    
    # Enrich with metadata
    recommendations = []
    for rec in top_recommendations:
        song_id = rec['song_id']
        similarity_score = rec['similarity']
        
        # Find metadata
        metadata_row = metadata_df[metadata_df['id'] == song_id]
        if not metadata_row.empty:
            metadata_info = metadata_row.iloc[0].to_dict()
        else:
            metadata_info = {'id': song_id}
        
        recommendations.append({
            'song_id': song_id,
            'similarity_score': float(similarity_score),
            'metadata': metadata_info
        })
    
    return recommendations


if __name__ == "__main__":
    print("Audio processing utilities loaded successfully")
