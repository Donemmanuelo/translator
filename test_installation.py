#!/usr/bin/env python3
"""
Test script to verify all dependencies are installed correctly
"""

import sys
import subprocess

def check_import(module_name, package_name=None):
    """Check if a Python module can be imported"""
    if package_name is None:
        package_name = module_name
    
    try:
        __import__(module_name)
        print(f"✓ {package_name} is installed")
        return True
    except ImportError:
        print(f"✗ {package_name} is NOT installed")
        return False

def check_ffmpeg():
    """Check if FFmpeg is installed"""
    try:
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, 
                              text=True, 
                              check=False)
        if result.returncode == 0:
            print("✓ FFmpeg is installed")
            return True
        else:
            print("✗ FFmpeg is NOT installed")
            return False
    except FileNotFoundError:
        print("✗ FFmpeg is NOT installed or not in PATH")
        return False

def main():
    print("=" * 50)
    print("MOVIE TRANSLATOR - INSTALLATION CHECK")
    print("=" * 50)
    print("\nChecking Python modules...")
    
    modules = [
        ('moviepy', 'MoviePy'),
        ('whisper', 'OpenAI Whisper'),
        ('torch', 'PyTorch'),
        ('googletrans', 'Google Translate'),
        ('gtts', 'Google Text-to-Speech'),
        ('pydub', 'PyDub'),
        ('click', 'Click'),
        ('tqdm', 'tqdm'),
        ('numpy', 'NumPy')
    ]
    
    all_installed = True
    for module, name in modules:
        if not check_import(module, name):
            all_installed = False
    
    print("\nChecking system dependencies...")
    if not check_ffmpeg():
        all_installed = False
    
    print("\n" + "=" * 50)
    if all_installed:
        print("✓ All dependencies are installed correctly!")
        print("You can now use the movie translator.")
        print("\nTry running:")
        print("  python movie_translator.py --help")
    else:
        print("✗ Some dependencies are missing.")
        print("\nPlease install missing dependencies:")
        print("  pip install -r requirements.txt")
        print("\nFor FFmpeg, follow the instructions in README.md")
    print("=" * 50)
    
    return 0 if all_installed else 1

if __name__ == "__main__":
    sys.exit(main())
