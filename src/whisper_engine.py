"""Whisper transcription engine using faster-whisper."""
import os
from pathlib import Path
from typing import Optional

from faster_whisper import WhisperModel


class WhisperEngine:
    """Local Whisper transcription using faster-whisper (CTranslate2)."""

    def __init__(self):
        self._model: Optional[WhisperModel] = None
        self._model_size: Optional[str] = None
        self._device = "cuda" if self._cuda_available() else "cpu"
        self._compute_type = "float16" if self._device == "cuda" else "int8"

    def _cuda_available(self) -> bool:
        """Check if CUDA is available."""
        try:
            import torch
            return torch.cuda.is_available()
        except ImportError:
            return False

    @property
    def is_loaded(self) -> bool:
        """Check if model is loaded."""
        return self._model is not None

    @property
    def current_model(self) -> Optional[str]:
        """Get currently loaded model size."""
        return self._model_size

    def init_whisper(self, model_size: str = "base") -> None:
        """
        Load the Whisper model.

        Args:
            model_size: One of 'tiny', 'base', 'small', 'medium', 'large-v3'
        """
        if self._model is not None and self._model_size == model_size:
            return  # Already loaded

        print(f"Loading Whisper model '{model_size}' on {self._device}...")

        self._model = WhisperModel(
            model_size,
            device=self._device,
            compute_type=self._compute_type,
            download_root=str(Path.home() / ".whisper_hotkey" / "models")
        )
        self._model_size = model_size
        print(f"Model '{model_size}' loaded successfully.")

    def transcribe(
        self,
        audio_path: Path,
        language: Optional[str] = None
    ) -> str:
        """
        Transcribe audio file to text.

        Args:
            audio_path: Path to the audio file (WAV format)
            language: Language code (e.g., 'en') or None for auto-detection

        Returns:
            Transcribed text
        """
        if self._model is None:
            raise RuntimeError("Model not loaded. Call init_whisper() first.")

        # Use None for auto-detection if language is "auto"
        lang = None if language == "auto" else language

        segments, info = self._model.transcribe(
            str(audio_path),
            language=lang,
            beam_size=5,
            vad_filter=True,  # Voice activity detection for better accuracy
            vad_parameters=dict(
                min_silence_duration_ms=500,
                speech_pad_ms=200
            )
        )

        # Combine all segments
        text_parts = []
        for segment in segments:
            text_parts.append(segment.text.strip())

        result = " ".join(text_parts)

        # Clean up temp file
        try:
            os.unlink(audio_path)
        except Exception:
            pass

        return result

    def unload(self) -> None:
        """Unload the model to free memory."""
        self._model = None
        self._model_size = None
