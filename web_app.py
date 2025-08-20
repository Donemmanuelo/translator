#!/usr/bin/env python3
"""
Movie Language Translator - Web Interface
A modern web-based interface for translating movie audio
"""

from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
import os
import threading
import uuid
import time
from pathlib import Path
import tempfile
import shutil

# Import the movie translator backend
from movie_translator import MovieTranslator

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'

# Ensure folders exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)
os.makedirs('static', exist_ok=True)
os.makedirs('templates', exist_ok=True)

# Store translation jobs
translation_jobs = {}

ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'flv', 'wmv'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and start translation"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Supported formats: MP4, AVI, MOV, MKV, FLV, WMV'}), 400
    
    # Get translation parameters
    source_lang = request.form.get('source_lang', 'auto')
    target_lang = request.form.get('target_lang', 'es')
    generate_subtitles = request.form.get('generate_subtitles', 'true') == 'true'
    
    # Generate unique job ID
    job_id = str(uuid.uuid4())
    
    # Save uploaded file
    filename = secure_filename(file.filename)
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{job_id}_{filename}")
    file.save(input_path)
    
    # Prepare output path
    output_filename = f"{Path(filename).stem}_translated.mp4"
    output_path = os.path.join(app.config['OUTPUT_FOLDER'], f"{job_id}_{output_filename}")
    
    # Initialize job status
    translation_jobs[job_id] = {
        'status': 'processing',
        'progress': 0,
        'message': 'Starting translation...',
        'input_file': filename,
        'output_file': output_filename,
        'output_path': output_path,
        'error': None
    }
    
    # Start translation in background thread
    thread = threading.Thread(
        target=run_translation,
        args=(job_id, input_path, output_path, source_lang, target_lang, generate_subtitles)
    )
    thread.daemon = True
    thread.start()
    
    return jsonify({'job_id': job_id})

def run_translation(job_id, input_path, output_path, source_lang, target_lang, generate_subtitles):
    """Run the translation process in background"""
    try:
        # Update status
        translation_jobs[job_id]['message'] = 'Loading AI models...'
        translation_jobs[job_id]['progress'] = 10
        
        # Initialize translator
        translator = MovieTranslator(source_lang=source_lang, target_lang=target_lang)
        
        # Extract audio
        translation_jobs[job_id]['message'] = 'Extracting audio from video...'
        translation_jobs[job_id]['progress'] = 20
        audio_path = translator.extract_audio(input_path)
        
        # Transcribe
        translation_jobs[job_id]['message'] = 'Transcribing audio with AI...'
        translation_jobs[job_id]['progress'] = 30
        text, detected_lang, segments = translator.transcribe_audio(audio_path)
        
        # Generate original subtitles
        if generate_subtitles:
            translation_jobs[job_id]['message'] = 'Generating original subtitles...'
            translation_jobs[job_id]['progress'] = 40
            original_subs = output_path.replace('.mp4', '_original.srt')
            translator.generate_subtitles(segments, original_subs)
            translation_jobs[job_id]['original_subs'] = original_subs
        
        # Translate text
        translation_jobs[job_id]['message'] = 'Translating text...'
        translation_jobs[job_id]['progress'] = 50
        translated_text = translator.translate_text(text, detected_lang, target_lang)
        
        # Generate translated subtitles
        if generate_subtitles:
            translation_jobs[job_id]['message'] = 'Translating subtitles...'
            translation_jobs[job_id]['progress'] = 60
            translated_segments = translator.translate_segments(segments, detected_lang, target_lang)
            translated_subs = output_path.replace('.mp4', '_translated.srt')
            translator.generate_subtitles(translated_segments, translated_subs)
            translation_jobs[job_id]['translated_subs'] = translated_subs
        
        # Generate speech
        translation_jobs[job_id]['message'] = 'Generating new audio...'
        translation_jobs[job_id]['progress'] = 70
        translated_audio = translator.text_to_speech(translated_text, target_lang)
        
        # Create final video
        translation_jobs[job_id]['message'] = 'Creating final video...'
        translation_jobs[job_id]['progress'] = 80
        translator.replace_audio_in_video(input_path, translated_audio, output_path)
        
        # Cleanup temporary files
        if os.path.exists(audio_path):
            os.remove(audio_path)
        if os.path.exists(translated_audio):
            os.remove(translated_audio)
        
        # Update job status
        translation_jobs[job_id]['status'] = 'completed'
        translation_jobs[job_id]['progress'] = 100
        translation_jobs[job_id]['message'] = 'Translation completed successfully!'
        
    except Exception as e:
        translation_jobs[job_id]['status'] = 'error'
        translation_jobs[job_id]['error'] = str(e)
        translation_jobs[job_id]['message'] = f'Error: {str(e)}'
    
    finally:
        # Clean up input file after some time
        threading.Timer(3600, cleanup_files, args=[job_id]).start()  # Clean up after 1 hour

def cleanup_files(job_id):
    """Clean up temporary files for a job"""
    if job_id in translation_jobs:
        job = translation_jobs[job_id]
        
        # Remove input file
        input_pattern = os.path.join(app.config['UPLOAD_FOLDER'], f"{job_id}_*")
        for file in Path(app.config['UPLOAD_FOLDER']).glob(f"{job_id}_*"):
            try:
                os.remove(file)
            except:
                pass
        
        # Remove output files after download
        if job['status'] == 'downloaded':
            output_pattern = os.path.join(app.config['OUTPUT_FOLDER'], f"{job_id}_*")
            for file in Path(app.config['OUTPUT_FOLDER']).glob(f"{job_id}_*"):
                try:
                    os.remove(file)
                except:
                    pass
        
        # Remove job from memory
        del translation_jobs[job_id]

@app.route('/status/<job_id>')
def get_status(job_id):
    """Get the status of a translation job"""
    if job_id not in translation_jobs:
        return jsonify({'error': 'Job not found'}), 404
    
    job = translation_jobs[job_id]
    return jsonify({
        'status': job['status'],
        'progress': job['progress'],
        'message': job['message'],
        'error': job['error']
    })

@app.route('/download/<job_id>')
def download_file(job_id):
    """Download the translated video"""
    if job_id not in translation_jobs:
        return jsonify({'error': 'Job not found'}), 404
    
    job = translation_jobs[job_id]
    if job['status'] != 'completed':
        return jsonify({'error': 'Translation not completed'}), 400
    
    if not os.path.exists(job['output_path']):
        return jsonify({'error': 'Output file not found'}), 404
    
    # Mark as downloaded
    job['status'] = 'downloaded'
    
    return send_file(
        job['output_path'],
        as_attachment=True,
        download_name=job['output_file'],
        mimetype='video/mp4'
    )

@app.route('/download_subtitles/<job_id>/<subtitle_type>')
def download_subtitles(job_id, subtitle_type):
    """Download subtitle files"""
    if job_id not in translation_jobs:
        return jsonify({'error': 'Job not found'}), 404
    
    job = translation_jobs[job_id]
    if job['status'] != 'completed':
        return jsonify({'error': 'Translation not completed'}), 400
    
    if subtitle_type == 'original':
        file_path = job.get('original_subs')
    elif subtitle_type == 'translated':
        file_path = job.get('translated_subs')
    else:
        return jsonify({'error': 'Invalid subtitle type'}), 400
    
    if not file_path or not os.path.exists(file_path):
        return jsonify({'error': 'Subtitle file not found'}), 404
    
    return send_file(
        file_path,
        as_attachment=True,
        download_name=os.path.basename(file_path),
        mimetype='text/plain'
    )

if __name__ == '__main__':
    print("Starting Movie Translator Web Interface...")
    print("Open your browser and go to: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
