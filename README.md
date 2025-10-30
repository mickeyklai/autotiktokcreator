# Auto TikTok Video Generator

A complete automatic TikTok-style video generator that creates high-quality 1080x1920 MP4 videos from JSON scripts.

## Features

- ✅ High-quality output (1080x1920, 60fps, AAC audio)
- ✅ Automatic video composition from JSON scripts
- ✅ Text overlays with animations (fade-in, shake, bounce, pop-in)
- ✅ Scene transitions (fade, slide, zoom)
- ✅ Audio mixing and normalization
- ✅ Support for video clips and static images
- ✅ Emoji support in text overlays
- ✅ Error handling for missing assets
- ✅ Optional Text-to-Speech voiceover generation

## Quick Start

### Automated Setup (Recommended)
```bash
./setup.sh
```

This will automatically:
- Install all Python dependencies
- Install FFmpeg (if not present)  
- Create sample test images
- Run a quick test to verify everything works

### Manual Installation

1. Install Python dependencies:
```bash
pip3 install -r requirements.txt
```

2. Install FFmpeg (required for MoviePy):
```bash
# macOS (using Homebrew)
brew install ffmpeg

# Ubuntu/Debian
sudo apt update && sudo apt install ffmpeg

# Windows
# Download from https://ffmpeg.org/download.html
```

3. Create test assets:
```bash
python3 create_test_assets.py
```

## Usage

### Quick Demo
```bash
# Run all demo videos
./run_demos.py

# Or generate individual demos
python3 src/generate_video.py examples/simple_test.json
python3 src/generate_video.py examples/tts_test.json  
python3 src/generate_video.py examples/complete_demo.json
```

### Create Your Own Video
1. Create your video script as JSON (see examples/)
2. Place your assets in the `assets/` directories
3. Run the generator:

```bash
python3 src/generate_video.py your_script.json your_video.mp4
```

### Examples
```bash
# Basic usage
python3 src/generate_video.py examples/simple_test.json

# Custom output name
python3 src/generate_video.py examples/tts_test.json my_video.mp4

# Full path output
python3 src/generate_video.py script.json output/final_video.mp4
```

## JSON Script Format

```json
{
  "title": "Your Video Title",
  "backgroundMusic": "assets/sounds/background.mp3",
  "scenes": [
    {
      "video": "assets/clips/scene1.mp4",
      "image": "assets/images/scene1.png",
      "text": "Your text with emojis 🔥",
      "textPosition": "bottom|center|top",
      "textEffect": "fade-in|shake|bounce|pop-in|zoom-in",
      "sound": "assets/sounds/effect1.mp3",
      "voiceover": "Optional text for TTS",
      "duration": 4,
      "transition": "fade|slide-left|slide-right|zoom|none"
    }
  ],
  "output": {
    "size": "1080x1920",
    "fps": 60,
    "format": "mp4",
    "audioMix": "normalize"
  }
}
```

## Project Structure

```
autoTiktokCreator/
├── src/
│   ├── generate_video.py      # Main generator script
│   ├── script_validator.py    # JSON validation and parsing
│   ├── video_processor.py     # Video processing utilities
│   ├── text_effects.py        # Text animation effects  
│   ├── audio_processor.py     # Audio mixing utilities
│   └── transitions.py         # Scene transition effects
├── assets/
│   ├── clips/                 # Video clips
│   ├── images/                # Static images (auto-generated samples)
│   └── sounds/                # Audio files
├── examples/
│   ├── simple_test.json       # Basic example
│   ├── tts_test.json          # Text-to-speech example
│   ├── complete_demo.json     # Full feature demo
│   └── sample_script.json     # Original example
├── output/                    # Generated videos
├── create_test_assets.py      # Generates sample images
├── run_demos.py              # Runs all demo scripts
├── debug_test.py             # Component testing
├── setup.sh                  # Automated setup script
├── requirements.txt          # Python dependencies
├── API_DOCS.md              # Complete API documentation
├── TROUBLESHOOTING.md       # Common issues and solutions
└── README.md                # This file
```

## Contributing

Feel free to submit issues and pull requests to improve the generator!