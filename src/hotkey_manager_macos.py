"""Global hotkey manager for macOS using pynput."""
import threading
from typing import Callable, Optional, Set
from pynput import keyboard


class HotkeyManager:
    """Manages global hotkey registration and callbacks for macOS."""

    def __init__(self):
        self._listener: Optional[keyboard.Listener] = None
        self._hotkey: str = ""
        self._on_press_callback: Optional[Callable] = None
        self._on_release_callback: Optional[Callable] = None
        self._required_keys: Set[str] = set()
        self._pressed_keys: Set[str] = set()
        self._hotkey_active = False
        self._lock = threading.Lock()

    def _parse_hotkey(self, hotkey: str) -> Set[str]:
        """Parse hotkey string into set of key names."""
        keys = set()
        parts = hotkey.lower().replace(' ', '').split('+')

        for part in parts:
            # Map common names to pynput key names (macOS)
            key_map = {
                'ctrl': 'ctrl',
                'control': 'ctrl',
                'alt': 'alt',
                'option': 'alt',
                'opt': 'alt',
                'shift': 'shift',
                'cmd': 'cmd',
                'command': 'cmd',
                'super': 'cmd',
                'win': 'cmd',
            }
            keys.add(key_map.get(part, part))

        return keys

    def _get_key_name(self, key) -> Optional[str]:
        """Get normalized key name from pynput key."""
        try:
            # Check for special keys
            if hasattr(key, 'name'):
                name = key.name.lower()
                # Normalize modifiers for macOS
                if name in ('ctrl_l', 'ctrl_r', 'ctrl'):
                    return 'ctrl'
                if name in ('alt_l', 'alt_r', 'alt', 'alt_gr'):
                    return 'alt'
                if name in ('shift', 'shift_l', 'shift_r'):
                    return 'shift'
                if name in ('cmd', 'cmd_l', 'cmd_r'):
                    return 'cmd'
                return name
            # Regular character key
            if hasattr(key, 'char') and key.char:
                return key.char.lower()
        except AttributeError:
            pass
        return None

    def _on_press(self, key) -> None:
        """Handle key press events."""
        key_name = self._get_key_name(key)
        if not key_name:
            return

        with self._lock:
            self._pressed_keys.add(key_name)

            # Check if all required keys are pressed
            if self._required_keys.issubset(self._pressed_keys):
                if not self._hotkey_active:
                    self._hotkey_active = True
                    if self._on_press_callback:
                        threading.Thread(
                            target=self._on_press_callback,
                            daemon=True
                        ).start()

    def _on_release(self, key) -> None:
        """Handle key release events."""
        key_name = self._get_key_name(key)
        if not key_name:
            return

        with self._lock:
            self._pressed_keys.discard(key_name)

            # If any required key is released, trigger release callback
            if self._hotkey_active and not self._required_keys.issubset(self._pressed_keys):
                self._hotkey_active = False
                if self._on_release_callback:
                    threading.Thread(
                        target=self._on_release_callback,
                        daemon=True
                    ).start()

    def register_hotkey(
        self,
        hotkey: str,
        on_press: Callable,
        on_release: Callable
    ) -> None:
        """
        Register a global hotkey with press and release callbacks.

        Args:
            hotkey: Hotkey string like "cmd+shift+r" or "ctrl+alt+r"
            on_press: Callback for when hotkey is pressed
            on_release: Callback for when hotkey is released
        """
        self.unregister()

        self._hotkey = hotkey
        self._required_keys = self._parse_hotkey(hotkey)
        self._on_press_callback = on_press
        self._on_release_callback = on_release
        self._pressed_keys = set()
        self._hotkey_active = False

        self._listener = keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release
        )
        self._listener.start()

    def unregister(self) -> None:
        """Stop listening for hotkeys."""
        if self._listener:
            self._listener.stop()
            self._listener = None

    def is_running(self) -> bool:
        """Check if listener is active."""
        return self._listener is not None and self._listener.is_alive()
