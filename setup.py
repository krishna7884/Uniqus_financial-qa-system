"""
Setup script for the Financial Q&A System
Handles installation and initial system setup
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install requirements: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    print("Creating directories...")
    directories = ["data", "chroma_db"]
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✓ Created directory: {directory}")
        else:
            print(f"✓ Directory already exists: {directory}")

def check_python_version():
    """Check if Python version is compatible"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✓ Python {version.major}.{version.minor} is compatible")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor} is not compatible. Please use Python 3.8 or higher.")
        return False

def main():
    """Main setup function"""
    print("="*60)
    print("FINANCIAL Q&A SYSTEM SETUP")
    print("="*60)
    
    # Check Python version
    if not check_python_version():
        return 1
    
    # Create directories
    create_directories()
    
    # Install requirements
    if not install_requirements():
        return 1
    
    print("\n" + "="*60)
    print("SETUP COMPLETE")
    print("="*60)
    print("You can now run the system with:")
    print("  python main.py --demo          # Run demo")
    print("  python main.py --interactive   # Interactive mode")
    print("  python main.py                 # Quick test")
    print("\nFor first-time setup, the system will:")
    print("  1. Download 10-K filings from SEC EDGAR")
    print("  2. Process and extract text")
    print("  3. Build vector embeddings")
    print("  4. Initialize the agent system")
    print("\nThis may take 5-10 minutes on first run.")
    
    return 0

if __name__ == "__main__":
    exit(main())