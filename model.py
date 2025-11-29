"""
CNN Model Architecture for Audio Embedding Extraction
Based on model_config.yaml specifications
Matches the trained model structure
"""

import torch
import torch.nn as nn
import torch.nn.functional as F


class ConvBlock(nn.Module):
    """Convolutional block with Conv2D, BatchNorm, ReLU, MaxPool, and Dropout"""
    def __init__(self, in_channels, out_channels, dropout_rate=0.1):
        super(ConvBlock, self).__init__()
        self.block = nn.Sequential(
            nn.Conv2d(in_channels, out_channels, kernel_size=3, stride=1, padding=1),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),
            nn.Dropout(dropout_rate)
        )
    
    def forward(self, x):
        return self.block(x)


class ProjectionHead(nn.Module):
    """Projection head for embedding generation"""
    def __init__(self, input_dim=512, hidden_dim=512, embedding_dim=256, dropout_rate=0.1):
        super(ProjectionHead, self).__init__()
        self.projection = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.BatchNorm1d(hidden_dim),
            nn.ReLU(inplace=True),
            nn.Dropout(dropout_rate),
            nn.Linear(hidden_dim, embedding_dim)
        )
    
    def forward(self, x):
        return self.projection(x)


class Encoder(nn.Module):
    """CNN Encoder with multiple convolutional blocks"""
    def __init__(self):
        super(Encoder, self).__init__()
        self.conv_blocks = nn.ModuleList([
            ConvBlock(1, 64, dropout_rate=0.1),      # Block 0
            ConvBlock(64, 128, dropout_rate=0.2),    # Block 1
            ConvBlock(128, 256, dropout_rate=0.2),   # Block 2
            ConvBlock(256, 512, dropout_rate=0.3)    # Block 3
        ])
        self.global_pool = nn.AdaptiveAvgPool2d((1, 1))
    
    def forward(self, x):
        for block in self.conv_blocks:
            x = block(x)
        x = self.global_pool(x)
        x = x.view(x.size(0), -1)  # Flatten
        return x


class AudioEncoderCNN(nn.Module):
    """
    CNN Encoder for extracting embeddings from mel-spectrograms
    Matches the structure of the trained model
    """
    def __init__(self, embedding_dim=256, n_mels=128):
        super(AudioEncoderCNN, self).__init__()
        
        self.embedding_dim = embedding_dim
        self.encoder = Encoder()
        self.projection_head = ProjectionHead(
            input_dim=512,
            hidden_dim=512,
            embedding_dim=embedding_dim,
            dropout_rate=0.1
        )
    
    def forward(self, x):
        """
        Forward pass
        Args:
            x: Input tensor of shape (batch_size, 1, n_mels, time_steps)
        Returns:
            embeddings: Tensor of shape (batch_size, embedding_dim)
        """
        # Encoder
        x = self.encoder(x)
        
        # Projection Head
        x = self.projection_head(x)
        
        # L2 normalization
        embeddings = F.normalize(x, p=2, dim=1)
        
        return embeddings


def load_model(model_path, device='cpu'):
    """
    Load the trained model from checkpoint
    
    Args:
        model_path: Path to the model checkpoint (.pth file)
        device: Device to load model on ('cpu' or 'cuda')
    
    Returns:
        model: Loaded model in evaluation mode
    """
    model = AudioEncoderCNN(embedding_dim=256, n_mels=128)
    
    # Load checkpoint
    checkpoint = torch.load(model_path, map_location=device, weights_only=False)
    
    # Handle different checkpoint formats
    if isinstance(checkpoint, dict):
        if 'model_state_dict' in checkpoint:
            state_dict = checkpoint['model_state_dict']
        elif 'state_dict' in checkpoint:
            state_dict = checkpoint['state_dict']
        else:
            state_dict = checkpoint
    else:
        state_dict = checkpoint
    
    # Load state dict with strict=False to handle potential mismatches
    model.load_state_dict(state_dict, strict=True)
    
    model.to(device)
    model.eval()
    
    return model


if __name__ == "__main__":
    # Test model creation
    model = AudioEncoderCNN(embedding_dim=256, n_mels=128)
    print(f"Model created successfully")
    print(f"Total parameters: {sum(p.numel() for p in model.parameters()):,}")
    
    # Test forward pass - use eval mode to avoid BatchNorm issues with batch_size=1
    model.eval()
    dummy_input = torch.randn(1, 1, 128, 1293)  # (batch, channels, n_mels, time_steps)
    with torch.no_grad():
        output = model(dummy_input)
    print(f"Output shape: {output.shape}")
    print(f"Output embedding dimension: {output.shape[1]}")
    print(f"✅ Model test passed!")
    
    # Test model loading if model file exists
    import os
    if os.path.exists('best_model_fixed.pth'):
        print("\nTesting model loading...")
        try:
            loaded_model = load_model('best_model_fixed.pth', device='cpu')
            print("✅ Model loaded successfully from checkpoint!")
            
            # Test loaded model
            with torch.no_grad():
                output = loaded_model(dummy_input)
            print(f"Loaded model output shape: {output.shape}")
        except Exception as e:
            print(f"❌ Error loading model: {e}")
    else:
        print("\nNote: best_model_fixed.pth not found. Skipping model loading test.")
