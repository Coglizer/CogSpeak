#!/bin/bash
echo "========================================"
echo "Cog Speak Installer (Linux)"
echo "========================================"
echo

cd "$(dirname "$0")"

# Detect package manager
if command -v apt-get &> /dev/null; then
    PKG_MANAGER="apt"
elif command -v dnf &> /dev/null; then
    PKG_MANAGER="dnf"
elif command -v pacman &> /dev/null; then
    PKG_MANAGER="pacman"
elif command -v zypper &> /dev/null; then
    PKG_MANAGER="zypper"
else
    PKG_MANAGER="unknown"
fi

echo "Detected package manager: $PKG_MANAGER"
echo

# Check for Python 3
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 not found. Please install Python 3.10+"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "Python version: $PYTHON_VERSION"

# Check for required system dependencies
echo
echo "Checking system dependencies..."

MISSING_DEPS=""

# Check for PortAudio (required for sounddevice)
if ! ldconfig -p 2>/dev/null | grep -q libportaudio; then
    MISSING_DEPS="$MISSING_DEPS portaudio"
fi

# Check for tkinter
if ! python3 -c "import tkinter" 2>/dev/null; then
    MISSING_DEPS="$MISSING_DEPS python3-tk"
fi

# Detect display server and check clipboard/paste tools
XDG_SESSION=${XDG_SESSION_TYPE:-x11}
echo "Display server: $XDG_SESSION"

if [ "$XDG_SESSION" = "wayland" ]; then
    if ! command -v wl-copy &> /dev/null; then
        MISSING_DEPS="$MISSING_DEPS wl-clipboard"
    fi
    if ! command -v wtype &> /dev/null && ! command -v ydotool &> /dev/null; then
        MISSING_DEPS="$MISSING_DEPS wtype-or-ydotool"
    fi
else
    if ! command -v xclip &> /dev/null && ! command -v xsel &> /dev/null; then
        MISSING_DEPS="$MISSING_DEPS xclip"
    fi
    if ! command -v xdotool &> /dev/null; then
        MISSING_DEPS="$MISSING_DEPS xdotool"
    fi
fi

if [ -n "$MISSING_DEPS" ]; then
    echo
    echo "WARNING: Missing system dependencies:$MISSING_DEPS"
    echo
    echo "Please install them using your package manager:"

    case $PKG_MANAGER in
        apt)
            echo "  sudo apt install portaudio19-dev python3-tk xclip xdotool"
            echo "  # For Wayland: sudo apt install wl-clipboard wtype"
            ;;
        dnf)
            echo "  sudo dnf install portaudio-devel python3-tkinter xclip xdotool"
            echo "  # For Wayland: sudo dnf install wl-clipboard wtype"
            ;;
        pacman)
            echo "  sudo pacman -S portaudio tk xclip xdotool"
            echo "  # For Wayland: sudo pacman -S wl-clipboard wtype"
            ;;
        zypper)
            echo "  sudo zypper install portaudio-devel python3-tk xclip xdotool"
            ;;
        *)
            echo "  Install: portaudio, python3-tk, xclip, xdotool"
            echo "  (Package names may vary by distribution)"
            ;;
    esac
    echo
    read -p "Continue anyway? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo
echo "Creating virtual environment..."
python3 -m venv venv

echo
echo "Activating virtual environment..."
source venv/bin/activate

echo
echo "Upgrading pip..."
pip install --upgrade pip

echo
echo "Installing Python dependencies..."
pip install -r requirements-linux.txt

if [ $? -ne 0 ]; then
    echo "Error installing dependencies"
    exit 1
fi

echo
echo "========================================"
echo "Installation complete!"
echo "========================================"
echo
echo "To run Cog Speak:"
echo "  ./run_linux.sh"
echo
echo "Or manually:"
echo "  source venv/bin/activate"
echo "  python src/app.py"
echo
echo "First run will download the Whisper model (~150MB for 'base')."
echo
echo "Hotkeys:"
echo "  Push-to-talk: Ctrl+Alt+R (hold to record)"
echo "  Toggle mode:  Ctrl+Alt+T (press to start/stop)"
