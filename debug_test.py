#!/usr/bin/env python3
"""
Simple test to debug the video generation issue.
"""

import sys
import os
sys.path.append('src')

def test_individual_components():
    """Test each component individually."""
    
    print("Testing imports...")
    try:
        from script_validator import load_and_validate_script
        from video_processor import VideoProcessor
        from text_effects import TextEffects
        print("✅ All imports successful")
    except Exception as e:
        print(f"❌ Import error: {e}")
        return
    
    print("\nTesting script validation...")
    try:
        script = load_and_validate_script('examples/simple_test.json')
        print(f"✅ Script loaded with {len(script['scenes'])} scenes")
    except Exception as e:
        print(f"❌ Script validation error: {e}")
        return
    
    print("\nTesting video processor...")
    try:
        processor = VideoProcessor()
        test_clip = processor.create_solid_color_clip((255, 0, 0), 2.0)
        print(f"✅ Video processor working: {test_clip.w}x{test_clip.h}")
    except Exception as e:
        print(f"❌ Video processor error: {e}")
        return
    
    print("\nTesting image loading...")
    try:
        image_clip = processor.load_image_clip('assets/images/test_image1.png', 3.0)
        print(f"✅ Image loading working: {image_clip.w}x{image_clip.h}")
    except Exception as e:
        print(f"❌ Image loading error: {e}")
        return
    
    print("\nTesting text effects...")
    try:
        text_effects = TextEffects()
        text_clip = text_effects.create_text_clip("Test", 2.0)
        print(f"✅ Text effects working")
    except Exception as e:
        print(f"❌ Text effects error: {e}")
        return
    
    print("\n🎉 All components working individually!")

if __name__ == "__main__":
    test_individual_components()