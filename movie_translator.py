#!/usr/bin/env python3
"""
Movie Language Translator
Translates movie audio from one language to another
"""

import os
import sys
import tempfile
import whisper
import click
from moviepy.editor import VideoFileClip
from googletrans import Translator
from gtts import gTTS
from pydub import AudioSegment
import torch
from tqdm import tqdm
import warnings
warnings.filterwarnings("ignore")


class MovieTranslator:
    def __init__(self, source_lang='auto', target_lang='en'):
        """
        Initialize the Movie Translator
        
        Args:
            source_lang: Source language code (auto for automatic detection)
            target_lang: Target language code for translation
        """
        self.source_lang = source_lang
        self.target_lang = target_lang
        self.translator = Translator()
        
        # Load Whisper model
        print("Loading Whisper model...")
        self.whisper_model = whisper.load_model("base")
        print("Model loaded successfully!")
        
    def extract_audio(self, video_path, output_path=None):
        """
        Extract audio from video file
        
        Args:
            video_path: Path to input video file
            output_path: Path to save extracted audio (optional)
        
        Returns:
            Path to extracted audio file
        """
        print(f"Extracting audio from {video_path}...")
        
        if output_path is None:
            output_path = tempfile.mktemp(suffix='.wav')
            
        video = VideoFileClip(video_path)
        audio = video.audio
        
        if audio is None:
            raise ValueError("No audio track found in the video!")
            
        audio.write_audiofile(output_path, verbose=False, logger=None)
        video.close()
        
        print(f"Audio extracted to {output_path}")
        return output_path
    
    def transcribe_audio(self, audio_path):
        """
        Transcribe audio to text using Whisper
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Tuple of (transcribed_text, detected_language)
        """
        print("Transcribing audio...")
        
        # Transcribe with Whisper
        result = self.whisper_model.transcribe(
            audio_path,
            task="transcribe",
            verbose=False
        )
        
        text = result["text"]
        language = result["language"]
        
        print(f"Detected language: {language}")
        print(f"Transcription complete. Text length: {len(text)} characters")
        
        # Get segments with timestamps for subtitle generation
        segments = result.get("segments", [])
        
        return text, language, segments
    
    def translate_text(self, text, source_lang=None, target_lang=None):
        """
        Translate text from source to target language
        
        Args:
            text: Text to translate
            source_lang: Source language code (optional, uses auto-detect if None)
            target_lang: Target language code (optional, uses instance default if None)
            
        Returns:
            Translated text
        """
        if target_lang is None:
            target_lang = self.target_lang
            
        if source_lang is None:
            source_lang = 'auto'
            
        print(f"Translating from {source_lang} to {target_lang}...")
        
        # Split long text into chunks if necessary
        max_length = 5000
        if len(text) > max_length:
            chunks = [text[i:i+max_length] for i in range(0, len(text), max_length)]
            translated_chunks = []
            
            for chunk in tqdm(chunks, desc="Translating chunks"):
                translation = self.translator.translate(
                    chunk,
                    src=source_lang if source_lang != 'auto' else None,
                    dest=target_lang
                )
                translated_chunks.append(translation.text)
                
            translated_text = ' '.join(translated_chunks)
        else:
            translation = self.translator.translate(
                text,
                src=source_lang if source_lang != 'auto' else None,
                dest=target_lang
            )
            translated_text = translation.text
            
        print(f"Translation complete. Output length: {len(translated_text)} characters")
        return translated_text
    
    def translate_segments(self, segments, source_lang=None, target_lang=None):
        """
        Translate individual segments with timestamps
        
        Args:
            segments: List of segments with timestamps from Whisper
            source_lang: Source language code
            target_lang: Target language code
            
        Returns:
            List of translated segments with timestamps
        """
        if target_lang is None:
            target_lang = self.target_lang
            
        translated_segments = []
        
        print("Translating segments with timestamps...")
        for segment in tqdm(segments, desc="Translating segments"):
            translated_text = self.translate_text(
                segment['text'],
                source_lang=source_lang,
                target_lang=target_lang
            )
            
            translated_segments.append({
                'start': segment['start'],
                'end': segment['end'],
                'text': translated_text
            })
            
        return translated_segments
    
    def text_to_speech(self, text, language=None, output_path=None):
        """
        Convert text to speech
        
        Args:
            text: Text to convert to speech
            language: Language code for TTS
            output_path: Path to save audio file
            
        Returns:
            Path to generated audio file
        """
        if language is None:
            language = self.target_lang
            
        if output_path is None:
            output_path = tempfile.mktemp(suffix='.mp3')
            
        print(f"Generating speech in {language}...")
        
        # Use gTTS for text-to-speech
        tts = gTTS(text=text, lang=language, slow=False)
        tts.save(output_path)
        
        print(f"Speech generated and saved to {output_path}")
        return output_path
    
    def replace_audio_in_video(self, video_path, new_audio_path, output_path):
        """
        Replace audio track in video with new audio
        
        Args:
            video_path: Path to original video
            new_audio_path: Path to new audio file
            output_path: Path to save output video
        """
        print("Replacing audio in video...")
        
        # Load video
        video = VideoFileClip(video_path)
        
        # Load new audio directly with moviepy
        from moviepy.editor import AudioFileClip
        audio_clip = AudioFileClip(new_audio_path)
        
        # Adjust audio duration to match video
        if audio_clip.duration > video.duration:
            audio_clip = audio_clip.subclip(0, video.duration)
        elif audio_clip.duration < video.duration:
            # Loop or pad audio if it's shorter than video
            from moviepy.editor import concatenate_audioclips
            loops_needed = int(video.duration / audio_clip.duration) + 1
            audio_clips = [audio_clip] * loops_needed
            audio_clip = concatenate_audioclips(audio_clips).subclip(0, video.duration)
        
        # Set new audio to video
        final_video = video.set_audio(audio_clip)
        
        # Write output video
        print(f"Saving translated video to {output_path}...")
        final_video.write_videofile(
            output_path,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True,
            verbose=False,
            logger=None
        )
        
        # Cleanup
        video.close()
        audio_clip.close()
        final_video.close()
            
        print(f"Video saved successfully to {output_path}")
    
    def generate_subtitles(self, segments, output_path):
        """
        Generate subtitle file from segments
        
        Args:
            segments: List of segments with timestamps and text
            output_path: Path to save subtitle file
        """
        print(f"Generating subtitles to {output_path}...")
        
        with open(output_path, 'w', encoding='utf-8-sig') as f:
            for i, segment in enumerate(segments, 1):
                # Convert seconds to SRT timestamp format
                start_time = self._seconds_to_srt_time(segment['start'])
                end_time = self._seconds_to_srt_time(segment['end'])
                
                # Write subtitle entry with proper SRT format
                f.write(f"{i}\r\n")
                f.write(f"{start_time} --> {end_time}\r\n")
                f.write(f"{segment['text'].strip()}\r\n\r\n")
                
        print(f"Subtitles saved to {output_path}")
    
    def _seconds_to_srt_time(self, seconds):
        """Convert seconds to SRT timestamp format"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
    
    def _srt_time_to_seconds(self, srt_time):
        """Convert SRT timestamp format to seconds"""
        # Format: HH:MM:SS,mmm
        time_parts = srt_time.replace(',', '.').split(':')
        hours = int(time_parts[0])
        minutes = int(time_parts[1])
        seconds = float(time_parts[2])
        return hours * 3600 + minutes * 60 + seconds
    
    def replace_audio_and_embed_subtitles(self, video_path, new_audio_path, 
                                         subtitle_path, output_path):
        """
        Replace audio track in video and embed subtitles
        
        Args:
            video_path: Path to original video
            new_audio_path: Path to new audio file
            subtitle_path: Path to subtitle file to embed
            output_path: Path to save output video
        """
        print("Replacing audio and embedding subtitles in video...")
        
        # Load video
        video = VideoFileClip(video_path)
        
        # Load new audio
        from moviepy.editor import AudioFileClip, CompositeVideoClip, TextClip
        audio_clip = AudioFileClip(new_audio_path)
        
        # Adjust audio duration to match video
        if audio_clip.duration > video.duration:
            audio_clip = audio_clip.subclip(0, video.duration)
        elif audio_clip.duration < video.duration:
            from moviepy.editor import concatenate_audioclips
            loops_needed = int(video.duration / audio_clip.duration) + 1
            audio_clips = [audio_clip] * loops_needed
            audio_clip = concatenate_audioclips(audio_clips).subclip(0, video.duration)
        
        # Set new audio to video
        video_with_audio = video.set_audio(audio_clip)
        
        # Parse subtitles and create text clips
        from subtitle_translator import SubtitleTranslator
        sub_translator = SubtitleTranslator()
        segments = sub_translator.parse_srt(subtitle_path)
        
        # Create subtitle clips
        subtitle_clips = []
        for segment in segments:
            start_time = self._srt_time_to_seconds(segment['start'])
            end_time = self._srt_time_to_seconds(segment['end'])
            duration = end_time - start_time
            
            # Create text clip
            txt_clip = TextClip(
                segment['text'],
                fontsize=24,
                color='white',
                stroke_color='black',
                stroke_width=1,
                font='Arial',
                method='caption',
                size=(video.w * 0.9, None),
                align='center'
            ).set_position(('center', 'bottom')).set_start(start_time).set_duration(duration)
            
            subtitle_clips.append(txt_clip)
        
        # Composite video with subtitles
        final_video = CompositeVideoClip([video_with_audio] + subtitle_clips)
        
        # Write output video
        print(f"Saving video with embedded subtitles to {output_path}...")
        final_video.write_videofile(
            output_path,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True,
            verbose=False,
            logger=None
        )
        
        # Cleanup
        video.close()
        audio_clip.close()
        final_video.close()
        
        print(f"Video with subtitles saved successfully to {output_path}")
    
    def translate_movie(self, input_video, output_video, 
                       source_lang=None, target_lang=None,
                       generate_subs=False, input_subtitle=None,
                       embed_subtitles=False):
        """
        Main method to translate entire movie
        
        Args:
            input_video: Path to input video file
            output_video: Path to output video file
            source_lang: Source language (auto-detect if None)
            target_lang: Target language
            generate_subs: Whether to generate subtitle files
            input_subtitle: Path to existing subtitle file to use for translation
            embed_subtitles: Whether to embed subtitles in the output video
        """
        print("\n" + "="*50)
        print("MOVIE TRANSLATOR")
        print("="*50 + "\n")
        
        if target_lang is None:
            target_lang = self.target_lang
        
        # Check if we should use existing subtitles
        audio_path = None
        if input_subtitle and os.path.exists(input_subtitle):
            print(f"Using existing subtitle file: {input_subtitle}")
            
            # Import subtitle translator
            from subtitle_translator import SubtitleTranslator
            sub_translator = SubtitleTranslator(source_lang, target_lang)
            
            # Parse existing subtitles
            segments = sub_translator.parse_srt(input_subtitle)
            
            # Convert to the format expected by our code
            segments = [{
                'start': self._srt_time_to_seconds(seg['start']),
                'end': self._srt_time_to_seconds(seg['end']),
                'text': seg['text']
            } for seg in segments]
            
            # Combine all text for TTS
            text = ' '.join([seg['text'] for seg in segments])
            detected_lang = source_lang if source_lang else 'en'
        else:
            # Original flow: extract and transcribe audio
            # Step 1: Extract audio
            audio_path = self.extract_audio(input_video)
            
            # Step 2: Transcribe audio
            text, detected_lang, segments = self.transcribe_audio(audio_path)
            
        if source_lang is None:
            source_lang = detected_lang
            
        # Step 3: Generate original subtitles if requested
        if generate_subs:
            original_subs_path = output_video.replace('.mp4', '_original.srt')
            self.generate_subtitles(segments, original_subs_path)
        
        # Step 4: Translate text
        translated_text = self.translate_text(text, source_lang, target_lang)
        
        # Step 5: Translate segments for subtitles
        translated_subs_path = None
        if generate_subs or embed_subtitles:
            translated_segments = self.translate_segments(segments, source_lang, target_lang)
            translated_subs_path = output_video.replace('.mp4', '_translated.srt')
            self.generate_subtitles(translated_segments, translated_subs_path)
        
        # Step 6: Generate speech from translated text
        translated_audio_path = self.text_to_speech(translated_text, target_lang)
        
        # Step 7: Replace audio in video (with optional subtitle embedding)
        if embed_subtitles and translated_subs_path:
            self.replace_audio_and_embed_subtitles(
                input_video, translated_audio_path, translated_subs_path, output_video
            )
        else:
            self.replace_audio_in_video(input_video, translated_audio_path, output_video)
        
        # Cleanup temporary files
        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)
        if os.path.exists(translated_audio_path):
            os.remove(translated_audio_path)
            
        print("\n" + "="*50)
        print("TRANSLATION COMPLETE!")
        print(f"Output video: {output_video}")
        if generate_subs:
            print(f"Original subtitles: {original_subs_path}")
            print(f"Translated subtitles: {translated_subs_path}")
        print("="*50 + "\n")


@click.command()
@click.option('--input', '-i', required=True, help='Input video file path')
@click.option('--output', '-o', required=True, help='Output video file path')
@click.option('--source-lang', '-s', default='auto', help='Source language code (auto for automatic detection)')
@click.option('--target-lang', '-t', required=True, help='Target language code (e.g., en, es, fr, de, ja, zh)')
@click.option('--subtitles', is_flag=True, help='Generate subtitle files')
@click.option('--input-subtitle', help='Path to existing subtitle file to use for translation')
@click.option('--embed-subtitles', is_flag=True, help='Embed subtitles in the output video')
def main(input, output, source_lang, target_lang, subtitles, input_subtitle, embed_subtitles):
    """
    Movie Language Translator - Translate movie audio from one language to another
    
    Examples:
        python movie_translator.py -i input.mp4 -o output.mp4 -t es
        python movie_translator.py -i movie.mp4 -o movie_french.mp4 -s en -t fr --subtitles
        python movie_translator.py -i movie.mp4 -o movie_spanish.mp4 --input-subtitle english.srt -t es --embed-subtitles
    """
    
    # Check if input file exists
    if not os.path.exists(input):
        print(f"Error: Input file '{input}' not found!")
        sys.exit(1)
        
    # Create output directory if it doesn't exist
    output_dir = os.path.dirname(output)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    try:
        # Initialize translator
        translator = MovieTranslator(source_lang=source_lang, target_lang=target_lang)
        
        # Translate the movie
        translator.translate_movie(
            input_video=input,
            output_video=output,
            source_lang=source_lang if source_lang != 'auto' else None,
            target_lang=target_lang,
            generate_subs=subtitles,
            input_subtitle=input_subtitle,
            embed_subtitles=embed_subtitles
        )
        
    except Exception as e:
        print(f"\nError: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
