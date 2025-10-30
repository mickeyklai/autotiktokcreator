"""
Video and image processing utilities for TikTok video generator.
Handles loading, resizing, and processing of media assets.
"""

import os
from typing import Tuple, Optional
from moviepy.editor import VideoFileClip, ImageClip, ColorClip
from PIL import Image
import numpy as np

class VideoProcessor:
    """Handles video and image processing operations."""
    
    def __init__(self, target_size: Tuple[int, int] = (1080, 1920)):
        self.target_width, self.target_height = target_size
        self.target_aspect_ratio = self.target_width / self.target_height
    
    def load_video_clip(self, video_path: str, duration: Optional[float] = None) -> VideoFileClip:
        """Load and process a video clip to fit target dimensions."""
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video file not found: {video_path}")
        
        clip = VideoFileClip(video_path)
        
        # Set duration if specified
        if duration and duration < clip.duration:
            clip = clip.subclip(0, duration)
        elif duration and duration > clip.duration:
            # Loop the video to match the desired duration
            loops_needed = int(np.ceil(duration / clip.duration))
            clip = clip.loop(n=loops_needed).subclip(0, duration)
        
        # Resize to fit target dimensions
        processed_clip = self._resize_and_crop(clip)
        
        return processed_clip
    
    def load_image_clip(self, image_path: str, duration: float) -> ImageClip:
        """Load and process an image as a video clip."""
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image file not found: {image_path}")
        
        # Load image and create clip
        clip = ImageClip(image_path, duration=duration)
        
        # Resize to fit target dimensions
        processed_clip = self._resize_and_crop(clip)
        
        return processed_clip
    
    def _resize_and_crop(self, clip):
        """Resize and crop clip to fit target dimensions while maintaining aspect ratio."""
        clip_w, clip_h = clip.w, clip.h
        clip_aspect_ratio = clip_w / clip_h
        
        if clip_aspect_ratio > self.target_aspect_ratio:
            # Clip is wider than target - scale by height and crop width
            new_height = self.target_height
            new_width = int(new_height * clip_aspect_ratio)
            resized_clip = clip.resize(height=new_height)
            
            # Center crop
            x_center = new_width // 2
            target_x_center = self.target_width // 2
            x1 = x_center - target_x_center
            x2 = x1 + self.target_width
            
            cropped_clip = resized_clip.crop(x1=x1, x2=x2)
        else:
            # Clip is taller than target - scale by width and crop height
            new_width = self.target_width
            new_height = int(new_width / clip_aspect_ratio)
            resized_clip = clip.resize(width=new_width)
            
            # Center crop
            y_center = new_height // 2
            target_y_center = self.target_height // 2
            y1 = y_center - target_y_center
            y2 = y1 + self.target_height
            
            cropped_clip = resized_clip.crop(y1=y1, y2=y2)
        
        return cropped_clip
    
    def create_solid_color_clip(self, color: Tuple[int, int, int], duration: float) -> ColorClip:
        """Create a solid color background clip."""
        return ColorClip(
            size=(self.target_width, self.target_height),
            color=color,
            duration=duration
        )
    
    def add_padding_if_needed(self, clip):
        """Add black padding if clip dimensions don't match target exactly."""
        if clip.w != self.target_width or clip.h != self.target_height:
            # Create black background
            background = ColorClip(
                size=(self.target_width, self.target_height),
                color=(0, 0, 0),
                duration=clip.duration
            )
            
            # Center the clip on the background
            x_pos = (self.target_width - clip.w) // 2
            y_pos = (self.target_height - clip.h) // 2
            
            from moviepy.editor import CompositeVideoClip
            return CompositeVideoClip([
                background,
                clip.set_position((x_pos, y_pos))
            ])
        
        return clip
    
    def apply_zoom_effect(self, clip, zoom_factor: float = 1.1, duration_ratio: float = 1.0):
        """Apply a smooth zoom effect to a clip."""
        def zoom_function(t):
            # Smooth zoom from 1.0 to zoom_factor
            progress = t / (clip.duration * duration_ratio)
            current_zoom = 1.0 + (zoom_factor - 1.0) * progress
            return min(current_zoom, zoom_factor)
        
        return clip.resize(zoom_function)
    
    def apply_ken_burns_effect(self, clip, zoom_start: float = 1.0, zoom_end: float = 1.2):
        """Apply Ken Burns (pan and zoom) effect to an image clip."""
        def zoom_function(t):
            progress = t / clip.duration
            return zoom_start + (zoom_end - zoom_start) * progress
        
        def position_function(t):
            progress = t / clip.duration
            # Slight pan movement
            x_offset = int(20 * progress)
            y_offset = int(10 * progress)
            return (x_offset, y_offset)
        
        return clip.resize(zoom_function).set_position(position_function)


def test_video_processor():
    """Test function for VideoProcessor."""
    processor = VideoProcessor()
    
    # Test with a solid color clip
    test_clip = processor.create_solid_color_clip((255, 0, 0), 3.0)
    print(f"Created test clip: {test_clip.w}x{test_clip.h}, duration: {test_clip.duration}s")
    
    return test_clip


if __name__ == "__main__":
    # Run basic test
    test_video_processor()