"""
Text effects and animations for TikTok video generator.
Handles animated text overlays with various effects and emoji support.
"""

import math
from typing import Tuple, Callable, Optional, List
from moviepy.editor import TextClip, CompositeVideoClip
from moviepy.video.fx.resize import resize
import numpy as np

class TextEffects:
    """Handles text overlay creation and animation effects."""
    
    def __init__(self, target_size: Tuple[int, int] = (1080, 1920)):
        self.target_width, self.target_height = target_size
        
        # Default text styling
        self.default_font_size = 80
        self.default_font = 'Arial-Bold'  # Cross-platform font
        self.default_color = 'white'
        self.default_stroke_color = 'black'
        self.default_stroke_width = 3
    
    def create_text_clip(self, text: str, duration: float, position: str = "bottom", 
                        effect: str = "fade-in", font_size: Optional[int] = None,
                        color: str = None, stroke_color: str = None) -> TextClip:
        """Create an animated text clip with specified effect."""
        
        # Use defaults if not specified
        font_size = font_size or self.default_font_size
        color = color or self.default_color
        stroke_color = stroke_color or self.default_stroke_color
        
        # Create base text clip
        try:
            txt_clip = TextClip(
                text,
                fontsize=font_size,
                color=color,
                font=self.default_font,
                stroke_color=stroke_color,
                stroke_width=self.default_stroke_width
            ).set_duration(duration)
        except Exception:
            # Fallback to a more basic font if Arial-Bold is not available
            txt_clip = TextClip(
                text,
                fontsize=font_size,
                color=color,
                stroke_color=stroke_color,
                stroke_width=self.default_stroke_width
            ).set_duration(duration)
        
        # Position the text
        txt_clip = self._position_text(txt_clip, position)
        
        # Apply animation effect
        animated_clip = self._apply_text_effect(txt_clip, effect)
        
        return animated_clip
    
    def _position_text(self, clip: TextClip, position: str) -> TextClip:
        """Position text on the screen."""
        margin = 100  # Margin from edges
        
        if position == "top":
            return clip.set_position(('center', margin))
        elif position == "center":
            return clip.set_position('center')
        elif position == "bottom":
            return clip.set_position(('center', self.target_height - clip.h - margin))
        else:
            # Default to bottom
            return clip.set_position(('center', self.target_height - clip.h - margin))
    
    def _apply_text_effect(self, clip: TextClip, effect: str) -> TextClip:
        """Apply animation effect to text clip."""
        if effect == "fade-in":
            return self._fade_in_effect(clip)
        elif effect == "shake":
            return self._shake_effect(clip)
        elif effect == "bounce":
            return self._bounce_effect(clip)
        elif effect == "pop-in":
            return self._pop_in_effect(clip)
        elif effect == "zoom-in":
            return self._zoom_in_effect(clip)
        elif effect == "slide-in":
            return self._slide_in_effect(clip)
        else:
            # Default to fade-in
            return self._fade_in_effect(clip)
    
    def _fade_in_effect(self, clip: TextClip) -> TextClip:
        """Apply fade-in effect to text."""
        fade_duration = min(0.5, clip.duration / 3)
        return clip.crossfadein(fade_duration)
    
    def _shake_effect(self, clip: TextClip) -> TextClip:
        """Apply shake effect to text."""
        shake_amplitude = 10
        shake_frequency = 8
        
        def shake_position(t):
            base_pos = clip.pos(t)
            if isinstance(base_pos, str) and base_pos == 'center':
                base_x = (self.target_width - clip.w) // 2
                base_y = (self.target_height - clip.h) // 2
            else:
                base_x, base_y = base_pos
            
            # Add shake offset
            shake_x = shake_amplitude * math.sin(2 * math.pi * shake_frequency * t)
            shake_y = shake_amplitude * math.cos(2 * math.pi * shake_frequency * t) * 0.5
            
            return (base_x + shake_x, base_y + shake_y)
        
        return clip.set_position(shake_position)
    
    def _bounce_effect(self, clip: TextClip) -> TextClip:
        """Apply bounce effect to text."""
        bounce_height = 50
        bounce_frequency = 2
        
        def bounce_position(t):
            base_pos = clip.pos(t)
            if isinstance(base_pos, str) and base_pos == 'center':
                base_x = (self.target_width - clip.w) // 2
                base_y = (self.target_height - clip.h) // 2
            else:
                base_x, base_y = base_pos
            
            # Add bounce offset (only vertical)
            bounce_offset = abs(bounce_height * math.sin(2 * math.pi * bounce_frequency * t))
            
            return (base_x, base_y - bounce_offset)
        
        return clip.set_position(bounce_position)
    
    def _pop_in_effect(self, clip: TextClip) -> TextClip:
        """Apply pop-in effect to text (scale animation)."""
        pop_duration = min(0.3, clip.duration / 4)
        
        def scale_function(t):
            if t < pop_duration:
                # Scale from 0.3 to 1.2 to 1.0 (elastic effect)
                progress = t / pop_duration
                if progress < 0.7:
                    scale = 0.3 + (1.2 - 0.3) * (progress / 0.7)
                else:
                    scale = 1.2 - (1.2 - 1.0) * ((progress - 0.7) / 0.3)
                return scale
            else:
                return 1.0
        
        return clip.resize(scale_function)
    
    def _zoom_in_effect(self, clip: TextClip) -> TextClip:
        """Apply zoom-in effect to text."""
        zoom_duration = min(0.5, clip.duration / 3)
        
        def scale_function(t):
            if t < zoom_duration:
                progress = t / zoom_duration
                return 0.5 + 0.5 * progress  # Scale from 0.5 to 1.0
            else:
                return 1.0
        
        return clip.resize(scale_function).crossfadein(zoom_duration * 0.5)
    
    def _slide_in_effect(self, clip: TextClip) -> TextClip:
        """Apply slide-in effect to text."""
        slide_duration = min(0.4, clip.duration / 4)
        
        def slide_position(t):
            base_pos = clip.pos(t)
            if isinstance(base_pos, str) and base_pos == 'center':
                final_x = (self.target_width - clip.w) // 2
                final_y = (self.target_height - clip.h) // 2
            else:
                final_x, final_y = base_pos
            
            if t < slide_duration:
                # Slide in from the right
                progress = t / slide_duration
                # Easing function for smooth animation
                eased_progress = 1 - (1 - progress) ** 3
                current_x = self.target_width + (final_x - self.target_width) * eased_progress
                return (current_x, final_y)
            else:
                return (final_x, final_y)
        
        return clip.set_position(slide_position)
    
    def create_multi_line_text(self, lines: List[str], duration: float, 
                             position: str = "bottom", effect: str = "fade-in",
                             line_spacing: int = 20) -> CompositeVideoClip:
        """Create multi-line text with staggered animation."""
        text_clips = []
        delay_per_line = 0.1  # Delay between line animations
        
        for i, line in enumerate(lines):
            # Create individual line clip
            line_clip = self.create_text_clip(
                line, 
                duration - (i * delay_per_line), 
                position, 
                effect,
                font_size=self.default_font_size - 10  # Slightly smaller for multi-line
            )
            
            # Adjust position for multi-line layout
            if position == "center":
                total_height = len(lines) * (self.default_font_size + line_spacing)
                start_y = (self.target_height - total_height) // 2
                y_pos = start_y + i * (self.default_font_size + line_spacing)
                line_clip = line_clip.set_position(('center', y_pos))
            
            # Add delay for staggered effect
            line_clip = line_clip.set_start(i * delay_per_line)
            text_clips.append(line_clip)
        
        return CompositeVideoClip(text_clips, size=(self.target_width, self.target_height))
    
    def add_text_shadow(self, clip: TextClip, shadow_offset: Tuple[int, int] = (5, 5),
                       shadow_color: str = 'black', shadow_opacity: float = 0.7) -> CompositeVideoClip:
        """Add a shadow effect to text."""
        # Create shadow clip
        shadow_clip = clip.copy()
        
        # Position shadow with offset
        original_pos = clip.pos(0)
        if isinstance(original_pos, str):
            if original_pos == 'center':
                shadow_pos = ((self.target_width - clip.w) // 2 + shadow_offset[0],
                            (self.target_height - clip.h) // 2 + shadow_offset[1])
            else:
                shadow_pos = shadow_offset
        else:
            shadow_pos = (original_pos[0] + shadow_offset[0], original_pos[1] + shadow_offset[1])
        
        shadow_clip = shadow_clip.set_position(shadow_pos).set_opacity(shadow_opacity)
        
        return CompositeVideoClip([shadow_clip, clip], size=(self.target_width, self.target_height))


def test_text_effects():
    """Test function for TextEffects."""
    effects = TextEffects()
    
    # Test basic text creation
    text_clip = effects.create_text_clip("Test Text! 🔥", 3.0, "center", "bounce")
    print(f"Created text clip: duration={text_clip.duration}s")
    
    return text_clip


if __name__ == "__main__":
    # Run basic test
    test_text_effects()