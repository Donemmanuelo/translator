#!/usr/bin/env python3
"""
Subtitle Translator
Translates existing SRT subtitle files from one language to another
"""

import os
import sys
import re
import click
from googletrans import Translator
from tqdm import tqdm
import time


class SubtitleTranslator:
    def __init__(self, source_lang='auto', target_lang='en'):
        """
        Initialize the Subtitle Translator
        
        Args:
            source_lang: Source language code (auto for automatic detection)
            target_lang: Target language code for translation
        """
        self.source_lang = source_lang
        self.target_lang = target_lang
        self.translator = Translator()
        
    def parse_srt(self, file_path):
        """
        Parse SRT file into segments
        
        Args:
            file_path: Path to SRT file
            
        Returns:
            List of subtitle segments
        """
        segments = []
        
        with open(file_path, 'r', encoding='utf-8-sig') as f:
            content = f.read()
        
        # Split by double newlines to get subtitle blocks
        blocks = re.split(r'\n\s*\n', content.strip())
        
        for block in blocks:
            lines = block.strip().split('\n')
            if len(lines) >= 3:
                try:
                    # Parse subtitle number
                    number = int(lines[0].strip())
                    
                    # Parse timestamp
                    timestamp_line = lines[1].strip()
                    match = re.match(r'(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})', timestamp_line)
                    if match:
                        start_time = match.group(1)
                        end_time = match.group(2)
                        
                        # Get subtitle text (may be multiple lines)
                        text = '\n'.join(lines[2:])
                        
                        segments.append({
                            'number': number,
                            'start': start_time,
                            'end': end_time,
                            'text': text
                        })
                except (ValueError, IndexError):
                    continue
        
        return segments
    
    def translate_text(self, text, source_lang=None, target_lang=None):
        """
        Translate text from source to target language
        
        Args:
            text: Text to translate
            source_lang: Source language code
            target_lang: Target language code
            
        Returns:
            Translated text
        """
        if not text.strip():
            return text
            
        if target_lang is None:
            target_lang = self.target_lang
            
        if source_lang is None:
            source_lang = self.source_lang
            
        try:
            # Add delay to avoid rate limiting
            time.sleep(0.1)
            
            translation = self.translator.translate(
                text,
                src=source_lang if source_lang != 'auto' else None,
                dest=target_lang
            )
            return translation.text
        except Exception as e:
            print(f"Translation error: {e}")
            return text  # Return original text if translation fails
    
    def translate_segments(self, segments, source_lang=None, target_lang=None):
        """
        Translate all segments
        
        Args:
            segments: List of subtitle segments
            source_lang: Source language code
            target_lang: Target language code
            
        Returns:
            List of translated segments
        """
        translated_segments = []
        
        print(f"Translating {len(segments)} subtitle segments...")
        
        for segment in tqdm(segments, desc="Translating"):
            translated_text = self.translate_text(
                segment['text'],
                source_lang=source_lang,
                target_lang=target_lang
            )
            
            translated_segments.append({
                'number': segment['number'],
                'start': segment['start'],
                'end': segment['end'],
                'text': translated_text
            })
        
        return translated_segments
    
    def write_srt(self, segments, output_path):
        """
        Write segments to SRT file
        
        Args:
            segments: List of subtitle segments
            output_path: Path to output SRT file
        """
        with open(output_path, 'w', encoding='utf-8-sig') as f:
            for i, segment in enumerate(segments):
                # Write subtitle number
                f.write(f"{segment['number']}\r\n")
                
                # Write timestamp
                f.write(f"{segment['start']} --> {segment['end']}\r\n")
                
                # Write text
                f.write(f"{segment['text']}\r\n")
                
                # Add blank line between subtitles
                if i < len(segments) - 1:
                    f.write("\r\n")
        
        print(f"Subtitles saved to {output_path}")
    
    def translate_subtitle_file(self, input_path, output_path, 
                              source_lang=None, target_lang=None):
        """
        Main method to translate entire subtitle file
        
        Args:
            input_path: Path to input SRT file
            output_path: Path to output SRT file
            source_lang: Source language code
            target_lang: Target language code
        """
        print("\n" + "="*50)
        print("SUBTITLE TRANSLATOR")
        print("="*50 + "\n")
        
        # Parse input file
        print(f"Parsing subtitle file: {input_path}")
        segments = self.parse_srt(input_path)
        print(f"Found {len(segments)} subtitle segments")
        
        # Translate segments
        translated_segments = self.translate_segments(
            segments, 
            source_lang or self.source_lang,
            target_lang or self.target_lang
        )
        
        # Write output file
        self.write_srt(translated_segments, output_path)
        
        print("\n" + "="*50)
        print("TRANSLATION COMPLETE!")
        print(f"Output file: {output_path}")
        print("="*50 + "\n")


@click.command()
@click.option('--input', '-i', required=True, help='Input SRT file path')
@click.option('--output', '-o', required=True, help='Output SRT file path')
@click.option('--source-lang', '-s', default='auto', help='Source language code (auto for automatic detection)')
@click.option('--target-lang', '-t', required=True, help='Target language code (e.g., en, es, fr, de, ja, zh)')
def main(input, output, source_lang, target_lang):
    """
    Subtitle Translator - Translate SRT subtitle files
    
    Examples:
        python subtitle_translator.py -i english.srt -o spanish.srt -t es
        python subtitle_translator.py -i movie.srt -o movie_french.srt -s en -t fr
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
        translator = SubtitleTranslator(source_lang=source_lang, target_lang=target_lang)
        
        # Translate the subtitle file
        translator.translate_subtitle_file(
            input_path=input,
            output_path=output,
            source_lang=source_lang if source_lang != 'auto' else None,
            target_lang=target_lang
        )
        
    except Exception as e:
        print(f"\nError: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
