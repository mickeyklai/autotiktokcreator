#!/bin/bash

# Auto TikTok Video Generator Setup Script
# This script installs all dependencies and sets up the environment

echo "🎬 Auto TikTok Video Generator Setup"
echo "===================================="

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed. Please install Python 3 first."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is required but not installed. Please install pip3 first."
    exit 1
fi

echo "✅ pip3 found"

# Install Python dependencies
echo ""
echo "📦 Installing Python dependencies..."
pip3 install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Failed to install Python dependencies"
    exit 1
fi

echo "✅ Python dependencies installed"

# Check if FFmpeg is available
echo ""
echo "🎥 Checking for FFmpeg..."
if ! command -v ffmpeg &> /dev/null; then
    echo "⚠️  FFmpeg not found. Installing..."
    
    # Detect OS and install FFmpeg
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        if command -v brew &> /dev/null; then
            echo "Installing FFmpeg via Homebrew..."
            brew install ffmpeg
        else
            echo "❌ Homebrew not found. Please install FFmpeg manually:"
            echo "   Visit: https://ffmpeg.org/download.html"
            exit 1
        fi
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        if command -v apt-get &> /dev/null; then
            echo "Installing FFmpeg via apt..."
            sudo apt-get update && sudo apt-get install -y ffmpeg
        elif command -v yum &> /dev/null; then
            echo "Installing FFmpeg via yum..."
            sudo yum install -y ffmpeg
        else
            echo "❌ Package manager not found. Please install FFmpeg manually:"
            echo "   Ubuntu/Debian: sudo apt install ffmpeg"
            echo "   CentOS/RHEL: sudo yum install ffmpeg"
            exit 1
        fi
    else
        echo "❌ Unsupported OS. Please install FFmpeg manually:"
        echo "   Visit: https://ffmpeg.org/download.html"
        exit 1
    fi
else
    echo "✅ FFmpeg found: $(ffmpeg -version | head -n1)"
fi

# Create test assets
echo ""
echo "🎨 Creating test assets..."
python3 create_test_assets.py

if [ $? -ne 0 ]; then
    echo "❌ Failed to create test assets"
    exit 1
fi

echo "✅ Test assets created"

# Make scripts executable
echo ""
echo "🔧 Setting up scripts..."
chmod +x src/generate_video.py
chmod +x run_demos.py

echo "✅ Scripts configured"

# Run a quick test
echo ""
echo "🧪 Running quick test..."
python3 src/generate_video.py examples/simple_test.json test_setup.mp4

if [ $? -eq 0 ]; then
    echo "🎉 Setup completed successfully!"
    echo ""
    echo "📋 Quick Start:"
    echo "   • Test video generated: output/test_setup.mp4"
    echo "   • Run demos: ./run_demos.py"
    echo "   • Create video: python3 src/generate_video.py your_script.json"
    echo ""
    echo "📖 Documentation:"
    echo "   • README.md - Getting started guide"
    echo "   • API_DOCS.md - Complete API reference"
    echo "   • TROUBLESHOOTING.md - Common issues and solutions"
    echo ""
    echo "🎬 Happy video creating!"
else
    echo "❌ Setup test failed. Check the error messages above."
    exit 1
fi