# Troubleshooting Guide

## Common Issues and Solutions

### Installation Issues

#### 1. MoviePy Installation Problems
**Error:** `No module named 'moviepy'`
**Solution:** 
```bash
pip3 install moviepy==1.0.3
```

#### 2. FFmpeg Not Found
**Error:** `FFMPEG not found`
**Solution:** Install FFmpeg:
- macOS: `brew install ffmpeg`
- Ubuntu: `sudo apt install ffmpeg`
- Windows: Download from https://ffmpeg.org/

#### 3. Pillow Compatibility Issues
**Error:** `module 'PIL.Image' has no attribute 'ANTIALIAS'`
**Solution:** Use compatible Pillow version:
```bash
pip3 install "Pillow>=8.3.0,<10.0.0" --force-reinstall
```

### Runtime Errors

#### 4. File Not Found Errors
**Error:** `FileNotFoundError: [Errno 2] No such file or directory`
**Solution:** 
- Check file paths in your JSON script
- Ensure all referenced images/videos exist
- Use absolute paths or paths relative to script location

#### 5. Text Rendering Issues
**Error:** Font-related errors or missing text
**Solution:**
- Install system fonts (Arial, etc.)
- The system will fallback to default fonts if specific fonts aren't available

#### 6. Audio Mixing Warnings
**Warning:** `Audio mixing failed: ...`
**Solution:**
- Check that audio files exist and are valid
- Ensure gTTS is installed for text-to-speech: `pip3 install gtts`
- Audio warnings often don't prevent video generation

#### 7. Memory Issues with Large Videos
**Error:** `MemoryError` or system slowdown
**Solution:**
- Reduce video resolution or duration
- Close other applications
- Use shorter scenes (< 5 seconds each)
- Reduce fps in output settings

### Script Configuration Issues

#### 8. Invalid JSON Format
**Error:** `JSONDecodeError`
**Solution:**
- Validate JSON syntax using online JSON validator
- Check for missing commas, quotes, or brackets
- Ensure proper UTF-8 encoding

#### 9. Missing Required Fields
**Error:** `KeyError` or validation errors
**Solution:**
- Each scene must have either 'video' or 'image'
- Required fields: scenes array cannot be empty
- Check example scripts for proper format

### Performance Optimization

#### 10. Slow Video Generation
**Issue:** Video takes too long to process
**Solutions:**
- Reduce output fps (30 instead of 60)
- Use smaller images (1080x1920 or smaller)
- Shorter scene durations
- Simpler text effects

#### 11. Large Output File Sizes
**Issue:** Generated videos are too large
**Solutions:**
- Lower fps setting
- Reduce video quality in MoviePy export settings
- Shorter total video duration

### Quality Issues

#### 12. Blurry or Pixelated Output
**Issue:** Video quality is poor
**Solutions:**
- Use high-resolution source images (1080x1920 or higher)
- Increase fps setting
- Check source image quality

#### 13. Text Not Visible or Poorly Positioned
**Issue:** Text overlays don't look right
**Solutions:**
- Adjust `textPosition` (top, center, bottom)
- Modify font size in text_effects.py
- Ensure sufficient contrast between text and background

### System-Specific Issues

#### 14. macOS Permission Issues
**Error:** Permission denied when writing files
**Solution:**
```bash
chmod +x src/generate_video.py
sudo chown -R $USER:$USER /path/to/project
```

#### 15. Windows Path Issues
**Error:** Path-related errors on Windows
**Solution:**
- Use forward slashes (/) in JSON paths
- Or use double backslashes (\\\\) 
- Ensure file paths are correctly formatted

## Getting Help

If you encounter issues not covered here:

1. Check the console output for specific error messages
2. Verify all dependencies are installed correctly
3. Test with the provided example scripts first
4. Check file permissions and paths
5. Ensure sufficient disk space and memory

## Debug Mode

Add debug output by modifying the scripts:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Performance Monitoring

Check system resources during video generation:
- CPU usage should be high (normal)
- RAM usage depends on video length/quality
- Disk space needed for temporary files

## Safe Testing

Always test with small, simple videos first:
1. Start with `examples/simple_test.json`
2. Use short durations (2-3 seconds per scene)
3. Test with 30 fps before trying 60 fps
4. Verify all assets exist before running