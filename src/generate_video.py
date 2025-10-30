#!/usr/bin/env python3
"""
Main TikTok Video Generator Script

This script takes a JSON configuration file and generates a high-quality 
1080x1920 MP4 video ready for TikTok upload.

Usage:
    python generate_video.py <script.json>
    
Example:
    python generate_video.py examples/sample_script.json
"""

import sys
import os
import json
import tempfile
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

# Import our custom modules
from script_validator import load_and_validate_script, ScriptValidator
from video_processor import VideoProcessor
from text_effects import TextEffects
from audio_processor import AudioProcessor
from transitions import TransitionEffects

# MoviePy imports
from moviepy.editor import (
    VideoFileClip, ImageClip, CompositeVideoClip, 
    concatenate_videoclips, ColorClip, VideoClip,
    concatenate_audioclips
)

class TikTokVideoGenerator:
    """Main class for generating TikTok videos from JSON scripts."""
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Initialize processors
        self.validator = ScriptValidator()
        self.video_processor = VideoProcessor()
        self.text_effects = TextEffects()
        self.audio_processor = AudioProcessor()
        self.transitions = TransitionEffects()
        
        # Temporary files for TTS
        self.temp_files = []
    
    def generate_video(self, script_path: str, output_filename: str = "final_output.mp4") -> str:
        """Generate video from script and return output path."""
        try:
            # Load and validate script
            print("📋 Loading and validating script...")
            script = load_and_validate_script(script_path)
            print(f"✅ Script validated with {len(script['scenes'])} scenes")
            
            # Get output settings
            output_settings = script['output']
            target_size = self.validator.get_output_dimensions(script)
            fps = output_settings.get('fps', 60)
            
            # Update processors with target size
            self.video_processor = VideoProcessor(target_size)
            self.text_effects = TextEffects(target_size)
            self.transitions = TransitionEffects(target_size)
            
            # Process scenes
            print("🎬 Processing scenes...")
            scene_clips = []
            scene_audio_clips = []
            transitions = []
            
            for i, scene in enumerate(script['scenes']):
                print(f"  Processing scene {i+1}/{len(script['scenes'])}...")
                
                # Create video clip for scene
                video_clip = self._create_scene_video_clip(scene)
                scene_clips.append(video_clip)
                
                # Process audio for scene
                scene_audio = self._create_scene_audio(scene, video_clip.duration)
                scene_audio_clips.append(scene_audio)
                
                # Store transition type (except for last scene)
                if i < len(script['scenes']) - 1:
                    transitions.append(scene.get('transition', 'fade'))
            
            # Apply transitions between scenes
            print("🔄 Applying transitions...")
            if len(scene_clips) > 1:
                # For now, use simple concatenation with fade transitions
                processed_clips = []
                for i, clip in enumerate(scene_clips):
                    if i > 0:
                        # Apply fade transition
                        clip = clip.crossfadein(0.5)
                    if i < len(scene_clips) - 1:
                        clip = clip.crossfadeout(0.5)
                    processed_clips.append(clip)
                
                final_video = concatenate_videoclips(processed_clips)
            else:
                final_video = scene_clips[0]
            
            # Process background music
            background_music = None
            if 'backgroundMusic' in script:
                print("🎵 Processing background music...")
                try:
                    background_music = self.audio_processor.create_background_music_track(
                        script['backgroundMusic'], final_video.duration
                    )
                except Exception as e:
                    print(f"⚠️  Warning: Could not load background music: {e}")
            
            # Mix all audio
            print("🔊 Mixing audio...")
            final_audio = self._mix_final_audio(scene_audio_clips, background_music, final_video.duration)
            
            # Set final audio to video
            if final_audio:
                final_video = final_video.set_audio(final_audio)
            
            # Export video
            output_path = self.output_dir / output_filename
            print(f"💾 Exporting video to {output_path}...")
            
            # Export with high quality settings
            final_video.write_videofile(
                str(output_path),
                fps=fps,
                codec='libx264',
                audio_codec='aac',
                temp_audiofile='temp-audio.m4a',
                remove_temp=True,
                verbose=False,
                logger=None
            )
            
            print(f"🎉 Video generated successfully: {output_path}")
            print(f"📊 Final video stats:")
            print(f"   Duration: {final_video.duration:.2f}s")
            print(f"   Resolution: {final_video.w}x{final_video.h}")
            print(f"   FPS: {fps}")
            
            # Clean up
            self._cleanup()
            
            return str(output_path)
            
        except Exception as e:
            self._cleanup()
            print(f"❌ Error generating video: {e}")
            raise
    
    def _create_scene_video_clip(self, scene: Dict[str, Any]) -> VideoClip:
        """Create a video clip for a single scene."""
        duration = scene.get('duration', 3)
        
        # Load background video or image
        if 'video' in scene:
            background = self.video_processor.load_video_clip(scene['video'], duration)
        elif 'image' in scene:
            background = self.video_processor.load_image_clip(scene['image'], duration)
        else:
            # Fallback to solid color
            background = self.video_processor.create_solid_color_clip((0, 0, 0), duration)
        
        # Apply Ken Burns effect to images
        if 'image' in scene:
            background = self.video_processor.apply_ken_burns_effect(background)
        
        clips_to_composite = [background]
        
        # Add text overlay if specified
        if 'text' in scene and scene['text']:
            text_clip = self.text_effects.create_text_clip(
                scene['text'],
                duration,
                scene.get('textPosition', 'bottom'),
                scene.get('textEffect', 'fade-in')
            )
            clips_to_composite.append(text_clip)
        
        # Create composite video
        if len(clips_to_composite) == 1:
            return clips_to_composite[0]
        else:
            return CompositeVideoClip(clips_to_composite, size=background.size)
    
    def _create_scene_audio(self, scene: Dict[str, Any], duration: float) -> Optional[Any]:
        """Create audio for a single scene."""
        # Generate TTS if voiceover is specified
        if 'voiceover' in scene and scene['voiceover']:
            tts_path = self._generate_tts_audio(scene['voiceover'])
            if tts_path:
                scene['voiceover_audio'] = tts_path
        
        # Mix scene audio (effects, voiceover)
        return self.audio_processor.mix_scene_audio(scene, duration)
    
    def _generate_tts_audio(self, text: str) -> Optional[str]:
        """Generate TTS audio for voiceover."""
        try:
            # Create temporary file
            temp_file = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
            temp_file.close()
            
            # Generate TTS
            result = self.audio_processor.generate_tts_audio(text, temp_file.name)
            if result:
                self.temp_files.append(temp_file.name)
                return temp_file.name
            else:
                os.unlink(temp_file.name)
                return None
                
        except Exception as e:
            print(f"Warning: TTS generation failed: {e}")
            return None
    
    def _mix_final_audio(self, scene_audios: List[Any], background_music: Optional[Any], 
                        total_duration: float) -> Optional[Any]:
        """Mix all audio components into final audio track."""
        try:
            # Filter out None audio clips
            valid_scene_audios = [audio for audio in scene_audios if audio is not None]
            
            if not valid_scene_audios and not background_music:
                return None
            
            # Concatenate scene audio clips
            if valid_scene_audios:
                if len(valid_scene_audios) == 1:
                    scene_audio = valid_scene_audios[0]
                else:
                    scene_audio = concatenate_audioclips(valid_scene_audios)
            else:
                scene_audio = None
            
            # Mix with background music
            if background_music and scene_audio:
                from moviepy.editor import CompositeAudioClip
                mixed_audio = CompositeAudioClip([background_music, scene_audio])
            elif background_music:
                mixed_audio = background_music
            elif scene_audio:
                mixed_audio = scene_audio
            else:
                return None
            
            # Normalize audio levels
            mixed_audio = self.audio_processor.normalize_audio_levels(mixed_audio)
            
            return mixed_audio
            
        except Exception as e:
            print(f"Warning: Audio mixing failed: {e}")
            return None
    
    def _cleanup(self):
        """Clean up temporary files."""
        for temp_file in self.temp_files:
            try:
                if os.path.exists(temp_file):
                    os.unlink(temp_file)
            except Exception as e:
                print(f"Warning: Could not delete temp file {temp_file}: {e}")
        self.temp_files.clear()


def main():
    """Main function for command-line usage."""
    if len(sys.argv) < 2:
        print("Usage: python generate_video.py <script.json> [output_filename]")
        print("\nExample:")
        print("  python generate_video.py examples/sample_script.json")
        print("  python generate_video.py script.json my_video.mp4")
        sys.exit(1)
    
    script_path = sys.argv[1]
    output_filename = sys.argv[2] if len(sys.argv) > 2 else "final_output.mp4"
    
    if not os.path.exists(script_path):
        print(f"Error: Script file not found: {script_path}")
        sys.exit(1)
    
    # Generate timestamp for unique filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if output_filename == "final_output.mp4":
        output_filename = f"final_output_{timestamp}.mp4"
    
    generator = TikTokVideoGenerator()
    
    try:
        output_path = generator.generate_video(script_path, output_filename)
        print(f"\n🎊 Success! Your TikTok video is ready: {output_path}")
        
    except KeyboardInterrupt:
        print("\n⏹️  Video generation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Failed to generate video: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()