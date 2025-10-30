"""
Scene transition effects for TikTok video generator.
Handles smooth transitions between video scenes.
"""

from typing import List, Callable, Tuple
from moviepy.editor import VideoClip, CompositeVideoClip, concatenate_videoclips
from moviepy.video.fx.fadeout import fadeout
from moviepy.video.fx.fadein import fadein
import numpy as np
import math

class TransitionEffects:
    """Handles transition effects between video scenes."""
    
    def __init__(self, target_size: Tuple[int, int] = (1080, 1920)):
        self.target_width, self.target_height = target_size
    
    def apply_transition(self, clip1: VideoClip, clip2: VideoClip, 
                        transition_type: str, duration: float = 1.0) -> VideoClip:
        """Apply transition effect between two clips."""
        
        # Ensure transition duration doesn't exceed clip durations
        max_transition = min(clip1.duration, clip2.duration, duration)
        transition_duration = min(max_transition, 2.0)  # Cap at 2 seconds
        
        if transition_type == "fade":
            return self._fade_transition(clip1, clip2, transition_duration)
        elif transition_type == "slide-left":
            return self._slide_transition(clip1, clip2, transition_duration, direction="left")
        elif transition_type == "slide-right":
            return self._slide_transition(clip1, clip2, transition_duration, direction="right")
        elif transition_type == "slide-up":
            return self._slide_transition(clip1, clip2, transition_duration, direction="up")
        elif transition_type == "slide-down":
            return self._slide_transition(clip1, clip2, transition_duration, direction="down")
        elif transition_type == "zoom":
            return self._zoom_transition(clip1, clip2, transition_duration)
        elif transition_type == "wipe":
            return self._wipe_transition(clip1, clip2, transition_duration)
        elif transition_type == "push":
            return self._push_transition(clip1, clip2, transition_duration)
        elif transition_type == "none":
            return concatenate_videoclips([clip1, clip2])
        else:
            # Default to fade
            return self._fade_transition(clip1, clip2, transition_duration)
    
    def _fade_transition(self, clip1: VideoClip, clip2: VideoClip, duration: float) -> VideoClip:
        """Create a crossfade transition between clips."""
        # Fade out the first clip
        clip1_faded = fadeout(clip1, duration)
        
        # Fade in the second clip and set it to start during the fade
        clip2_faded = fadein(clip2, duration).set_start(clip1.duration - duration)
        
        # Composite the clips
        return CompositeVideoClip([clip1_faded, clip2_faded])
    
    def _slide_transition(self, clip1: VideoClip, clip2: VideoClip, 
                         duration: float, direction: str) -> VideoClip:
        """Create a sliding transition between clips."""
        
        def get_slide_position(t, direction, clip_duration):
            progress = t / duration
            eased_progress = self._ease_in_out_cubic(progress)
            
            if direction == "left":
                return (-self.target_width * eased_progress, 0)
            elif direction == "right":
                return (self.target_width * eased_progress, 0)
            elif direction == "up":
                return (0, -self.target_height * eased_progress)
            elif direction == "down":
                return (0, self.target_height * eased_progress)
            else:
                return (0, 0)
        
        # Create the sliding effect
        def slide_effect(t):
            if t < clip1.duration - duration:
                # Before transition - show clip1 normally
                return clip1.get_frame(t)
            elif t < clip1.duration:
                # During transition
                transition_time = t - (clip1.duration - duration)
                clip2_time = transition_time
                
                # Get frames from both clips
                frame1 = clip1.get_frame(t)
                frame2 = clip2.get_frame(clip2_time)
                
                # Calculate positions
                pos1 = get_slide_position(transition_time, direction, duration)
                
                # Opposite direction for clip2
                opposite_direction = {"left": "right", "right": "left", 
                                    "up": "down", "down": "up"}[direction]
                pos2_offset = get_slide_position(transition_time, opposite_direction, duration)
                pos2 = (-pos2_offset[0], -pos2_offset[1])
                
                # Create composite frame
                composite_frame = np.zeros_like(frame1)
                
                # Add clip1 (sliding out)
                self._add_frame_at_position(composite_frame, frame1, pos1)
                
                # Add clip2 (sliding in)
                self._add_frame_at_position(composite_frame, frame2, pos2)
                
                return composite_frame
            else:
                # After transition - show clip2 normally
                return clip2.get_frame(t - clip1.duration)
        
        total_duration = clip1.duration + clip2.duration - duration
        return VideoClip(make_frame=slide_effect, duration=total_duration)
    
    def _zoom_transition(self, clip1: VideoClip, clip2: VideoClip, duration: float) -> VideoClip:
        """Create a zoom transition between clips."""
        
        def zoom_effect(t):
            if t < clip1.duration - duration:
                # Before transition - show clip1 normally
                return clip1.get_frame(t)
            elif t < clip1.duration:
                # During transition
                transition_time = t - (clip1.duration - duration)
                progress = transition_time / duration
                eased_progress = self._ease_in_out_cubic(progress)
                
                # Zoom out clip1
                zoom_out_factor = 1.0 + (0.5 * eased_progress)  # Zoom out to 1.5x
                frame1 = clip1.get_frame(t)
                frame1_zoomed = self._apply_zoom_to_frame(frame1, zoom_out_factor)
                
                # Zoom in clip2
                clip2_time = transition_time
                zoom_in_factor = 2.0 - (1.0 * eased_progress)  # Zoom in from 2x to 1x
                frame2 = clip2.get_frame(clip2_time)
                frame2_zoomed = self._apply_zoom_to_frame(frame2, zoom_in_factor)
                
                # Blend frames
                alpha = eased_progress
                blended_frame = (frame1_zoomed * (1 - alpha) + frame2_zoomed * alpha).astype(np.uint8)
                
                return blended_frame
            else:
                # After transition - show clip2 normally
                return clip2.get_frame(t - clip1.duration)
        
        total_duration = clip1.duration + clip2.duration - duration
        return VideoClip(make_frame=zoom_effect, duration=total_duration)
    
    def _wipe_transition(self, clip1: VideoClip, clip2: VideoClip, duration: float) -> VideoClip:
        """Create a wipe transition between clips."""
        
        def wipe_effect(t):
            if t < clip1.duration - duration:
                return clip1.get_frame(t)
            elif t < clip1.duration:
                transition_time = t - (clip1.duration - duration)
                progress = transition_time / duration
                eased_progress = self._ease_in_out_cubic(progress)
                
                frame1 = clip1.get_frame(t)
                frame2 = clip2.get_frame(transition_time)
                
                # Create wipe mask (horizontal wipe from left to right)
                wipe_position = int(self.target_width * eased_progress)
                
                # Combine frames
                result_frame = frame1.copy()
                result_frame[:, :wipe_position] = frame2[:, :wipe_position]
                
                return result_frame
            else:
                return clip2.get_frame(t - clip1.duration)
        
        total_duration = clip1.duration + clip2.duration - duration
        return VideoClip(make_frame=wipe_effect, duration=total_duration)
    
    def _push_transition(self, clip1: VideoClip, clip2: VideoClip, duration: float) -> VideoClip:
        """Create a push transition (like slide but both clips move together)."""
        
        def push_effect(t):
            if t < clip1.duration - duration:
                return clip1.get_frame(t)
            elif t < clip1.duration:
                transition_time = t - (clip1.duration - duration)
                progress = transition_time / duration
                eased_progress = self._ease_in_out_cubic(progress)
                
                frame1 = clip1.get_frame(t)
                frame2 = clip2.get_frame(transition_time)
                
                # Both clips move left
                offset = int(self.target_width * eased_progress)
                
                result_frame = np.zeros_like(frame1)
                
                # Add clip1 (moving left)
                if offset < self.target_width:
                    result_frame[:, :self.target_width-offset] = frame1[:, offset:]
                
                # Add clip2 (entering from right)
                result_frame[:, self.target_width-offset:] = frame2[:, :offset]
                
                return result_frame
            else:
                return clip2.get_frame(t - clip1.duration)
        
        total_duration = clip1.duration + clip2.duration - duration
        return VideoClip(make_frame=push_effect, duration=total_duration)
    
    def _ease_in_out_cubic(self, t: float) -> float:
        """Cubic easing function for smooth transitions."""
        if t < 0.5:
            return 4 * t * t * t
        else:
            return 1 - pow(-2 * t + 2, 3) / 2
    
    def _add_frame_at_position(self, target_frame: np.ndarray, source_frame: np.ndarray, 
                              position: Tuple[int, int]):
        """Add a source frame to target frame at specified position."""
        x_offset, y_offset = position
        h, w = source_frame.shape[:2]
        th, tw = target_frame.shape[:2]
        
        # Calculate valid regions
        src_x1 = max(0, -x_offset)
        src_y1 = max(0, -y_offset)
        src_x2 = min(w, tw - x_offset)
        src_y2 = min(h, th - y_offset)
        
        dst_x1 = max(0, x_offset)
        dst_y1 = max(0, y_offset)
        dst_x2 = dst_x1 + (src_x2 - src_x1)
        dst_y2 = dst_y1 + (src_y2 - src_y1)
        
        # Copy the valid region
        if src_x2 > src_x1 and src_y2 > src_y1:
            target_frame[dst_y1:dst_y2, dst_x1:dst_x2] = source_frame[src_y1:src_y2, src_x1:src_x2]
    
    def _apply_zoom_to_frame(self, frame: np.ndarray, zoom_factor: float) -> np.ndarray:
        """Apply zoom effect to a frame."""
        h, w = frame.shape[:2]
        
        # Calculate new dimensions
        new_h = int(h / zoom_factor)
        new_w = int(w / zoom_factor)
        
        # Calculate crop region (center crop)
        start_y = (h - new_h) // 2
        start_x = (w - new_w) // 2
        
        # Crop and resize
        cropped = frame[start_y:start_y + new_h, start_x:start_x + new_w]
        
        # Resize back to original dimensions
        from PIL import Image
        pil_image = Image.fromarray(cropped)
        try:
            resized = pil_image.resize((w, h), Image.Resampling.LANCZOS)
        except AttributeError:
            # Fallback for older Pillow versions
            resized = pil_image.resize((w, h), Image.LANCZOS)
        
        return np.array(resized)
    
    def create_transition_sequence(self, clips: List[VideoClip], 
                                 transitions: List[str],
                                 transition_duration: float = 1.0) -> VideoClip:
        """Create a sequence of clips with transitions."""
        if len(clips) == 0:
            raise ValueError("No clips provided")
        
        if len(clips) == 1:
            return clips[0]
        
        # Ensure we have enough transitions
        while len(transitions) < len(clips) - 1:
            transitions.append("fade")  # Default transition
        
        result_clip = clips[0]
        
        for i in range(1, len(clips)):
            transition_type = transitions[i - 1]
            result_clip = self.apply_transition(
                result_clip, 
                clips[i], 
                transition_type, 
                transition_duration
            )
        
        return result_clip


def test_transitions():
    """Test function for TransitionEffects."""
    from video_processor import VideoProcessor
    
    # Create test clips
    processor = VideoProcessor()
    clip1 = processor.create_solid_color_clip((255, 0, 0), 2.0)  # Red
    clip2 = processor.create_solid_color_clip((0, 255, 0), 2.0)  # Green
    
    transitions = TransitionEffects()
    
    # Test fade transition
    result = transitions.apply_transition(clip1, clip2, "fade", 0.5)
    print(f"Created transition: duration={result.duration}s")
    
    return result


if __name__ == "__main__":
    # Run basic test
    test_transitions()