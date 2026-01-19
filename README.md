# Cog Speak

**Turn your voice into text anywhere on your computer - completely offline and private.**

Cog Speak is a lightweight desktop application that lets you dictate text into any application using global hotkeys. It uses OpenAI's Whisper speech recognition running entirely on your local machine - no internet required, no data leaves your computer.

![Platform Support](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-blue)
![Python](https://img.shields.io/badge/python-3.10%2B-green)
![License](https://img.shields.io/badge/license-MIT-orange)

---

## What Does It Do?

1. Press a hotkey (like `Ctrl+Alt+R`)
2. Speak into your microphone
3. Release the hotkey
4. Your spoken words appear as text wherever your cursor is

It works in any application - word processors, browsers, chat apps, code editors, email - anywhere you can type.

---

## Key Features

| Feature | Description |
|---------|-------------|
| **Global Hotkeys** | Works in any application, even when Cog Speak isn't focused |
| **Two Recording Modes** | Push-to-talk (hold key) or Toggle mode (press to start/stop) |
| **100% Offline** | All processing happens locally - complete privacy |
| **Multiple Languages** | Supports 90+ languages with auto-detection |
| **Customizable** | Choose your microphone, hotkeys, model size, and more |
| **System Tray** | Runs quietly in background with visual status indicators |

---

## Installation

### Prerequisites

- **Python 3.10 or higher** - [Download Python](https://www.python.org/downloads/)
- **A microphone** - Built-in or external
- **~500MB disk space** - For Python packages and Whisper model

### Step-by-Step Installation

<details>
<summary><b>Windows Installation</b> (click to expand)</summary>

#### Option A: Easy Install (Recommended)

1. Download or clone this repository
2. Open the folder in File Explorer
3. Double-click `install.bat`
4. Wait for installation to complete (this may take a few minutes)
5. Double-click `run.bat` to start

#### Option B: Manual Install

Open PowerShell or Command Prompt in the project folder:

```powershell
# Create a virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the app
python src/app.py
```

#### First Run

- The app will download the Whisper model (~150MB for 'base' model)
- A cog icon will appear in your system tray (bottom-right, near the clock)
- You're ready to go!

</details>

<details>
<summary><b>macOS Installation</b> (click to expand)</summary>

#### Option A: Easy Install (Recommended)

1. Download or clone this repository
2. Open Terminal and navigate to the folder:
   ```bash
   cd /path/to/CogSpeak
   ```
3. Make the installer executable and run it:
   ```bash
   chmod +x install_macos.sh
   ./install_macos.sh
   ```
4. Run the app:
   ```bash
   ./run_macos.sh
   ```

#### Option B: Manual Install

```bash
# Create a virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install dependencies
pip install -r requirements-macos.txt

# Run the app
python src/app.py
```

#### Required Permissions

macOS requires you to grant permissions for the app to work:

1. Open **System Preferences** (or System Settings on newer macOS)
2. Go to **Security & Privacy** → **Privacy** tab
3. Add your Terminal app to:
   - **Accessibility** - Allows the app to detect hotkeys and paste text
   - **Microphone** - Allows the app to record audio

> **Tip:** If hotkeys aren't working, try logging out and back in after granting permissions.

</details>

<details>
<summary><b>Linux Installation</b> (click to expand)</summary>

#### Step 1: Install System Dependencies

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install python3-venv python3-tk portaudio19-dev xclip xdotool
```

**Fedora:**
```bash
sudo dnf install python3-tkinter portaudio-devel xclip xdotool
```

**Arch Linux:**
```bash
sudo pacman -S python tk portaudio xclip xdotool
```

**For Wayland users**, also install:
```bash
# Ubuntu/Debian
sudo apt install wl-clipboard wtype

# Arch
sudo pacman -S wl-clipboard wtype
```

#### Step 2: Install Cog Speak

```bash
# Navigate to the project folder
cd /path/to/CogSpeak

# Make installer executable and run
chmod +x install_linux.sh
./install_linux.sh

# Run the app
./run_linux.sh
```

#### Manual Install

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements-linux.txt
python src/app.py
```

</details>

---

## How to Use

### Starting the App

- **Windows:** Double-click `run.bat` or run `python src/app.py`
- **macOS/Linux:** Run `./run_macos.sh` or `./run_linux.sh`

A cog wheel icon will appear in your system tray (Windows/Linux) or menu bar (macOS).

### Recording Methods

#### Method 1: Push-to-Talk (Default: `Ctrl+Alt+R`)

1. Place your cursor where you want text to appear
2. **Hold down** `Ctrl+Alt+R`
3. Speak clearly into your microphone
4. **Release** the keys
5. Wait briefly while your speech is transcribed
6. Text appears at your cursor!

> **macOS users:** The default is `Cmd+Shift+R`

#### Method 2: Toggle Mode (Default: `Ctrl+Alt+T`)

1. Place your cursor where you want text to appear
2. **Press** `Ctrl+Alt+T` once to start recording
3. Speak as long as you need
4. **Press** `Ctrl+Alt+T` again to stop
5. Text appears at your cursor!

> **macOS users:** The default is `Cmd+Shift+T`

### Understanding the Status Icon

The tray icon changes color to show what's happening:

| Icon Color | Meaning |
|------------|---------|
| 🟢 Green | Ready - waiting for you to press the hotkey |
| 🔴 Red | Recording - speak now! |
| 🟠 Orange | Transcribing - processing your speech |
| ⚫ Gray | Error - check the console for details |

### Accessing Settings

- **Windows/Linux:** Right-click the tray icon → Settings
- **macOS:** Click the menu bar icon → Settings

---

## Configuration Options

### Hotkeys

Customize your recording shortcuts. Examples:
- `ctrl+alt+r` - Windows/Linux style
- `cmd+shift+r` - macOS style
- `ctrl+shift+space` - Alternative option

### Microphone Selection

Choose which microphone to use if you have multiple. Use the **Test** button to verify it's working.

### Model Size

Choose based on your needs:

| Model | Download Size | Speed | Accuracy | Best For |
|-------|---------------|-------|----------|----------|
| **tiny** | ~75 MB | Fastest | Basic | Quick notes, older computers |
| **base** | ~150 MB | Fast | Good | **Recommended for most users** |
| **small** | ~500 MB | Medium | Better | When accuracy matters more |
| **medium** | ~1.5 GB | Slow | Great | Professional use |
| **large-v3** | ~3 GB | Slowest | Best | Maximum accuracy needed |

> **Tip:** Start with 'base' - it offers a good balance of speed and accuracy.

### Language

- **Auto-detect** - Whisper figures out what language you're speaking
- **Specific language** - Slightly faster and more accurate if you always speak the same language

### Auto-Paste

- **Enabled (default):** Text is automatically pasted where your cursor is
- **Disabled:** Text is only copied to clipboard - you paste manually with `Ctrl+V`

---

## GPU Acceleration (Optional)

Speed up transcription with your graphics card:

### NVIDIA GPU (Windows/Linux)

```bash
# After activating your virtual environment:
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### Apple Silicon (M1/M2/M3/M4)

No additional setup needed - Metal acceleration is automatic.

### CPU Only

Works fine without a GPU, just slightly slower (especially with larger models).

---

## Troubleshooting

### Nothing happens when I press the hotkey

**Windows:**
- Try running as Administrator
- Check if another app is using the same hotkey
- Try a different hotkey combination in Settings

**macOS:**
- Make sure Accessibility permission is granted to Terminal
- Try logging out and back in after granting permission
- Use `Cmd+Shift+R` instead of `Ctrl+Alt+R`

**Linux:**
- Ensure `xdotool` is installed: `sudo apt install xdotool`
- For Wayland, install `wtype`: `sudo apt install wtype`

### "No speech detected" message

- Check your microphone is selected in Settings
- Use the **Test** button to verify the mic works
- Speak louder and more clearly
- Move closer to the microphone
- Try a larger model (small or medium)

### Text isn't pasting

- **Windows:** Run as Administrator
- **macOS:** Grant Accessibility permission to Terminal
- **Linux:** Install xclip: `sudo apt install xclip`
- Try disabling Auto-Paste and using `Ctrl+V` manually

### Transcription is slow

- Use a smaller model (tiny or base)
- Enable GPU acceleration if you have an NVIDIA GPU
- Close other GPU-heavy applications
- The first transcription is always slower (model loading)

### Linux: No tray icon visible

Some Linux desktop environments don't show tray icons by default:
- **GNOME:** Install the AppIndicator extension
- **KDE:** Should work out of the box
- The app still works - check terminal output for status

---

## Privacy & Security

**Your data stays on your computer:**

- Audio is recorded to a temporary file
- The local Whisper model processes it
- The temp file is deleted after transcription
- No internet connection is used for transcription
- No data is sent to any servers

This makes Cog Speak ideal for:
- Confidential documents
- Medical or legal dictation
- Offline environments
- Privacy-conscious users

---

## Uninstalling

1. Close the app (right-click tray icon → Quit)
2. Delete the CogSpeak folder
3. Optionally remove config:
   - Windows: `%USERPROFILE%\.cogspeak`
   - macOS/Linux: `~/.cogspeak`

---

## Getting Help

- **Issues?** Open a GitHub issue with:
  - Your operating system
  - Steps to reproduce the problem
  - Any error messages from the console

- **Feature requests?** Open a GitHub issue describing what you'd like

---

## License

MIT License - feel free to use, modify, and distribute. See [LICENSE](LICENSE) for details.

## Acknowledgments

Built with these excellent open-source projects:

- [OpenAI Whisper](https://github.com/openai/whisper) - The speech recognition model
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) - Optimized Whisper implementation
- [pynput](https://github.com/moses-palmer/pynput) - Cross-platform input monitoring
- [pystray](https://github.com/moses-palmer/pystray) - System tray icons
