"""
Quick start script for Music Recommendation System
"""

import os
import sys
from pathlib import Path

def check_requirements():
    """Check if all required files exist"""
    required_files = [
        'best_model_fixed.pth',
        'embeddings.csv',
        'metadata.csv',
        'model.py',
        'utils.py',
        'app.py'
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("❌ Missing required files:")
        for file in missing_files:
            print(f"   - {file}")
        return False
    
    print("✅ All required files found")
    return True


def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        'flask',
        'torch',
        'librosa',
        'cv2',
        'pandas',
        'numpy'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            if package == 'cv2':
                __import__('cv2')
            else:
                __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\nInstall them with: pip install -r requirements.txt")
        return False
    
    print("✅ All required packages installed")
    return True


def create_upload_directory():
    """Create uploads directory if it doesn't exist"""
    upload_dir = Path('uploads')
    upload_dir.mkdir(exist_ok=True)
    print("✅ Upload directory ready")


def main():
    print("="*60)
    print("🎵 Music Recommendation System - Setup Check")
    print("="*60)
    print()
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Setup check failed. Please ensure all required files are present.")
        sys.exit(1)
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Setup check failed. Please install required packages.")
        sys.exit(1)
    
    # Create upload directory
    create_upload_directory()
    
    print()
    print("="*60)
    print("✅ Setup check passed! Ready to start the server.")
    print("="*60)
    print()
    print("To start the server, run:")
    print("   python app.py")
    print()
    print("Then open your browser to:")
    print("   http://localhost:5000")
    print("="*60)


if __name__ == '__main__':
    main()
