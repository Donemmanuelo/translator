#!/usr/bin/env python3
"""
Movie Language Translator - Startup Script
Choose which interface to launch
"""

import sys
import os
import subprocess

def print_banner():
    """Print a nice banner"""
    print("\n" + "="*60)
    print("🎬 MOVIE LANGUAGE TRANSLATOR 🎬")
    print("="*60)
    print("\nTranslate movie audio from one language to another using AI")
    print("-"*60)

def main():
    print_banner()
    
    print("\nChoose an interface to launch:\n")
    print("1. 🖥️  Desktop GUI (Tkinter)")
    print("2. 🌐 Web Interface (Browser)")
    print("3. 💻 Command Line Interface")
    print("4. ℹ️  Show Help")
    print("5. ❌ Exit")
    
    while True:
        print("\n" + "-"*60)
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            print("\n✅ Launching Desktop GUI...")
            print("The GUI window should appear on your screen.")
            subprocess.run([sys.executable, "movie_translator_gui.py"])
            break
            
        elif choice == "2":
            print("\n✅ Starting Web Server...")
            print("\n" + "="*60)
            print("📱 Open your browser and go to:")
            print("   http://localhost:5000")
            print("="*60 + "\n")
            print("Press Ctrl+C to stop the server\n")
            try:
                subprocess.run([sys.executable, "web_app.py"])
            except KeyboardInterrupt:
                print("\n\n✅ Web server stopped.")
            break
            
        elif choice == "3":
            print("\n✅ Command Line Interface")
            print("-"*60)
            print("\nUsage examples:\n")
            print("Basic translation:")
            print("  python movie_translator.py -i input.mp4 -o output.mp4 -t es\n")
            print("With subtitles:")
            print("  python movie_translator.py -i input.mp4 -o output.mp4 -t fr --subtitles\n")
            print("Show all options:")
            print("  python movie_translator.py --help\n")
            
            run_now = input("Do you want to run a command now? (y/n): ").strip().lower()
            if run_now == 'y':
                input_file = input("Enter input video path: ").strip()
                output_file = input("Enter output video path (or press Enter for auto): ").strip()
                
                if not output_file:
                    from pathlib import Path
                    p = Path(input_file)
                    output_file = str(p.parent / f"{p.stem}_translated{p.suffix}")
                
                target_lang = input("Enter target language code (e.g., es, fr, de): ").strip()
                gen_subs = input("Generate subtitles? (y/n): ").strip().lower()
                
                cmd = [sys.executable, "movie_translator.py", 
                       "-i", input_file, 
                       "-o", output_file, 
                       "-t", target_lang]
                
                if gen_subs == 'y':
                    cmd.append("--subtitles")
                
                print(f"\nRunning: {' '.join(cmd)}\n")
                subprocess.run(cmd)
            break
            
        elif choice == "4":
            print("\n📚 HELP & DOCUMENTATION")
            print("-"*60)
            print("\n🎯 Features:")
            print("  • Automatic language detection")
            print("  • Support for 20+ languages")
            print("  • Subtitle generation (original & translated)")
            print("  • High-quality AI speech synthesis")
            print("  • Multiple user interfaces")
            
            print("\n🌍 Supported Languages:")
            print("  English, Spanish, French, German, Italian, Portuguese,")
            print("  Russian, Japanese, Korean, Chinese, Arabic, Hindi, and more!")
            
            print("\n📋 Requirements:")
            print("  • Python 3.8+")
            print("  • FFmpeg installed")
            print("  • Internet connection (for translation)")
            
            print("\n📖 For more information, see README.md")
            
        elif choice == "5":
            print("\n👋 Goodbye!")
            break
            
        else:
            print("❌ Invalid choice. Please enter a number between 1 and 5.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
