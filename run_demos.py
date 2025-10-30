#!/usr/bin/env python3
"""
Utility script to create demo videos and test all functionality.
"""

import os
import subprocess
import sys

def run_command(cmd, description):
    """Run a command and handle errors."""
    print(f"\n🚀 {description}")
    print(f"Running: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Success!")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e}")
        if e.stderr:
            print(f"Error output: {e.stderr}")
        return False

def main():
    """Run all demo video generations."""
    print("🎬 TikTok Video Generator - Demo Runner")
    print("=" * 50)
    
    # Change to project directory
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)
    
    demos = [
        ("examples/simple_test.json", "simple_demo.mp4", "Simple 3-scene demo"),
        ("examples/tts_test.json", "tts_demo.mp4", "Text-to-Speech demo"), 
        ("examples/complete_demo.json", "feature_demo.mp4", "Complete feature showcase"),
    ]
    
    success_count = 0
    
    for script_file, output_file, description in demos:
        if os.path.exists(script_file):
            cmd = [sys.executable, "src/generate_video.py", script_file, output_file]
            if run_command(cmd, description):
                success_count += 1
        else:
            print(f"⚠️  Warning: Script file not found: {script_file}")
    
    print(f"\n📊 Results: {success_count}/{len(demos)} demos generated successfully")
    
    if success_count > 0:
        print(f"\n🎉 Generated videos are in the 'output' directory:")
        for file in os.listdir("output"):
            if file.endswith(".mp4"):
                print(f"   📹 {file}")
    
    print(f"\n💡 To create your own video:")
    print(f"   python3 src/generate_video.py your_script.json")

if __name__ == "__main__":
    main()