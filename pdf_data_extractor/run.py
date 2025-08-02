#!/usr/bin/env python3
"""
Startup script for the PDF Data Extractor application.
This script handles environment setup and launches the Streamlit app.
"""

import os
import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version}")
    return True

def check_dependencies():
    """Check if required dependencies are installed."""
    required_packages = [
        'streamlit',
        'langgraph',
        'langchain',
        'langchain_openai',
        'langchain_core',
        'PyPDF2',
        'plotly',
        'pandas'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} is installed")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} is missing")
    
    if missing_packages:
        print(f"\n📦 Installing missing packages: {', '.join(missing_packages)}")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing_packages)
            print("✅ Dependencies installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install dependencies: {e}")
            return False
    
    return True

def setup_environment():
    """Set up environment variables if not already set."""
    env_vars = {
        'AZURE_OPENAI_ENDPOINT': '',
        'AZURE_OPENAI_API_KEY': '',
        'AZURE_OPENAI_API_VERSION': '',
        'AZURE_OPENAI_DEPLOYMENT_NAME': '',
        'AZURE_OPENAI_TEMPERATURE': ''
    }
    
    print("🔧 Setting up environment variables...")
    
    for key, value in env_vars.items():
        if key not in os.environ:
            os.environ[key] = value
            print(f"✅ Set {key}")
        else:
            print(f"ℹ️ {key} already set")
    
    return True

def create_directories():
    """Create necessary directories."""
    directories = ['uploads', 'temp']
    
    print("📁 Creating directories...")
    
    for directory in directories:
        dir_path = Path(directory)
        dir_path.mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")
    
    return True

def run_streamlit():
    """Run the Streamlit application."""
    print("🚀 Starting PDF Data Extractor...")
    print("📄 Application will open in your browser")
    print("🔗 URL: http://localhost:8501")
    print("\n" + "="*50)
    
    try:
        # Run streamlit
        subprocess.run([
            sys.executable, '-m', 'streamlit', 'run', 'main.py',
            '--server.port', '8501',
            '--server.address', 'localhost'
        ])
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"❌ Error running Streamlit: {e}")
        return False
    
    return True

def main():
    """Main startup function."""
    print("🚀 PDF Data Extractor - Startup by Anvesha , Arnav , Archishmaan")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Check and install dependencies
    if not check_dependencies():
        return False
    
    # Setup environment
    if not setup_environment():
        return False
    
    # Create directories
    if not create_directories():
        return False
    
    # Run the application
    return run_streamlit()

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 