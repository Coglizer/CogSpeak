"""Main application entry point for Cog Speak."""
import sys
import platform
import threading
import time
from pathlib import Path

from config_manager import ConfigManager
from audio_capture import AudioCapture
from whisper_engine import WhisperEngine

# Platform-specific imports
IS_MACOS = platform.system() == "Darwin"
IS_WINDOWS = platform.system() == "Windows"
IS_LINUX = platform.system() == "Linux"

if IS_MACOS:
    from text_insertion_macos import TextInsertion
    from hotkey_manager_macos import HotkeyManager
    from tray_icon_macos import TrayIcon
elif IS_LINUX:
    from text_insertion_linux import TextInsertion
    from hotkey_manager import HotkeyManager  # pynput works on Linux
    from tray_icon_linux import TrayIcon
else:
    # Windows
    from text_insertion import TextInsertion
    from hotkey_manager import HotkeyManager
    from tray_icon import TrayIcon

from settings_ui import show_settings_window


class CogSpeakApp:
    """Main application orchestrating all modules."""

    def __init__(self):
        # Initialize modules
        self.config_manager = ConfigManager()

        # Set platform-appropriate default hotkeys if needed
        if IS_MACOS and self.config_manager.config.hotkey == "ctrl+alt+r":
            self.config_manager.update(hotkey="cmd+shift+r")
        if IS_MACOS and self.config_manager.config.toggle_hotkey == "ctrl+alt+t":
            self.config_manager.update(toggle_hotkey="cmd+shift+t")

        self.audio_capture = AudioCapture(
            sample_rate=self.config_manager.config.sample_rate,
            max_seconds=self.config_manager.config.max_recording_seconds,
            device_id=self.config_manager.config.microphone_device
        )
        self.whisper_engine = WhisperEngine()
        self.text_insertion = TextInsertion()
        self.hotkey_manager = HotkeyManager()
        self.tray_icon = TrayIcon(
            on_settings=self._show_settings,
            on_quit=self._quit
        )

        self._running = True
        self._processing = False

        # Toggle mode state
        self._toggle_mode_active = False
        self._toggle_thread: threading.Thread = None

    # ===== Push-to-Talk Mode =====

    def _on_hotkey_press(self) -> None:
        """Handle push-to-talk hotkey press - start recording."""
        if self._processing or self._toggle_mode_active:
            return

        print("Recording started (push-to-talk)...")
        self.audio_capture.start_recording(
            on_status_change=self.tray_icon.set_status
        )

    def _on_hotkey_release(self) -> None:
        """Handle push-to-talk hotkey release - stop recording and transcribe."""
        if self._processing or self._toggle_mode_active:
            return

        if not self.audio_capture.is_recording:
            return

        self._processing = True
        self._transcribe_and_insert()
        self._processing = False

    # ===== Toggle Mode (Continuous Recording) =====

    def _on_toggle_hotkey(self) -> None:
        """Handle toggle hotkey press - start or stop continuous recording."""
        if self._processing:
            return

        if self._toggle_mode_active:
            # Stop toggle mode
            self._stop_toggle_mode()
        else:
            # Start toggle mode
            self._start_toggle_mode()

    def _start_toggle_mode(self) -> None:
        """Start continuous recording mode."""
        if self._toggle_mode_active:
            return

        self._toggle_mode_active = True
        print("=" * 40)
        print("CONTINUOUS RECORDING STARTED")
        print(f"Press {self.config_manager.config.toggle_hotkey} again to stop")
        print("=" * 40)

        self.audio_capture.start_recording(
            on_status_change=self.tray_icon.set_status
        )

    def _stop_toggle_mode(self) -> None:
        """Stop continuous recording mode and transcribe."""
        if not self._toggle_mode_active:
            return

        print("=" * 40)
        print("CONTINUOUS RECORDING STOPPED")
        print("=" * 40)

        self._toggle_mode_active = False
        self._processing = True

        if self.audio_capture.is_recording:
            self._transcribe_and_insert()

        self._processing = False

    # ===== Shared Transcription Logic =====

    def _transcribe_and_insert(self) -> None:
        """Stop recording, transcribe, and insert text."""
        print("Transcribing...")
        audio_path = self.audio_capture.stop_recording(
            on_status_change=self.tray_icon.set_status
        )

        if audio_path:
            try:
                text = self.whisper_engine.transcribe(
                    audio_path,
                    language=self.config_manager.config.language
                )

                if text.strip():
                    print(f"Transcribed: {text}")
                    self.text_insertion.insert_text_at_cursor(
                        text,
                        auto_paste=self.config_manager.config.auto_paste
                    )
                else:
                    print("No speech detected.")

            except Exception as e:
                print(f"Transcription error: {e}")
                self.tray_icon.set_status("error")
                time.sleep(1)

        self.tray_icon.set_status("idle")

    # ===== Settings & Lifecycle =====

    def _show_settings(self) -> None:
        """Show settings window."""
        show_settings_window(
            self.config_manager,
            on_save=self._on_settings_saved
        )

    def _on_settings_saved(self, model_changed: bool = False, mic_changed: bool = False) -> None:
        """Handle settings save."""
        self._register_hotkeys()

        if model_changed:
            print("Model changed, reloading...")
            self.whisper_engine.unload()
            self._load_whisper_model()

        if mic_changed:
            new_device = self.config_manager.config.microphone_device
            device_name = AudioCapture.get_device_name(new_device)
            print(f"Microphone changed to: {device_name}")
            self.audio_capture.set_device(new_device)

    def _register_hotkeys(self) -> None:
        """Register both hotkeys."""
        self.hotkey_manager.unregister_all()

        config = self.config_manager.config

        # Push-to-talk hotkey
        hotkey = config.hotkey
        print(f"Registering push-to-talk hotkey: {hotkey}")
        print(f"  Required keys: {self.hotkey_manager._parse_hotkey(hotkey)}")
        self.hotkey_manager.register_hotkey(
            hotkey,
            on_press=self._on_hotkey_press,
            on_release=self._on_hotkey_release,
            name="push_to_talk"
        )

        # Toggle mode hotkey (only fires on press, no release action)
        toggle_hotkey = config.toggle_hotkey
        print(f"Registering toggle hotkey: {toggle_hotkey}")
        print(f"  Required keys: {self.hotkey_manager._parse_hotkey(toggle_hotkey)}")
        self.hotkey_manager.register_hotkey(
            toggle_hotkey,
            on_press=self._on_toggle_hotkey,
            on_release=None,
            name="toggle_mode"
        )

        print(f"Hotkey listener started: {self.hotkey_manager.is_running()}")

    def _load_whisper_model(self) -> None:
        """Load the Whisper model."""
        model_size = self.config_manager.config.model_size
        self.whisper_engine.init_whisper(model_size)

    def _quit(self) -> None:
        """Quit the application."""
        print("Shutting down...")
        self._running = False

        # Stop toggle mode if active
        if self._toggle_mode_active:
            self._toggle_mode_active = False
            if self.audio_capture.is_recording:
                self.audio_capture.stop_recording()

        self.hotkey_manager.unregister_all()
        self.whisper_engine.unload()

    def run(self) -> None:
        """Run the application."""
        print("=" * 50)
        print("Cog Speak - Global Voice-to-Text")
        print(f"Platform: {platform.system()}")
        print("=" * 50)

        # Load Whisper model (this may take a moment)
        print("\nInitializing Whisper model...")
        self._load_whisper_model()

        # Register hotkeys
        self._register_hotkeys()

        # Start tray icon
        self.tray_icon.start()

        config = self.config_manager.config
        mic_name = AudioCapture.get_device_name(config.microphone_device)
        print(f"\nReady!")
        print(f"  Push-to-talk: {config.hotkey} (hold to record)")
        print(f"  Toggle mode:  {config.toggle_hotkey} (press to start/stop)")
        print(f"  Microphone:   {mic_name}")
        if IS_MACOS:
            print("\nClick the menu bar icon for settings.")
        else:
            print("\nRight-click the tray icon for settings.")
        print("-" * 50)

        # Keep the main thread alive
        try:
            while self._running:
                time.sleep(0.1)
        except KeyboardInterrupt:
            self._quit()

        print("Goodbye!")


def main():
    """Main entry point."""
    app = CogSpeakApp()
    app.run()


if __name__ == "__main__":
    main()
