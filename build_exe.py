"""
Build script to create executable (.exe) for CrossFit Performance Tracker

Requirements: pip install pyinstaller

This script uses PyInstaller to package the Python app into a standalone executable.
"""

import os
import subprocess
import sys

print("=" * 60)
print("CrossFit Performance Tracker - Build Script")
print("=" * 60)
print()

# Check if PyInstaller is installed
try:
    import PyInstaller
    print("✓ PyInstaller is installed")
except ImportError:
    print("❌ PyInstaller is not installed")
    print("Installing PyInstaller...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
    print("✓ PyInstaller installed successfully")

print()
print("Building executable...")
print()

# PyInstaller command
# --onefile: Create a single executable file (includes all dependencies)
# --windowed: No console window (GUI only)
# --name: Name of the executable
# --icon: Application icon
# --hidden-import: Explicitly include modules that might be missed
# --collect-all: Collect all files from specified packages

build_command = [
    sys.executable,                       # Use current Python interpreter
    "-m", "PyInstaller",                  # Run PyInstaller as a module
    "--onefile",                          # Single file with all dependencies
    "--windowed",                         # No console window
    "--name=PerformanceResults",          # Executable name
    "--icon=crossfit_icon.ico",          # Application icon
    "--clean",                            # Clean cache before building
    "--hidden-import=pandas",             # Ensure pandas is included
    "--hidden-import=openpyxl",           # Ensure openpyxl is included
    "--hidden-import=PIL",                # Ensure Pillow is included
    "--hidden-import=tkinter",            # Ensure tkinter is included
    "--collect-all=pandas",               # Collect all pandas files
    "--collect-all=openpyxl",             # Collect all openpyxl files
    "PerformanceResults.py"              # Main script
]

# Check if icon file exists
if not os.path.exists("crossfit_icon.ico"):
    print("⚠️  Warning: crossfit_icon.ico not found")
    print("   Building without custom icon...")
    build_command.remove("--icon=crossfit_icon.ico")

try:
    # Run PyInstaller
    print("This will bundle all dependencies into the executable:")
    print("  - Python runtime")
    print("  - pandas (data handling)")
    print("  - openpyxl (Excel support)")
    print("  - tkinter (GUI framework)")
    print("  - All other required libraries")
    print()
    print("Building... (this may take a few minutes)")
    print()
    
    subprocess.check_call(build_command)
    
    print()
    print("=" * 60)
    print("✓ Build completed successfully!")
    print("=" * 60)
    print()
    print("Your executable is located at:")
    print("  dist/PerformanceResults.exe")
    print()
    print("File size: ~50-100 MB (includes all dependencies)")
    print()
    print("Distribution:")
    print("  ✓ No Python installation required on target computers")
    print("  ✓ No library installations needed")
    print("  ✓ Just copy the .exe file and run")
    print()
    print("Note: The first run may be slow as it unpacks files.")
    print()
    
except subprocess.CalledProcessError as e:
    print()
    print("❌ Build failed!")
    print(f"Error: {e}")
    sys.exit(1)
