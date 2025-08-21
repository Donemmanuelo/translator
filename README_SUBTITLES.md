# Movie Translator - Subtitle Fix Documentation

## Issue Identified and Fixed

The original subtitle generation had issues where:
1. Transcription from low-quality video (360p) produced poor quality text
2. The translation of poor transcription resulted in garbled subtitles
3. The subtitle format was correct but the content was unusable

## Solutions Implemented

### 1. Fixed Subtitle Generation Format
- Updated `generate_subtitles()` method to use proper SRT format with UTF-8 BOM encoding
- Ensured proper line endings (`\r\n`) for Windows compatibility
- Fixed timestamp formatting to standard SRT format

### 2. New Subtitle Translator Tool
Created a standalone `subtitle_translator.py` that can:
- Parse existing SRT subtitle files
- Translate subtitles from one language to another
- Preserve timing and formatting
- Handle multi-line subtitles correctly

### 3. Enhanced Movie Translator
Added new features to `movie_translator.py`:
- Support for using existing subtitle files as input (`--input-subtitle` option)
- Option to embed subtitles directly in the video (`--embed-subtitles` flag)
- Improved subtitle generation with proper formatting

## Usage Examples

### Translate Existing Subtitle File
```bash
# Translate English subtitles to Spanish
python3 subtitle_translator.py -i /path/to/english.srt -o /path/to/spanish.srt -s en -t es

# Auto-detect source language and translate to French
python3 subtitle_translator.py -i subtitles.srt -o french_subtitles.srt -t fr
```

### Translate Movie with Existing Subtitles
```bash
# Use existing English subtitles to translate video to Spanish
python3 movie_translator.py \
  -i video.mp4 \
  -o video_spanish.mp4 \
  --input-subtitle english.srt \
  -s en -t es \
  --subtitles

# Same as above but also embed subtitles in the video
python3 movie_translator.py \
  -i video.mp4 \
  -o video_spanish.mp4 \
  --input-subtitle english.srt \
  -s en -t es \
  --embed-subtitles
```

### Traditional Movie Translation (Audio Transcription)
```bash
# Transcribe and translate video audio
python3 movie_translator.py -i video.mp4 -o translated.mp4 -t es --subtitles
```

## Key Features

### Subtitle Translator (`subtitle_translator.py`)
- Standalone SRT file translation
- Preserves timing information
- Handles multi-line subtitles
- Rate limiting protection for translation API
- Robust error handling

### Movie Translator (`movie_translator.py`)
- **Audio transcription**: Uses OpenAI Whisper for automatic transcription
- **Subtitle input**: Can use existing subtitles instead of transcription
- **Translation**: Google Translate API for text translation
- **Text-to-Speech**: gTTS for generating translated audio
- **Video processing**: Replace audio track with translated version
- **Subtitle embedding**: Optionally embed subtitles directly in video
- **Subtitle export**: Generate separate SRT files for original and translated text

## Recommendations

### For Best Results with Dororo Episodes:
1. **Use existing high-quality English subtitles** from the internet
2. **Translate subtitles first** using `subtitle_translator.py`
3. **Then use translated subtitles** with the movie translator for audio generation

Example workflow:
```bash
# Step 1: Translate English subtitles to your target language
python3 subtitle_translator.py \
  -i /Users/gis/Subtitles/Dororo-English-S1E1.srt \
  -o /Users/gis/Subtitles/Dororo-Spanish-S1E1.srt \
  -s en -t es

# Step 2: Use the movie translator with the original English subtitles
python3 movie_translator.py \
  -i /path/to/Dororo-S1E1.mp4 \
  -o /path/to/Dororo-S1E1-Spanish.mp4 \
  --input-subtitle /Users/gis/Subtitles/Dororo-English-S1E1.srt \
  -s en -t es \
  --embed-subtitles
```

## File Formats

### Input Formats
- **Video**: MP4, AVI, MOV, MKV, FLV, WMV
- **Subtitles**: SRT format (SubRip)

### Output Formats
- **Video**: MP4 with H.264 codec
- **Audio**: AAC codec
- **Subtitles**: SRT format with UTF-8 encoding

## Language Codes
Common language codes for translation:
- `en` - English
- `es` - Spanish
- `fr` - French
- `de` - German
- `ja` - Japanese
- `zh` - Chinese (Simplified)
- `ko` - Korean
- `it` - Italian
- `pt` - Portuguese
- `ru` - Russian

## Troubleshooting

### Poor Transcription Quality
- Use higher quality video files (720p or higher)
- Use existing subtitles when available
- Consider using larger Whisper models (`medium` or `large`)

### Translation Errors
- The app includes retry logic for translation failures
- Some text might fail to translate due to API limits
- Original text is preserved if translation fails

### Video Processing Issues
- Ensure ffmpeg is properly installed
- Check available disk space for temporary files
- Close other applications to free up memory

## System Requirements
- Python 3.7+
- FFmpeg
- 4GB+ RAM recommended
- GPU recommended for faster Whisper transcription
