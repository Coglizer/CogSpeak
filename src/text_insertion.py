"""Text insertion module for clipboard and paste operations."""
import time
import pyperclip
import pyautogui


class TextInsertion:
    """Handles copying text to clipboard and pasting into active window."""

    def __init__(self):
        # Disable pyautogui fail-safe for smoother operation
        pyautogui.FAILSAFE = False
        # Small pause between keystrokes
        pyautogui.PAUSE = 0.02

    def copy_to_clipboard(self, text: str) -> None:
        """
        Copy text to the system clipboard.

        Args:
            text: The text to copy
        """
        pyperclip.copy(text)

    def insert_text_at_cursor(self, text: str, auto_paste: bool = True) -> None:
        """
        Insert text at the current cursor position.

        Args:
            text: The text to insert
            auto_paste: If True, automatically paste after copying to clipboard
        """
        # Always copy to clipboard first
        self.copy_to_clipboard(text)

        if auto_paste:
            # Small delay to ensure clipboard is ready
            time.sleep(0.05)
            # Send Ctrl+V to paste
            pyautogui.hotkey('ctrl', 'v')

    def type_text(self, text: str, interval: float = 0.01) -> None:
        """
        Type text character by character (alternative to paste).

        Args:
            text: The text to type
            interval: Delay between keystrokes in seconds
        """
        pyautogui.typewrite(text, interval=interval)
