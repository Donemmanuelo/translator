#!/usr/bin/env python3
"""
Create a simple test video with English narration for testing the movie translator
"""

from moviepy.editor import ColorClip, CompositeVideoClip, TextClip, AudioFileClip
from gtts import gTTS
import tempfile
import os

def create_test_video():
    # Text to be spoken
    text = """Hello, this is a test video for the movie translator application. 
    This application can translate movies from one language to another automatically. 
    It uses advanced speech recognition and text-to-speech technology. 
    Thank you for testing this application."""
    
    print("Creating test video...")
    
    # Generate speech audio
    print("Generating speech...")
    tts = gTTS(text=text, lang='en', slow=False)
    audio_file = tempfile.mktemp(suffix='.mp3')
    tts.save(audio_file)
    
    # Load audio and get duration
    audio = AudioFileClip(audio_file)
    duration = audio.duration
    
    # Create a blue background video clip
    print("Creating video clip...")
    video = ColorClip(size=(640, 480), color=(70, 130, 180), duration=duration)
    
    # Create text overlay
    try:
        txt_clip = TextClip("Movie Translator\nTest Video", 
                           fontsize=50, 
                           color='white', 
                           font='Arial',
                           size=(600, 200),
                           method='caption')
        txt_clip = txt_clip.set_position('center').set_duration(duration)
        
        # Composite video with text
        final_video = CompositeVideoClip([video, txt_clip])
    except:
        print("Warning: Could not add text overlay. Creating video without text.")
        final_video = video
    
    # Add audio to video
    final_video = final_video.set_audio(audio)
    
    # Save the video
    output_file = "test_video_english.mp4"
    print(f"Saving video to {output_file}...")
    final_video.write_videofile(
        output_file,
        fps=24,  # Add FPS parameter
        codec='libx264',
        audio_codec='aac',
        temp_audiofile='temp-audio.m4a',
        remove_temp=True,
        verbose=False,
        logger=None
    )
    
    # Cleanup
    os.remove(audio_file)
    audio.close()
    final_video.close()
    
    print(f"\n✓ Test video created successfully: {output_file}")
    print(f"  Duration: {duration:.1f} seconds")
    print("\nYou can now test the translator with:")
    print(f"  python movie_translator.py -i {output_file} -o translated_video.mp4 -t es")
    print("\nOr with subtitles:")
    print(f"  python movie_translator.py -i {output_file} -o translated_video.mp4 -t fr --subtitles")

if __name__ == "__main__":
    create_test_video()
