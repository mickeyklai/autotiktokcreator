"""
Script parser and validator for TikTok video generator.
Handles JSON input validation and provides default values.
"""

import json
import os
from typing import Dict, List, Optional, Any
from pathlib import Path

class ScriptValidator:
    """Validates and processes JSON video scripts."""
    
    def __init__(self):
        self.default_output = {
            "size": "1080x1920",
            "fps": 60,
            "format": "mp4",
            "audioMix": "normalize"
        }
        
        self.valid_text_positions = ["bottom", "center", "top"]
        self.valid_text_effects = ["fade-in", "shake", "bounce", "pop-in", "zoom-in", "slide-in"]
        self.valid_transitions = ["fade", "slide-left", "slide-right", "zoom", "none"]
    
    def load_script(self, script_path: str) -> Dict[str, Any]:
        """Load and validate JSON script from file."""
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                script = json.load(f)
            return self.validate_script(script)
        except FileNotFoundError:
            raise FileNotFoundError(f"Script file not found: {script_path}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in script file: {e}")
    
    def validate_script(self, script: Dict[str, Any]) -> Dict[str, Any]:
        """Validate script structure and apply defaults."""
        validated_script = script.copy()
        
        # Validate required fields
        if "scenes" not in script or not script["scenes"]:
            raise ValueError("Script must contain at least one scene")
        
        # Apply defaults for output settings
        if "output" not in validated_script:
            validated_script["output"] = self.default_output.copy()
        else:
            for key, default_value in self.default_output.items():
                if key not in validated_script["output"]:
                    validated_script["output"][key] = default_value
        
        # Validate scenes
        validated_script["scenes"] = [self.validate_scene(scene, i) 
                                    for i, scene in enumerate(script["scenes"])]
        
        return validated_script
    
    def validate_scene(self, scene: Dict[str, Any], scene_index: int) -> Dict[str, Any]:
        """Validate individual scene and apply defaults."""
        validated_scene = scene.copy()
        
        # Check that scene has either video or image
        if "video" not in scene and "image" not in scene:
            raise ValueError(f"Scene {scene_index} must have either 'video' or 'image'")
        
        # Apply defaults
        defaults = {
            "textPosition": "bottom",
            "textEffect": "fade-in",
            "duration": 3,
            "transition": "fade"
        }
        
        for key, default_value in defaults.items():
            if key not in validated_scene:
                validated_scene[key] = default_value
        
        # Validate enum values
        if validated_scene["textPosition"] not in self.valid_text_positions:
            print(f"Warning: Invalid textPosition '{validated_scene['textPosition']}' in scene {scene_index}, using 'bottom'")
            validated_scene["textPosition"] = "bottom"
        
        if validated_scene["textEffect"] not in self.valid_text_effects:
            print(f"Warning: Invalid textEffect '{validated_scene['textEffect']}' in scene {scene_index}, using 'fade-in'")
            validated_scene["textEffect"] = "fade-in"
        
        if validated_scene["transition"] not in self.valid_transitions:
            print(f"Warning: Invalid transition '{validated_scene['transition']}' in scene {scene_index}, using 'fade'")
            validated_scene["transition"] = "fade"
        
        # Validate file paths
        if "video" in scene:
            validated_scene["video"] = self._validate_file_path(scene["video"], f"Scene {scene_index} video")
        
        if "image" in scene:
            validated_scene["image"] = self._validate_file_path(scene["image"], f"Scene {scene_index} image")
        
        if "sound" in scene:
            validated_scene["sound"] = self._validate_file_path(scene["sound"], f"Scene {scene_index} sound")
        
        return validated_scene
    
    def _validate_file_path(self, file_path: str, context: str) -> str:
        """Validate that a file exists and return normalized path."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"{context}: File not found - {file_path}")
        return str(Path(file_path).resolve())
    
    def get_output_dimensions(self, script: Dict[str, Any]) -> tuple:
        """Extract output dimensions as (width, height) tuple."""
        size = script["output"]["size"]
        try:
            width, height = map(int, size.split('x'))
            return (width, height)
        except ValueError:
            raise ValueError(f"Invalid size format: {size}. Expected format: 'WIDTHxHEIGHT'")


def load_and_validate_script(script_path: str) -> Dict[str, Any]:
    """Convenience function to load and validate a script."""
    validator = ScriptValidator()
    return validator.load_script(script_path)


if __name__ == "__main__":
    # Test the validator with a sample script
    sample_script = {
        "title": "Test Video",
        "scenes": [
            {
                "video": "test.mp4",
                "text": "Hello World!",
                "duration": 5
            }
        ]
    }
    
    validator = ScriptValidator()
    try:
        validated = validator.validate_script(sample_script)
        print("Sample script validation successful!")
        print(json.dumps(validated, indent=2))
    except Exception as e:
        print(f"Validation error: {e}")