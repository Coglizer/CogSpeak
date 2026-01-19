"""Text insertion module for Linux - clipboard and paste operations."""
import subprocess
import time
import os
import shutil


class TextInsertion:
    """Handles copying text to clipboard and pasting into active window on Linux."""

    def __init__(self):
        self._display_server = self._detect_display_server()
        self._clipboard_tool = self._find_clipboard_tool()
        self._paste_tool = self._find_paste_tool()

    def _detect_display_server(self) -> str:
        """Detect whether running on X11 or Wayland."""
        xdg_session = os.environ.get('XDG_SESSION_TYPE', '').lower()
        if xdg_session == 'wayland':
            return 'wayland'
        elif xdg_session == 'x11':
            return 'x11'
        # Fallback detection
        if os.environ.get('WAYLAND_DISPLAY'):
            return 'wayland'
        if os.environ.get('DISPLAY'):
            return 'x11'
        return 'x11'  # Default to X11

    def _find_clipboard_tool(self) -> str:
        """Find available clipboard tool."""
        if self._display_server == 'wayland':
            if shutil.which('wl-copy'):
                return 'wl-copy'
        # X11 or fallback
        if shutil.which('xclip'):
            return 'xclip'
        if shutil.which('xsel'):
            return 'xsel'
        return 'xclip'  # Default, may fail if not installed

    def _find_paste_tool(self) -> str:
        """Find available paste simulation tool."""
        if self._display_server == 'wayland':
            if shutil.which('wtype'):
                return 'wtype'
            if shutil.which('ydotool'):
                return 'ydotool'
        # X11 or fallback
        if shutil.which('xdotool'):
            return 'xdotool'
        return 'xdotool'  # Default, may fail if not installed

    def copy_to_clipboard(self, text: str) -> None:
        """
        Copy text to the system clipboard.

        Args:
            text: The text to copy
        """
        try:
            if self._clipboard_tool == 'wl-copy':
                process = subprocess.Popen(
                    ['wl-copy'],
                    stdin=subprocess.PIPE,
                    env={**os.environ, 'LANG': 'en_US.UTF-8'}
                )
                process.communicate(text.encode('utf-8'))
            elif self._clipboard_tool == 'xclip':
                process = subprocess.Popen(
                    ['xclip', '-selection', 'clipboard'],
                    stdin=subprocess.PIPE,
                    env={**os.environ, 'LANG': 'en_US.UTF-8'}
                )
                process.communicate(text.encode('utf-8'))
            elif self._clipboard_tool == 'xsel':
                process = subprocess.Popen(
                    ['xsel', '--clipboard', '--input'],
                    stdin=subprocess.PIPE,
                    env={**os.environ, 'LANG': 'en_US.UTF-8'}
                )
                process.communicate(text.encode('utf-8'))
        except Exception as e:
            print(f"Clipboard error: {e}")

    def insert_text_at_cursor(self, text: str, auto_paste: bool = True) -> None:
        """
        Insert text at the current cursor position.

        Args:
            text: The text to insert
            auto_paste: If True, automatically paste after copying to clipboard
        """
        # Copy to clipboard
        self.copy_to_clipboard(text)

        if auto_paste:
            # Small delay to ensure clipboard is ready
            time.sleep(0.05)
            # Send Ctrl+V to paste
            self._send_paste_keystroke()

    def _send_paste_keystroke(self) -> None:
        """Send Ctrl+V keystroke to paste."""
        try:
            if self._paste_tool == 'xdotool':
                subprocess.run(
                    ['xdotool', 'key', '--clearmodifiers', 'ctrl+v'],
                    capture_output=True,
                    check=False
                )
            elif self._paste_tool == 'wtype':
                # wtype for Wayland - send Ctrl+V
                subprocess.run(
                    ['wtype', '-M', 'ctrl', '-P', 'v', '-m', 'ctrl'],
                    capture_output=True,
                    check=False
                )
            elif self._paste_tool == 'ydotool':
                # ydotool for Wayland
                subprocess.run(
                    ['ydotool', 'key', '29:1', '47:1', '47:0', '29:0'],  # Ctrl+V key codes
                    capture_output=True,
                    check=False
                )
        except Exception as e:
            print(f"Paste keystroke error: {e}")

    def type_text(self, text: str) -> None:
        """
        Type text character by character (alternative to paste).

        Args:
            text: The text to type
        """
        try:
            if self._paste_tool == 'xdotool':
                subprocess.run(
                    ['xdotool', 'type', '--clearmodifiers', '--', text],
                    capture_output=True,
                    check=False
                )
            elif self._paste_tool == 'wtype':
                subprocess.run(
                    ['wtype', text],
                    capture_output=True,
                    check=False
                )
            elif self._paste_tool == 'ydotool':
                subprocess.run(
                    ['ydotool', 'type', '--', text],
                    capture_output=True,
                    check=False
                )
        except Exception as e:
            print(f"Type text error: {e}")

    def get_system_info(self) -> dict:
        """Get information about the detected system configuration."""
        return {
            'display_server': self._display_server,
            'clipboard_tool': self._clipboard_tool,
            'paste_tool': self._paste_tool
        }
