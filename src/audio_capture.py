"""Audio capture module for microphone recording."""
import tempfile
import wave
import threading
from pathlib import Path
from typing import Optional, Callable, List, Tuple

import numpy as np
import sounddevice as sd


class AudioCapture:
    """Handles microphone recording with push-to-talk functionality."""

    def __init__(
        self,
        sample_rate: int = 16000,
        max_seconds: int = 120,
        device_id: Optional[int] = None
    ):
        self.sample_rate = sample_rate
        self.max_seconds = max_seconds
        self.channels = 1  # Mono for Whisper
        self.device_id = device_id  # None = system default

        self._is_recording = False
        self._audio_data: list = []
        self._stream: Optional[sd.InputStream] = None
        self._lock = threading.Lock()

        # Log initial device
        print(f"AudioCapture initialized with device: {self.get_device_name(device_id)}")

    def set_device(self, device_id: Optional[int]) -> bool:
        """
        Set the input device to use for recording.

        Returns:
            True if device was set successfully, False otherwise
        """
        # Validate device exists
        if device_id is not None:
            try:
                devices = sd.query_devices()
                if device_id < 0 or device_id >= len(devices):
                    print(f"Invalid device ID: {device_id}")
                    return False
                if devices[device_id]['max_input_channels'] <= 0:
                    print(f"Device {device_id} is not an input device")
                    return False
            except Exception as e:
                print(f"Error validating device: {e}")
                return False

        old_device = self.device_id
        self.device_id = device_id
        print(f"Microphone switched from {self.get_device_name(old_device)} to {self.get_device_name(device_id)}")
        return True

    @property
    def is_recording(self) -> bool:
        """Check if currently recording."""
        return self._is_recording

    def start_recording(self, on_status_change: Optional[Callable] = None) -> None:
        """Start recording from the selected microphone."""
        with self._lock:
            if self._is_recording:
                return

            self._audio_data = []
            self._is_recording = True

            def audio_callback(indata, frames, time, status):
                if status:
                    print(f"Audio callback status: {status}")
                if self._is_recording:
                    self._audio_data.append(indata.copy())

            try:
                device_name = self.get_device_name(self.device_id)
                print(f"Starting recording with device: {device_name} (ID: {self.device_id})")

                self._stream = sd.InputStream(
                    samplerate=self.sample_rate,
                    channels=self.channels,
                    dtype=np.float32,
                    callback=audio_callback,
                    blocksize=1024,
                    device=self.device_id  # None uses system default
                )
                self._stream.start()

                if on_status_change:
                    on_status_change("recording")

            except sd.PortAudioError as e:
                print(f"PortAudio error starting recording: {e}")
                print(f"  Device ID: {self.device_id}")
                print(f"  Available devices: {[d['name'] for d in sd.query_devices() if d['max_input_channels'] > 0]}")
                self._is_recording = False
                if on_status_change:
                    on_status_change("error")
            except Exception as e:
                print(f"Error starting recording: {e}")
                self._is_recording = False
                if on_status_change:
                    on_status_change("error")

    def stop_recording(self, on_status_change: Optional[Callable] = None) -> Optional[Path]:
        """Stop recording and save to a temporary WAV file."""
        with self._lock:
            if not self._is_recording:
                return None

            self._is_recording = False

            if self._stream:
                self._stream.stop()
                self._stream.close()
                self._stream = None

            if not self._audio_data:
                print("No audio data captured")
                return None

            # Combine all audio chunks
            audio_array = np.concatenate(self._audio_data, axis=0)
            duration = len(audio_array) / self.sample_rate
            print(f"Captured {duration:.1f} seconds of audio")

            # Convert float32 [-1, 1] to int16
            audio_int16 = (audio_array * 32767).astype(np.int16)

            # Save to temp file
            temp_file = tempfile.NamedTemporaryFile(
                suffix='.wav',
                delete=False,
                prefix='whisper_'
            )
            temp_path = Path(temp_file.name)
            temp_file.close()

            with wave.open(str(temp_path), 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(2)  # 16-bit
                wf.setframerate(self.sample_rate)
                wf.writeframes(audio_int16.tobytes())

            if on_status_change:
                on_status_change("transcribing")

            return temp_path

    @staticmethod
    def get_input_devices() -> List[Tuple[Optional[int], str]]:
        """
        Get list of available input devices.

        Returns:
            List of tuples: (device_id, device_name)
            First item is always (None, "System Default")
        """
        devices = [(None, "System Default")]
        try:
            all_devices = sd.query_devices()
            for i, dev in enumerate(all_devices):
                if dev['max_input_channels'] > 0:
                    # Include device index in name for clarity
                    name = f"{dev['name']}"
                    devices.append((i, name))
        except Exception as e:
            print(f"Error querying devices: {e}")
        return devices

    @staticmethod
    def get_device_name(device_id: Optional[int]) -> str:
        """Get the name of a device by its ID."""
        if device_id is None:
            return "System Default"
        try:
            devices = sd.query_devices()
            if 0 <= device_id < len(devices):
                return devices[device_id]['name']
        except Exception:
            pass
        return f"Device {device_id}"

    @staticmethod
    def test_device(device_id: Optional[int]) -> bool:
        """
        Test if a device can be opened for recording.

        Returns:
            True if device works, False otherwise
        """
        try:
            stream = sd.InputStream(
                samplerate=16000,
                channels=1,
                dtype=np.float32,
                device=device_id,
                blocksize=1024
            )
            stream.start()
            stream.stop()
            stream.close()
            return True
        except Exception as e:
            print(f"Device test failed: {e}")
            return False
