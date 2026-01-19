#!/bin/bash
echo "========================================"
echo "Cog Speak Installer (macOS)"
echo "========================================"
echo

cd "$(dirname "$0")"

# Check for Python 3
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 not found. Please install Python 3.10+"
    echo "You can install it via Homebrew: brew install python@3.10"
    exit 1
fi

echo "Creating virtual environment..."
python3 -m venv venv

echo
echo "Activating virtual environment..."
source venv/bin/activate

echo
echo "Installing dependencies..."
pip install -r requirements-macos.txt

if [ $? -ne 0 ]; then
    echo "Error installing dependencies"
    exit 1
fi

echo
echo "========================================"
echo "Installation complete!"
echo "========================================"
echo
echo "IMPORTANT: macOS Permissions Required"
echo "--------------------------------------"
echo "1. Go to System Preferences → Security & Privacy → Privacy"
echo "2. Grant permissions to Terminal (or your terminal app) for:"
echo "   - Accessibility (for global hotkeys and text insertion)"
echo "   - Microphone (for audio recording)"
echo
echo "To run Cog Speak:"
echo "  ./run_macos.sh"
echo
echo "Or manually:"
echo "  source venv/bin/activate"
echo "  python src/app.py"
echo
echo "First run will download the Whisper model (~150MB)."
