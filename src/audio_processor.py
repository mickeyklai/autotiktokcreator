"""
Audio processing and mixing utilities for TikTok video generator.
Handles sound effects, background music, and audio normalization.
"""

import os
from typing import List, Optional, Dict, Any
from moviepy.editor import AudioFileClip, CompositeAudioClip, concatenate_audioclips
from moviepy.audio.fx.audio_fadein import audio_fadein
from moviepy.audio.fx.audio_fadeout import audio_fadeout
from moviepy.audio.fx.audio_normalize import audio_normalize
import numpy as np

class AudioProcessor:
    """Handles audio processing and mixing operations."""
    
    def __init__(self):
        self.default_volume_levels = {
            'background_music': 0.3,  # Lower volume for background
            'sound_effects': 0.7,     # Medium volume for effects
            'voiceover': 0.9          # Higher volume for voice
        }
    
    def load_audio_clip(self, audio_path: str, duration: Optional[float] = None,
                       volume: float = 1.0, fade_in: float = 0.0, 
                       fade_out: float = 0.0) -> AudioFileClip:
        """Load and process an audio clip."""
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        audio = AudioFileClip(audio_path)
        
        # Adjust volume
        if volume != 1.0:
            audio = audio.volumex(volume)
        
        # Set duration if specified
        if duration:
            if duration < audio.duration:
                audio = audio.subclip(0, duration)
            elif duration > audio.duration:
                # Loop audio to match desired duration
                loops_needed = int(np.ceil(duration / audio.duration))
                audio = concatenate_audioclips([audio] * loops_needed).subclip(0, duration)
        
        # Apply fade effects
        if fade_in > 0:
            audio = audio_fadein(audio, fade_in)
        if fade_out > 0:
            audio = audio_fadeout(audio, fade_out)
        
        return audio
    
    def create_background_music_track(self, music_path: str, total_duration: float,
                                    volume: float = None) -> AudioFileClip:
        """Create a background music track for the entire video."""
        if not os.path.exists(music_path):
            raise FileNotFoundError(f"Background music file not found: {music_path}")
        
        volume = volume or self.default_volume_levels['background_music']
        
        # Load and loop background music
        bg_music = self.load_audio_clip(
            music_path, 
            duration=total_duration,
            volume=volume,
            fade_in=1.0,
            fade_out=2.0
        )
        
        return bg_music
    
    def mix_scene_audio(self, scene_config: Dict[str, Any], scene_duration: float,
                       background_music: Optional[AudioFileClip] = None) -> AudioFileClip:
        """Mix audio for a single scene (sound effects + background music + voiceover)."""
        audio_tracks = []
        
        # Add background music if provided
        if background_music:
            scene_bg = background_music.subclip(0, scene_duration)
            audio_tracks.append(scene_bg)
        
        # Add sound effect if specified
        if "sound" in scene_config:
            try:
                sound_effect = self.load_audio_clip(
                    scene_config["sound"],
                    duration=scene_duration,
                    volume=self.default_volume_levels['sound_effects'],
                    fade_in=0.1,
                    fade_out=0.1
                )
                audio_tracks.append(sound_effect)
            except FileNotFoundError as e:
                print(f"Warning: {e}")
        
        # Add voiceover if specified (from TTS or file)
        if "voiceover_audio" in scene_config:
            voiceover = self.load_audio_clip(
                scene_config["voiceover_audio"],
                volume=self.default_volume_levels['voiceover']
            )
            
            # Ensure voiceover fits within scene duration
            if voiceover.duration > scene_duration:
                voiceover = voiceover.subclip(0, scene_duration)
            
            audio_tracks.append(voiceover)
        
        # Mix all audio tracks
        if audio_tracks:
            if len(audio_tracks) == 1:
                mixed_audio = audio_tracks[0]
            else:
                mixed_audio = CompositeAudioClip(audio_tracks)
            
            return mixed_audio
        else:
            # Return silent audio if no audio tracks
            return None
    
    def normalize_audio_levels(self, audio_clip: AudioFileClip) -> AudioFileClip:
        """Normalize audio levels to prevent clipping and ensure consistent volume."""
        try:
            # Apply audio normalization
            normalized_audio = audio_normalize(audio_clip)
            return normalized_audio
        except Exception as e:
            print(f"Warning: Audio normalization failed: {e}")
            return audio_clip
    
    def create_crossfade_transition(self, audio1: AudioFileClip, audio2: AudioFileClip,
                                  crossfade_duration: float = 1.0) -> AudioFileClip:
        """Create a crossfade transition between two audio clips."""
        if crossfade_duration >= min(audio1.duration, audio2.duration):
            crossfade_duration = min(audio1.duration, audio2.duration) * 0.5
        
        # Fade out the first audio
        audio1_faded = audio_fadeout(audio1, crossfade_duration)
        
        # Fade in the second audio
        audio2_faded = audio_fadein(audio2, crossfade_duration)
        
        # Overlap the audio clips
        audio2_delayed = audio2_faded.set_start(audio1.duration - crossfade_duration)
        
        return CompositeAudioClip([audio1_faded, audio2_delayed])
    
    def apply_audio_effects(self, audio: AudioFileClip, effects: List[str]) -> AudioFileClip:
        """Apply various audio effects to a clip."""
        processed_audio = audio
        
        for effect in effects:
            if effect == "normalize":
                processed_audio = self.normalize_audio_levels(processed_audio)
            elif effect == "fade_in":
                processed_audio = audio_fadein(processed_audio, 0.5)
            elif effect == "fade_out":
                processed_audio = audio_fadeout(processed_audio, 0.5)
            elif effect == "boost":
                processed_audio = processed_audio.volumex(1.2)
            elif effect == "reduce":
                processed_audio = processed_audio.volumex(0.8)
        
        return processed_audio
    
    def generate_tts_audio(self, text: str, output_path: str, language: str = 'en') -> str:
        """Generate Text-to-Speech audio from text."""
        try:
            from gtts import gTTS
            
            # Create TTS object
            tts = gTTS(text=text, lang=language, slow=False)
            
            # Save audio file
            tts.save(output_path)
            
            return output_path
        except ImportError:
            print("Warning: gTTS not available. Install with: pip install gtts")
            return None
        except Exception as e:
            print(f"Warning: TTS generation failed: {e}")
            return None
    
    def analyze_audio_levels(self, audio: AudioFileClip) -> Dict[str, float]:
        """Analyze audio levels and return statistics."""
        try:
            # Get audio array
            audio_array = audio.to_soundarray(fps=22050)
            
            # Calculate statistics
            if len(audio_array.shape) > 1:
                # Stereo - average channels
                audio_mono = np.mean(audio_array, axis=1)
            else:
                # Mono
                audio_mono = audio_array
            
            rms_level = np.sqrt(np.mean(audio_mono ** 2))
            peak_level = np.max(np.abs(audio_mono))
            
            return {
                'rms_level': float(rms_level),
                'peak_level': float(peak_level),
                'duration': audio.duration
            }
        except Exception as e:
            print(f"Warning: Audio analysis failed: {e}")
            return {'rms_level': 0.0, 'peak_level': 0.0, 'duration': audio.duration}
    
    def create_silent_audio(self, duration: float) -> AudioFileClip:
        """Create a silent audio clip of specified duration."""
        # Create a small silent audio array
        fps = 22050
        frames = int(fps * duration)
        silent_array = np.zeros((frames, 2))  # Stereo silence
        
        # Create AudioFileClip from array
        from moviepy.audio.AudioClip import AudioArrayClip
        return AudioArrayClip(silent_array, fps=fps)


def test_audio_processor():
    """Test function for AudioProcessor."""
    processor = AudioProcessor()
    
    # Test silent audio creation
    silent_audio = processor.create_silent_audio(3.0)
    print(f"Created silent audio: duration={silent_audio.duration}s")
    
    # Test audio analysis
    stats = processor.analyze_audio_levels(silent_audio)
    print(f"Audio stats: {stats}")
    
    return silent_audio


if __name__ == "__main__":
    # Run basic test
    test_audio_processor()