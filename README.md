# Movie Language Translator

A powerful Python application that automatically translates movie audio from one language to another. It extracts audio from videos, transcribes speech, translates text, generates new speech, and creates a new video with translated audio.

## Features

- **Automatic Language Detection**: Automatically detects the source language using OpenAI Whisper
- **Multi-Language Support**: Translate between any languages supported by Google Translate
- **Subtitle Generation**: Optionally generate subtitle files in both original and translated languages
- **High-Quality Speech Synthesis**: Uses Google Text-to-Speech for natural-sounding translations
- **Preserves Video Quality**: Maintains original video quality while replacing audio

## Prerequisites

- Python 3.8 or higher
- FFmpeg installed on your system

### Installing FFmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**Windows:**
Download from [FFmpeg official website](https://ffmpeg.org/download.html)

## Installation

1. Clone or download this repository:
```bash
cd /Users/gis/jelly
```

2. Install required Python packages:
```bash
pip install -r requirements.txt
```

## Usage

### 🚀 Quick Start - Choose Your Interface

Run the startup script to choose your preferred interface:
```bash
python start.py
```

This will let you choose between:
1. **Desktop GUI** - User-friendly graphical interface
2. **Web Interface** - Modern browser-based interface
3. **Command Line** - Traditional CLI for automation

### 🖥️ Desktop GUI

Launch the desktop application:
```bash
python movie_translator_gui.py
```

Features:
- Drag and drop video files
- Visual progress tracking
- Real-time status updates
- Easy language selection
- One-click translation

### 🌐 Web Interface

Start the web server:
```bash
python web_app.py
```

Then open your browser and go to:
```
http://localhost:5000
```

Features:
- Modern, responsive design
- Drag and drop upload
- Progress bar with status
- Download translated video and subtitles
- Works on any device with a browser

### 💻 Command Line Interface

Translate a video from any language to English:
```bash
python movie_translator.py -i input_video.mp4 -o output_video.mp4 -t en
```

### Advanced Options

Translate from English to Spanish with subtitles:
```bash
python movie_translator.py -i movie.mp4 -o movie_spanish.mp4 -s en -t es --subtitles
```

### Command Line Options

- `-i, --input`: Path to input video file (required)
- `-o, --output`: Path to output video file (required)
- `-s, --source-lang`: Source language code (default: auto-detect)
- `-t, --target-lang`: Target language code (required)
- `--subtitles`: Generate subtitle files (.srt format)

### Supported Language Codes

Common language codes:
- `en` - English
- `es` - Spanish
- `fr` - French
- `de` - German
- `it` - Italian
- `pt` - Portuguese
- `ru` - Russian
- `ja` - Japanese
- `ko` - Korean
- `zh` - Chinese (Simplified)
- `ar` - Arabic
- `hi` - Hindi

For a complete list, refer to [Google Translate language codes](https://cloud.google.com/translate/docs/languages)

## Examples

1. **Auto-detect source language and translate to French:**
```bash
python movie_translator.py -i video.mp4 -o video_french.mp4 -t fr
```

2. **Translate Japanese anime to English with subtitles:**
```bash
python movie_translator.py -i anime.mp4 -o anime_english.mp4 -s ja -t en --subtitles
```

3. **Translate English tutorial to Spanish:**
```bash
python movie_translator.py -i tutorial.mp4 -o tutorial_spanish.mp4 -s en -t es
```

## Output Files

When translation is complete, you'll get:
- **Translated video**: Your specified output file with replaced audio
- **Original subtitles** (optional): `<output_name>_original.srt`
- **Translated subtitles** (optional): `<output_name>_translated.srt`

## Performance Notes

- Processing time depends on video length and your system specifications
- First run will download the Whisper model (~140MB)
- Longer videos require more processing time for transcription and translation
- Internet connection required for translation services

## Limitations

- Audio quality depends on the Text-to-Speech engine
- Translation accuracy depends on Google Translate
- Complex dialogues or multiple speakers may not sync perfectly
- Background music and sound effects are not preserved

## Troubleshooting

1. **"No audio track found in the video!"**
   - Ensure your input video has an audio track

2. **FFmpeg not found**
   - Make sure FFmpeg is installed and in your system PATH

3. **Out of memory errors**
   - Try using a shorter video or a smaller Whisper model

4. **Translation errors**
   - Check your internet connection
   - Verify the language codes are correct

## License

This project is for educational and personal use. Please respect copyright laws when translating commercial content.

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.
