"""Configuration management for WhisperApp."""
import json
import os
from pathlib import Path
from dataclasses import dataclass, asdict, field
from typing import Optional


@dataclass
class AppConfig:
    """Application configuration."""
    # Hotkey settings
    hotkey: str = "ctrl+alt+r"  # Push-to-talk: hold to record, release to transcribe
    toggle_hotkey: str = "ctrl+alt+t"  # Toggle mode: press to start, press again to stop

    # Whisper settings
    model_size: str = "base"  # tiny, base, small, medium, large-v3
    language: str = "en"  # Language code or "auto" for detection

    # Output settings
    auto_paste: bool = True  # If True, auto-paste after copying to clipboard

    # Audio settings
    sample_rate: int = 16000
    max_recording_seconds: int = 120
    microphone_device: Optional[int] = None  # None = system default

    # Available model sizes for UI
    available_models: list = field(default_factory=lambda: [
        "tiny", "base", "small", "medium", "large-v3"
    ])

    # Common languages
    available_languages: list = field(default_factory=lambda: [
        ("auto", "Auto-detect"),
        ("en", "English"),
        ("es", "Spanish"),
        ("fr", "French"),
        ("de", "German"),
        ("it", "Italian"),
        ("pt", "Portuguese"),
        ("nl", "Dutch"),
        ("pl", "Polish"),
        ("ru", "Russian"),
        ("zh", "Chinese"),
        ("ja", "Japanese"),
        ("ko", "Korean"),
    ])


class ConfigManager:
    """Manages loading and saving configuration."""

    def __init__(self):
        self.config_dir = Path.home() / ".cogspeak"
        self.config_file = self.config_dir / "config.json"
        self.config = self._load_config()

    def _load_config(self) -> AppConfig:
        """Load configuration from file or return defaults."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    data = json.load(f)
                # Filter out non-init fields
                valid_fields = {
                    'hotkey', 'toggle_hotkey', 'model_size', 'language', 'auto_paste',
                    'sample_rate', 'max_recording_seconds', 'microphone_device'
                }
                filtered_data = {k: v for k, v in data.items() if k in valid_fields}
                return AppConfig(**filtered_data)
            except (json.JSONDecodeError, TypeError) as e:
                print(f"Error loading config: {e}, using defaults")
        return AppConfig()

    def save_config(self) -> None:
        """Save current configuration to file."""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        with open(self.config_file, 'w') as f:
            data = asdict(self.config)
            # Don't save the available_* lists
            data.pop('available_models', None)
            data.pop('available_languages', None)
            json.dump(data, f, indent=2)

    def update(self, **kwargs) -> None:
        """Update configuration values."""
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
        self.save_config()
