#!/usr/bin/env python3
"""
Movie Language Translator - Graphical User Interface
A modern, user-friendly interface for translating movie audio
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
import sys
from pathlib import Path
import queue
import time

# Import the movie translator backend
from movie_translator import MovieTranslator


class MovieTranslatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🎬 Movie Language Translator")
        self.root.geometry("900x700")
        
        # Set minimum window size
        self.root.minsize(800, 600)
        
        # Configure style
        self.setup_styles()
        
        # Variables
        self.input_file = tk.StringVar()
        self.output_file = tk.StringVar()
        self.source_lang = tk.StringVar(value="auto")
        self.target_lang = tk.StringVar(value="es")
        self.generate_subtitles = tk.BooleanVar(value=True)
        self.is_processing = False
        self.progress_queue = queue.Queue()
        
        # Language options
        self.languages = {
            "Auto-detect": "auto",
            "English": "en",
            "Spanish": "es",
            "French": "fr",
            "German": "de",
            "Italian": "it",
            "Portuguese": "pt",
            "Russian": "ru",
            "Japanese": "ja",
            "Korean": "ko",
            "Chinese (Simplified)": "zh-cn",
            "Chinese (Traditional)": "zh-tw",
            "Arabic": "ar",
            "Hindi": "hi",
            "Dutch": "nl",
            "Polish": "pl",
            "Turkish": "tr",
            "Swedish": "sv",
            "Danish": "da",
            "Norwegian": "no",
            "Finnish": "fi"
        }
        
        # Create GUI
        self.create_widgets()
        
        # Center window on screen
        self.center_window()
    
    def setup_styles(self):
        """Configure ttk styles for modern look"""
        style = ttk.Style()
        
        # Configure colors
        self.bg_color = "#f0f0f0"
        self.primary_color = "#2196F3"
        self.success_color = "#4CAF50"
        self.error_color = "#f44336"
        self.text_color = "#212121"
        self.secondary_text = "#757575"
        
        self.root.configure(bg=self.bg_color)
        
        # Configure button style
        style.configure(
            "Primary.TButton",
            padding=(20, 10),
            font=('Arial', 11, 'bold')
        )
        
        style.configure(
            "Action.TButton",
            padding=(15, 8),
            font=('Arial', 10)
        )
    
    def center_window(self):
        """Center the window on the screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        """Create all GUI widgets"""
        
        # Main container
        main_frame = tk.Frame(self.root, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title
        title_frame = tk.Frame(main_frame, bg=self.bg_color)
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = tk.Label(
            title_frame,
            text="🎬 Movie Language Translator",
            font=('Arial', 24, 'bold'),
            bg=self.bg_color,
            fg=self.primary_color
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text="Translate movie audio from one language to another",
            font=('Arial', 12),
            bg=self.bg_color,
            fg=self.secondary_text
        )
        subtitle_label.pack()
        
        # Input file section
        self.create_file_section(main_frame, "Input Video", self.input_file, self.browse_input_file)
        
        # Output file section
        self.create_file_section(main_frame, "Output Video", self.output_file, self.browse_output_file)
        
        # Language selection section
        self.create_language_section(main_frame)
        
        # Options section
        self.create_options_section(main_frame)
        
        # Translate button
        self.translate_btn = ttk.Button(
            main_frame,
            text="🎯 Start Translation",
            command=self.start_translation,
            style="Primary.TButton"
        )
        self.translate_btn.pack(pady=20)
        
        # Progress section
        self.create_progress_section(main_frame)
        
        # Status section
        self.create_status_section(main_frame)
    
    def create_file_section(self, parent, label_text, var, command):
        """Create a file input section"""
        frame = tk.LabelFrame(
            parent,
            text=label_text,
            font=('Arial', 11, 'bold'),
            bg=self.bg_color,
            fg=self.text_color,
            padx=10,
            pady=10
        )
        frame.pack(fill=tk.X, pady=10)
        
        input_frame = tk.Frame(frame, bg=self.bg_color)
        input_frame.pack(fill=tk.X)
        
        entry = tk.Entry(
            input_frame,
            textvariable=var,
            font=('Arial', 10),
            bg="white",
            relief=tk.FLAT,
            bd=5
        )
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        browse_btn = ttk.Button(
            input_frame,
            text="Browse...",
            command=command,
            style="Action.TButton"
        )
        browse_btn.pack(side=tk.RIGHT, padx=(10, 0))
    
    def create_language_section(self, parent):
        """Create language selection section"""
        frame = tk.LabelFrame(
            parent,
            text="Language Settings",
            font=('Arial', 11, 'bold'),
            bg=self.bg_color,
            fg=self.text_color,
            padx=10,
            pady=10
        )
        frame.pack(fill=tk.X, pady=10)
        
        # Create two columns
        lang_frame = tk.Frame(frame, bg=self.bg_color)
        lang_frame.pack(fill=tk.X)
        
        # Source language
        source_frame = tk.Frame(lang_frame, bg=self.bg_color)
        source_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        tk.Label(
            source_frame,
            text="Source Language:",
            font=('Arial', 10),
            bg=self.bg_color,
            fg=self.text_color
        ).pack(anchor=tk.W)
        
        source_combo = ttk.Combobox(
            source_frame,
            textvariable=self.source_lang,
            values=list(self.languages.keys()),
            state="readonly",
            font=('Arial', 10),
            width=25
        )
        source_combo.set("Auto-detect")
        source_combo.pack(fill=tk.X, pady=(5, 0))
        
        # Arrow
        arrow_frame = tk.Frame(lang_frame, bg=self.bg_color)
        arrow_frame.pack(side=tk.LEFT, padx=20)
        tk.Label(
            arrow_frame,
            text="→",
            font=('Arial', 20),
            bg=self.bg_color,
            fg=self.primary_color
        ).pack(pady=15)
        
        # Target language
        target_frame = tk.Frame(lang_frame, bg=self.bg_color)
        target_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        tk.Label(
            target_frame,
            text="Target Language:",
            font=('Arial', 10),
            bg=self.bg_color,
            fg=self.text_color
        ).pack(anchor=tk.W)
        
        # Remove "Auto-detect" from target languages
        target_languages = [lang for lang in self.languages.keys() if lang != "Auto-detect"]
        target_combo = ttk.Combobox(
            target_frame,
            textvariable=self.target_lang,
            values=target_languages,
            state="readonly",
            font=('Arial', 10),
            width=25
        )
        target_combo.set("Spanish")
        target_combo.pack(fill=tk.X, pady=(5, 0))
    
    def create_options_section(self, parent):
        """Create options section"""
        frame = tk.LabelFrame(
            parent,
            text="Options",
            font=('Arial', 11, 'bold'),
            bg=self.bg_color,
            fg=self.text_color,
            padx=10,
            pady=10
        )
        frame.pack(fill=tk.X, pady=10)
        
        subtitle_check = tk.Checkbutton(
            frame,
            text="Generate subtitle files (.srt)",
            variable=self.generate_subtitles,
            font=('Arial', 10),
            bg=self.bg_color,
            fg=self.text_color,
            activebackground=self.bg_color
        )
        subtitle_check.pack(anchor=tk.W)
    
    def create_progress_section(self, parent):
        """Create progress section"""
        self.progress_frame = tk.Frame(parent, bg=self.bg_color)
        self.progress_frame.pack(fill=tk.X, pady=10)
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(
            self.progress_frame,
            mode='indeterminate',
            length=400
        )
        
        # Progress label
        self.progress_label = tk.Label(
            self.progress_frame,
            text="",
            font=('Arial', 10),
            bg=self.bg_color,
            fg=self.text_color
        )
    
    def create_status_section(self, parent):
        """Create status section"""
        status_frame = tk.Frame(parent, bg=self.bg_color)
        status_frame.pack(fill=tk.BOTH, expand=True)
        
        # Status text area with scrollbar
        text_frame = tk.Frame(status_frame, bg=self.bg_color)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.status_text = tk.Text(
            text_frame,
            height=8,
            font=('Courier', 9),
            bg="white",
            fg=self.text_color,
            relief=tk.FLAT,
            bd=5,
            yscrollcommand=scrollbar.set
        )
        self.status_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.status_text.yview)
        
        # Initially hide status
        self.status_text.insert(tk.END, "Ready to translate videos...\n")
        self.status_text.config(state=tk.DISABLED)
    
    def browse_input_file(self):
        """Browse for input video file"""
        filename = filedialog.askopenfilename(
            title="Select Input Video",
            filetypes=[
                ("Video files", "*.mp4 *.avi *.mov *.mkv *.flv *.wmv"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.input_file.set(filename)
            
            # Auto-generate output filename
            if not self.output_file.get():
                input_path = Path(filename)
                output_name = f"{input_path.stem}_translated{input_path.suffix}"
                output_path = input_path.parent / output_name
                self.output_file.set(str(output_path))
    
    def browse_output_file(self):
        """Browse for output video file"""
        filename = filedialog.asksaveasfilename(
            title="Save Output Video As",
            defaultextension=".mp4",
            filetypes=[
                ("MP4 files", "*.mp4"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.output_file.set(filename)
    
    def update_status(self, message, level="info"):
        """Update status text"""
        self.status_text.config(state=tk.NORMAL)
        
        # Add timestamp
        timestamp = time.strftime("%H:%M:%S")
        
        # Color based on level
        if level == "error":
            self.status_text.insert(tk.END, f"[{timestamp}] ❌ {message}\n", "error")
            self.status_text.tag_config("error", foreground=self.error_color)
        elif level == "success":
            self.status_text.insert(tk.END, f"[{timestamp}] ✅ {message}\n", "success")
            self.status_text.tag_config("success", foreground=self.success_color)
        else:
            self.status_text.insert(tk.END, f"[{timestamp}] ℹ️ {message}\n")
        
        self.status_text.see(tk.END)
        self.status_text.config(state=tk.DISABLED)
        self.root.update()
    
    def start_translation(self):
        """Start the translation process"""
        # Validate inputs
        if not self.input_file.get():
            messagebox.showerror("Error", "Please select an input video file")
            return
        
        if not self.output_file.get():
            messagebox.showerror("Error", "Please specify an output video file")
            return
        
        if not os.path.exists(self.input_file.get()):
            messagebox.showerror("Error", f"Input file not found: {self.input_file.get()}")
            return
        
        # Get language codes
        source_lang_name = "Auto-detect" if self.source_lang.get() == "auto" else self.source_lang.get()
        target_lang_name = self.target_lang.get()
        
        source_code = self.languages.get(source_lang_name, "auto")
        target_code = self.languages.get(target_lang_name, "en")
        
        # Disable controls during processing
        self.set_controls_enabled(False)
        
        # Show progress
        self.progress_label.pack(pady=(5, 0))
        self.progress_bar.pack()
        self.progress_bar.start(10)
        self.progress_label.config(text="Starting translation...")
        
        # Clear previous status
        self.status_text.config(state=tk.NORMAL)
        self.status_text.delete(1.0, tk.END)
        self.status_text.config(state=tk.DISABLED)
        
        # Start translation in separate thread
        thread = threading.Thread(
            target=self.run_translation,
            args=(source_code, target_code),
            daemon=True
        )
        thread.start()
    
    def run_translation(self, source_lang, target_lang):
        """Run the translation process in a separate thread"""
        try:
            self.update_status(f"Starting translation from {source_lang} to {target_lang}")
            self.progress_label.config(text="Loading AI models...")
            
            # Initialize translator
            translator = MovieTranslator(source_lang=source_lang, target_lang=target_lang)
            
            # Update progress
            self.progress_label.config(text="Processing video...")
            
            # Perform translation
            self.update_status("Extracting audio from video...")
            audio_path = translator.extract_audio(self.input_file.get())
            
            self.update_status("Transcribing audio with AI...")
            self.progress_label.config(text="Transcribing audio...")
            text, detected_lang, segments = translator.transcribe_audio(audio_path)
            
            self.update_status(f"Detected language: {detected_lang}")
            self.update_status(f"Transcribed {len(text)} characters")
            
            # Generate original subtitles if requested
            if self.generate_subtitles.get():
                self.update_status("Generating original subtitles...")
                original_subs = self.output_file.get().replace('.mp4', '_original.srt')
                translator.generate_subtitles(segments, original_subs)
            
            self.update_status("Translating text...")
            self.progress_label.config(text="Translating text...")
            translated_text = translator.translate_text(text, detected_lang, target_lang)
            
            # Generate translated subtitles if requested
            if self.generate_subtitles.get():
                self.update_status("Translating subtitles...")
                translated_segments = translator.translate_segments(segments, detected_lang, target_lang)
                translated_subs = self.output_file.get().replace('.mp4', '_translated.srt')
                translator.generate_subtitles(translated_segments, translated_subs)
            
            self.update_status("Generating new audio...")
            self.progress_label.config(text="Generating speech...")
            translated_audio = translator.text_to_speech(translated_text, target_lang)
            
            self.update_status("Creating final video...")
            self.progress_label.config(text="Finalizing video...")
            translator.replace_audio_in_video(
                self.input_file.get(),
                translated_audio,
                self.output_file.get()
            )
            
            # Cleanup
            if os.path.exists(audio_path):
                os.remove(audio_path)
            if os.path.exists(translated_audio):
                os.remove(translated_audio)
            
            # Success
            self.update_status("Translation completed successfully!", "success")
            self.update_status(f"Output saved to: {self.output_file.get()}", "success")
            
            if self.generate_subtitles.get():
                self.update_status(f"Subtitles saved:", "success")
                self.update_status(f"  • Original: {original_subs}", "success")
                self.update_status(f"  • Translated: {translated_subs}", "success")
            
            messagebox.showinfo(
                "Success",
                f"Translation completed!\n\nOutput video: {self.output_file.get()}"
            )
            
        except Exception as e:
            self.update_status(f"Error: {str(e)}", "error")
            messagebox.showerror("Translation Error", f"An error occurred:\n\n{str(e)}")
        
        finally:
            # Re-enable controls
            self.root.after(0, self.translation_finished)
    
    def translation_finished(self):
        """Clean up after translation"""
        self.progress_bar.stop()
        self.progress_bar.pack_forget()
        self.progress_label.pack_forget()
        self.set_controls_enabled(True)
    
    def set_controls_enabled(self, enabled):
        """Enable or disable controls"""
        state = tk.NORMAL if enabled else tk.DISABLED
        self.translate_btn.config(state=state)


def main():
    """Main entry point"""
    root = tk.Tk()
    
    # Set icon if available
    try:
        # For macOS
        if sys.platform == "darwin":
            root.iconbitmap("")
    except:
        pass
    
    app = MovieTranslatorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
