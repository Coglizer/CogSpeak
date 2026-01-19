"""Text insertion module for macOS - clipboard and paste operations."""
import subprocess
import time


class TextInsertion:
    """Handles copying text to clipboard and pasting into active window on macOS."""

    def __init__(self):
        pass

    def copy_to_clipboard(self, text: str) -> None:
        """
        Copy text to the system clipboard using pbcopy.

        Args:
            text: The text to copy
        """
        process = subprocess.Popen(
            ['pbcopy'],
            stdin=subprocess.PIPE,
            env={'LANG': 'en_US.UTF-8'}
        )
        process.communicate(text.encode('utf-8'))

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
            # Use AppleScript to send Cmd+V
            self._send_paste_keystroke()

    def _send_paste_keystroke(self) -> None:
        """Send Cmd+V keystroke using AppleScript."""
        script = '''
        tell application "System Events"
            keystroke "v" using command down
        end tell
        '''
        subprocess.run(
            ['osascript', '-e', script],
            capture_output=True,
            check=False
        )

    def type_text(self, text: str) -> None:
        """
        Type text character by character using AppleScript (alternative to paste).

        Args:
            text: The text to type
        """
        # Escape special characters for AppleScript
        escaped = text.replace('\\', '\\\\').replace('"', '\\"')
        script = f'''
        tell application "System Events"
            keystroke "{escaped}"
        end tell
        '''
        subprocess.run(
            ['osascript', '-e', script],
            capture_output=True,
            check=False
        )
