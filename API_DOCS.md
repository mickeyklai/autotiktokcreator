# API Documentation

## JSON Script Format

The TikTok Video Generator uses JSON configuration files to define video content. Here's the complete specification:

### Root Object

```json
{
  "title": "string",                    // Optional: Video title for reference
  "backgroundMusic": "string",          // Optional: Path to background music file
  "scenes": [...],                      // Required: Array of scene objects
  "output": {...}                       // Optional: Output configuration
}
```

### Scene Object

Each scene in the `scenes` array must have this structure:

```json
{
  "video": "string",                    // Optional: Path to video file (mutually exclusive with image)
  "image": "string",                    // Optional: Path to image file (mutually exclusive with video)
  "text": "string",                     // Optional: Text overlay with emoji support
  "textPosition": "string",             // Optional: "top", "center", "bottom" (default: "bottom")
  "textEffect": "string",               // Optional: Animation effect (default: "fade-in")
  "sound": "string",                    // Optional: Path to sound effect file
  "voiceover": "string",                // Optional: Text for TTS generation
  "duration": number,                   // Optional: Scene duration in seconds (default: 3)
  "transition": "string"                // Optional: Transition to next scene (default: "fade")
}
```

### Output Configuration

```json
{
  "size": "string",                     // Optional: Video dimensions "WIDTHxHEIGHT" (default: "1080x1920")
  "fps": number,                        // Optional: Frames per second (default: 60)
  "format": "string",                   // Optional: Output format (default: "mp4")
  "audioMix": "string"                  // Optional: Audio processing (default: "normalize")
}
```

## Field Specifications

### Text Effects

Available values for `textEffect`:

- `"fade-in"` - Gradual opacity increase (default)
- `"shake"` - Horizontal and vertical shaking
- `"bounce"` - Vertical bouncing motion
- `"pop-in"` - Scale animation with elastic effect
- `"zoom-in"` - Scale from small to normal size
- `"slide-in"` - Slide in from right side

### Text Positions

Available values for `textPosition`:

- `"top"` - Top of screen with margin
- `"center"` - Centered vertically and horizontally  
- `"bottom"` - Bottom of screen with margin (default)

### Transitions

Available values for `transition`:

- `"fade"` - Crossfade between scenes (default)
- `"slide-left"` - Slide out left, slide in right
- `"slide-right"` - Slide out right, slide in left  
- `"slide-up"` - Slide up transition
- `"slide-down"` - Slide down transition
- `"zoom"` - Zoom out first scene, zoom in second
- `"wipe"` - Horizontal wipe from left to right
- `"push"` - Push scenes horizontally
- `"none"` - Direct cut, no transition

### File Formats

#### Supported Video Formats
- `.mp4` (recommended)
- `.mov`
- `.avi`
- `.mkv`
- `.webm`

#### Supported Image Formats
- `.png` (recommended for transparency)
- `.jpg` / `.jpeg`
- `.bmp`
- `.tiff`

#### Supported Audio Formats
- `.mp3` (recommended)
- `.wav`
- `.m4a`
- `.aac`

### Resolution Guidelines

#### Input Media
- **Images**: 1080x1920 or higher for best quality
- **Videos**: Any resolution (will be resized and cropped to fit)
- **Aspect Ratio**: Content will be center-cropped to 9:16 (TikTok format)

#### Output Settings
- **Standard**: 1080x1920 at 30fps
- **High Quality**: 1080x1920 at 60fps
- **Custom**: Any dimensions supported

## Duration Guidelines

### Scene Duration
- **Minimum**: 1 second
- **Recommended**: 3-5 seconds
- **Maximum**: 10 seconds (for performance)

### Total Video Length
- **Recommended**: 15-60 seconds
- **TikTok Limit**: Up to 60 seconds for wide compatibility
- **Instagram Reels**: Up to 30 seconds recommended

### Text Display Timing
- Text effects typically last 0.3-0.5 seconds
- Text remains visible for full scene duration
- Plan scene duration based on text reading time

## Audio Configuration

### Background Music
- Plays continuously throughout entire video
- Automatically looped if shorter than video
- Volume automatically reduced to 30% for mixing
- Fade in/out applied automatically

### Sound Effects
- Play during individual scenes
- Volume set to 70% by default
- Can overlap with background music
- Automatically trimmed to scene duration

### Text-to-Speech (TTS)
- Supports English by default
- Uses Google TTS service (requires internet)
- Automatically mixed with other audio
- Volume set to 90% for clarity

### Audio Mixing Levels
```
Voiceover:       90% volume (highest priority)
Sound Effects:   70% volume  
Background Music: 30% volume (lowest priority)
```

## Error Handling

### Automatic Fallbacks
- Missing fonts → Default system font
- Invalid text effect → "fade-in"
- Invalid position → "bottom"  
- Missing audio → Silent audio track
- Invalid transition → "fade"

### Validation
- Scenes must have either video OR image
- File paths validated before processing
- Duration must be positive number
- Output size format must be "WIDTHxHEIGHT"

## Performance Considerations

### Memory Usage
- **Per Scene**: ~100-200MB for 1080x1920
- **Text Effects**: Minimal additional memory
- **Audio**: ~10-50MB depending on length

### Processing Time
- **Simple Scene**: 5-15 seconds
- **With Text Effects**: +2-5 seconds
- **With TTS**: +3-10 seconds (network dependent)
- **Export**: 10-30 seconds depending on length/quality

### Optimization Tips
- Use 30fps for faster processing
- Keep scenes under 5 seconds
- Optimize input image sizes
- Use shorter text for TTS

## Example Scripts

### Minimal Configuration
```json
{
  "scenes": [
    {
      "image": "image1.png",
      "text": "Hello World! 👋",
      "duration": 3
    }
  ]
}
```

### Complete Configuration
```json
{
  "title": "My TikTok Video",
  "backgroundMusic": "assets/sounds/bg_music.mp3",
  "scenes": [
    {
      "image": "assets/images/scene1.png",
      "text": "Welcome! 🎉",
      "textPosition": "center",
      "textEffect": "pop-in", 
      "sound": "assets/sounds/welcome.mp3",
      "voiceover": "Welcome to my amazing video!",
      "duration": 4,
      "transition": "slide-left"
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

## Integration Guide

### Command Line Usage
```bash
# Basic usage
python3 src/generate_video.py script.json

# Custom output filename  
python3 src/generate_video.py script.json my_video.mp4

# With custom output directory
python3 src/generate_video.py script.json output/final.mp4
```

### Python API Usage
```python
from src.generate_video import TikTokVideoGenerator

generator = TikTokVideoGenerator(output_dir="my_output")
output_path = generator.generate_video("script.json", "video.mp4")
print(f"Video created: {output_path}")
```

### Batch Processing
```python
import os
from src.generate_video import TikTokVideoGenerator

generator = TikTokVideoGenerator()

scripts = ["script1.json", "script2.json", "script3.json"]
for i, script in enumerate(scripts):
    output_file = f"video_{i+1}.mp4"
    generator.generate_video(script, output_file)
```