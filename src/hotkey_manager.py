"""Global hotkey manager using pynput."""
import threading
from typing import Callable, Optional, Set, Dict
from dataclasses import dataclass
from pynput import keyboard


@dataclass
class HotkeyBinding:
    """Represents a registered hotkey binding."""
    required_keys: Set[str]
    on_press: Optional[Callable] = None
    on_release: Optional[Callable] = None
    is_active: bool = False


class HotkeyManager:
    """Manages global hotkey registration and callbacks."""

    def __init__(self):
        self._listener: Optional[keyboard.Listener] = None
        self._bindings: Dict[str, HotkeyBinding] = {}  # name -> binding
        self._pressed_keys: Set[str] = set()
        self._lock = threading.Lock()

    def _parse_hotkey(self, hotkey: str) -> Set[str]:
        """Parse hotkey string into set of key names."""
        keys = set()
        parts = hotkey.lower().replace(' ', '').split('+')

        for part in parts:
            # Map common names to pynput key names
            key_map = {
                'ctrl': 'ctrl_l',
                'control': 'ctrl_l',
                'alt': 'alt_l',
                'shift': 'shift',
                'cmd': 'cmd',
                'win': 'cmd',
                'super': 'cmd',
            }
            keys.add(key_map.get(part, part))

        return keys

    def _get_key_name(self, key) -> Optional[str]:
        """Get normalized key name from pynput key."""
        try:
            # Check for special keys (modifiers, function keys, etc.)
            if hasattr(key, 'name') and key.name:
                name = key.name.lower()
                # Normalize left/right modifiers
                if name in ('ctrl_l', 'ctrl_r'):
                    return 'ctrl_l'
                if name in ('alt_l', 'alt_r', 'alt_gr'):
                    return 'alt_l'
                if name in ('shift', 'shift_l', 'shift_r'):
                    return 'shift'
                return name

            # Regular character key - try char first
            if hasattr(key, 'char') and key.char:
                return key.char.lower()

            # Fallback: use virtual key code for letters/numbers when modifiers are held
            # On Windows, when Ctrl/Alt are held, key.char is None but vk still works
            if hasattr(key, 'vk') and key.vk:
                vk = key.vk
                # A-Z: vk codes 65-90
                if 65 <= vk <= 90:
                    return chr(vk).lower()
                # 0-9: vk codes 48-57
                if 48 <= vk <= 57:
                    return chr(vk)
                # Numpad 0-9: vk codes 96-105
                if 96 <= vk <= 105:
                    return str(vk - 96)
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

            # Check all registered bindings
            for name, binding in self._bindings.items():
                if binding.required_keys.issubset(self._pressed_keys):
                    if not binding.is_active:
                        binding.is_active = True
                        if binding.on_press:
                            threading.Thread(
                                target=binding.on_press,
                                daemon=True
                            ).start()

    def _on_release(self, key) -> None:
        """Handle key release events."""
        key_name = self._get_key_name(key)
        if not key_name:
            return

        with self._lock:
            self._pressed_keys.discard(key_name)

            # Check all registered bindings
            for name, binding in self._bindings.items():
                if binding.is_active and not binding.required_keys.issubset(self._pressed_keys):
                    binding.is_active = False
                    if binding.on_release:
                        threading.Thread(
                            target=binding.on_release,
                            daemon=True
                        ).start()

    def _ensure_listener(self) -> None:
        """Ensure the keyboard listener is running."""
        if self._listener is None or not self._listener.is_alive():
            self._listener = keyboard.Listener(
                on_press=self._on_press,
                on_release=self._on_release
            )
            self._listener.start()

    def register_hotkey(
        self,
        hotkey: str,
        on_press: Callable,
        on_release: Optional[Callable] = None,
        name: Optional[str] = None
    ) -> str:
        """
        Register a global hotkey with press and release callbacks.

        Args:
            hotkey: Hotkey string like "ctrl+alt+r"
            on_press: Callback for when hotkey is pressed
            on_release: Callback for when hotkey is released (optional)
            name: Unique name for this binding (optional, defaults to hotkey string)

        Returns:
            The name of the registered binding
        """
        binding_name = name or hotkey

        with self._lock:
            self._bindings[binding_name] = HotkeyBinding(
                required_keys=self._parse_hotkey(hotkey),
                on_press=on_press,
                on_release=on_release,
                is_active=False
            )

        self._ensure_listener()
        return binding_name

    def unregister(self, name: Optional[str] = None) -> None:
        """
        Unregister a hotkey binding or all bindings.

        Args:
            name: Name of the binding to remove. If None, removes all bindings.
        """
        with self._lock:
            if name is None:
                self._bindings.clear()
            elif name in self._bindings:
                del self._bindings[name]

            # Stop listener if no bindings remain
            if not self._bindings and self._listener:
                self._listener.stop()
                self._listener = None

    def unregister_all(self) -> None:
        """Unregister all hotkey bindings and stop the listener."""
        self.unregister(None)

    def is_running(self) -> bool:
        """Check if listener is active."""
        return self._listener is not None and self._listener.is_alive()
