"""Settings UI using tkinter with scrollable content."""
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable, Optional, List, Tuple
import threading

from config_manager import ConfigManager
from audio_capture import AudioCapture


class ScrollableFrame(ttk.Frame):
    """A scrollable frame widget."""

    def __init__(self, container, *args, **kwargs):
        super().__init__(container, *args, **kwargs)

        # Create canvas and scrollbar
        self.canvas = tk.Canvas(self, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas)

        # Configure scrolling
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas_frame = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")

        # Bind canvas resize to frame width
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        # Pack widgets
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # Bind mouse wheel
        self.scrollable_frame.bind("<Enter>", self._bind_mousewheel)
        self.scrollable_frame.bind("<Leave>", self._unbind_mousewheel)

    def _on_canvas_configure(self, event):
        """Update the inner frame width when canvas resizes."""
        self.canvas.itemconfig(self.canvas_frame, width=event.width)

    def _bind_mousewheel(self, event):
        """Bind mouse wheel when mouse enters."""
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind_all("<Button-4>", self._on_mousewheel)
        self.canvas.bind_all("<Button-5>", self._on_mousewheel)

    def _unbind_mousewheel(self, event):
        """Unbind mouse wheel when mouse leaves."""
        self.canvas.unbind_all("<MouseWheel>")
        self.canvas.unbind_all("<Button-4>")
        self.canvas.unbind_all("<Button-5>")

    def _on_mousewheel(self, event):
        """Handle mouse wheel scrolling."""
        if event.num == 4:  # Linux scroll up
            self.canvas.yview_scroll(-1, "units")
        elif event.num == 5:  # Linux scroll down
            self.canvas.yview_scroll(1, "units")
        else:  # Windows/Mac
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


class SettingsUI:
    """Settings window for configuring the application."""

    def __init__(
        self,
        config_manager: ConfigManager,
        on_save: Optional[Callable] = None
    ):
        self.config_manager = config_manager
        self.on_save = on_save
        self._window: Optional[tk.Tk] = None
        self._hotkey_entry: Optional[tk.Entry] = None
        self._is_open = False

        # Microphone device mapping
        self._mic_devices: List[Tuple[Optional[int], str]] = []
        self._mic_id_to_index: dict = {}
        self._mic_index_to_id: dict = {}

    def _center_window(self, window: tk.Tk, width: int, height: int) -> None:
        """Center window on screen."""
        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        window.geometry(f"{width}x{height}+{x}+{y}")

    def _load_microphones(self) -> None:
        """Load available microphone devices."""
        self._mic_devices = AudioCapture.get_input_devices()
        self._mic_id_to_index = {}
        self._mic_index_to_id = {}

        for idx, (device_id, name) in enumerate(self._mic_devices):
            self._mic_id_to_index[device_id] = idx
            self._mic_index_to_id[idx] = device_id

    def _get_mic_display_names(self) -> List[str]:
        """Get display names for microphone dropdown."""
        return [name for _, name in self._mic_devices]

    def _get_current_mic_index(self) -> int:
        """Get the index of the currently selected microphone."""
        current_id = self.config_manager.config.microphone_device
        return self._mic_id_to_index.get(current_id, 0)

    def show(self) -> None:
        """Show the settings window."""
        if self._is_open:
            if self._window:
                self._window.lift()
            return

        self._is_open = True
        config = self.config_manager.config

        # Load microphone devices
        self._load_microphones()

        # Create window
        self._window = tk.Tk()
        self._window.title("Cog Speak Settings")
        self._window.resizable(True, True)
        self._window.minsize(450, 300)
        self._center_window(self._window, 480, 550)

        # Style
        style = ttk.Style()
        style.configure('TLabel', padding=5)
        style.configure('TButton', padding=5)
        style.configure('Header.TLabel', font=('', 10, 'bold'))

        # Create scrollable frame
        scroll_container = ScrollableFrame(self._window)
        scroll_container.pack(fill="both", expand=True, padx=5, pady=5)

        # Main content frame inside scrollable area
        main_frame = ttk.Frame(scroll_container.scrollable_frame, padding="15")
        main_frame.pack(fill="both", expand=True)

        # Configure grid columns
        main_frame.columnconfigure(0, weight=0)
        main_frame.columnconfigure(1, weight=1)

        row = 0

        # ===== Hotkey Section =====
        ttk.Label(main_frame, text="Hotkeys", style='Header.TLabel').grid(
            row=row, column=0, columnspan=2, sticky='w', pady=(0, 5)
        )
        row += 1

        # Push-to-talk hotkey
        ttk.Label(main_frame, text="Push-to-talk:").grid(
            row=row, column=0, sticky='w'
        )
        self._hotkey_var = tk.StringVar(value=config.hotkey)
        self._hotkey_entry = ttk.Entry(main_frame, textvariable=self._hotkey_var, width=25)
        self._hotkey_entry.grid(row=row, column=1, sticky='w', padx=(10, 0))
        row += 1

        ttk.Label(
            main_frame,
            text="Hold to record, release to transcribe",
            font=('', 8),
            foreground='gray'
        ).grid(row=row, column=0, columnspan=2, sticky='w', padx=(0, 0))
        row += 1

        # Toggle hotkey
        ttk.Label(main_frame, text="Toggle mode:").grid(
            row=row, column=0, sticky='w'
        )
        self._toggle_hotkey_var = tk.StringVar(value=config.toggle_hotkey)
        self._toggle_hotkey_entry = ttk.Entry(main_frame, textvariable=self._toggle_hotkey_var, width=25)
        self._toggle_hotkey_entry.grid(row=row, column=1, sticky='w', padx=(10, 0))
        row += 1

        ttk.Label(
            main_frame,
            text="Press to start, press again to stop",
            font=('', 8),
            foreground='gray'
        ).grid(row=row, column=0, columnspan=2, sticky='w')
        row += 1

        ttk.Label(
            main_frame,
            text="Format: ctrl+alt+r, ctrl+shift+space, etc.",
            font=('', 8),
            foreground='gray'
        ).grid(row=row, column=0, columnspan=2, sticky='w')
        row += 1

        # Separator
        ttk.Separator(main_frame, orient='horizontal').grid(
            row=row, column=0, columnspan=2, sticky='ew', pady=15
        )
        row += 1

        # ===== Audio Section =====
        ttk.Label(main_frame, text="Audio Settings", style='Header.TLabel').grid(
            row=row, column=0, columnspan=2, sticky='w', pady=(0, 5)
        )
        row += 1

        ttk.Label(main_frame, text="Microphone:").grid(row=row, column=0, sticky='w')
        mic_names = self._get_mic_display_names()
        self._mic_var = tk.StringVar(value=mic_names[self._get_current_mic_index()])
        self._mic_combo = ttk.Combobox(
            main_frame,
            textvariable=self._mic_var,
            values=mic_names,
            state='readonly',
            width=35
        )
        self._mic_combo.grid(row=row, column=1, sticky='ew', padx=(10, 0))
        row += 1

        # Buttons row for audio
        audio_btn_frame = ttk.Frame(main_frame)
        audio_btn_frame.grid(row=row, column=1, sticky='w', padx=(10, 0), pady=(5, 0))

        ttk.Button(
            audio_btn_frame,
            text="Refresh",
            command=self._refresh_microphones,
            width=10
        ).pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(
            audio_btn_frame,
            text="Test",
            command=self._test_microphone,
            width=10
        ).pack(side=tk.LEFT)
        row += 1

        # Separator
        ttk.Separator(main_frame, orient='horizontal').grid(
            row=row, column=0, columnspan=2, sticky='ew', pady=15
        )
        row += 1

        # ===== Whisper Section =====
        ttk.Label(main_frame, text="Whisper Settings", style='Header.TLabel').grid(
            row=row, column=0, columnspan=2, sticky='w', pady=(0, 5)
        )
        row += 1

        ttk.Label(main_frame, text="Model size:").grid(row=row, column=0, sticky='w')
        self._model_var = tk.StringVar(value=config.model_size)
        model_combo = ttk.Combobox(
            main_frame,
            textvariable=self._model_var,
            values=config.available_models,
            state='readonly',
            width=20
        )
        model_combo.grid(row=row, column=1, sticky='w', padx=(10, 0))
        row += 1

        ttk.Label(
            main_frame,
            text="Larger = more accurate but slower",
            font=('', 8),
            foreground='gray'
        ).grid(row=row, column=0, columnspan=2, sticky='w')
        row += 1

        ttk.Label(main_frame, text="Language:").grid(row=row, column=0, sticky='w')
        self._language_var = tk.StringVar(value=config.language)
        lang_values = [code for code, name in config.available_languages]
        language_combo = ttk.Combobox(
            main_frame,
            textvariable=self._language_var,
            values=lang_values,
            state='readonly',
            width=20
        )
        language_combo.grid(row=row, column=1, sticky='w', padx=(10, 0))
        row += 1

        # Separator
        ttk.Separator(main_frame, orient='horizontal').grid(
            row=row, column=0, columnspan=2, sticky='ew', pady=15
        )
        row += 1

        # ===== Output Section =====
        ttk.Label(main_frame, text="Output Settings", style='Header.TLabel').grid(
            row=row, column=0, columnspan=2, sticky='w', pady=(0, 5)
        )
        row += 1

        self._auto_paste_var = tk.BooleanVar(value=config.auto_paste)
        auto_paste_check = ttk.Checkbutton(
            main_frame,
            text="Auto-paste after transcription",
            variable=self._auto_paste_var
        )
        auto_paste_check.grid(row=row, column=0, columnspan=2, sticky='w')
        row += 1

        ttk.Label(
            main_frame,
            text="If disabled, text is only copied to clipboard",
            font=('', 8),
            foreground='gray'
        ).grid(row=row, column=0, columnspan=2, sticky='w')
        row += 1

        # Add some padding at the bottom of scrollable content
        ttk.Label(main_frame, text="").grid(row=row, column=0, pady=10)
        row += 1

        # ===== Buttons (fixed at bottom, outside scroll area) =====
        button_frame = ttk.Frame(self._window)
        button_frame.pack(fill='x', padx=15, pady=15)

        # Center the buttons
        button_inner = ttk.Frame(button_frame)
        button_inner.pack()

        ttk.Button(
            button_inner,
            text="Save",
            command=self._on_save,
            width=12
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            button_inner,
            text="Cancel",
            command=self._on_cancel,
            width=12
        ).pack(side=tk.LEFT, padx=5)

        # Handle window close
        self._window.protocol("WM_DELETE_WINDOW", self._on_cancel)

        # Run the window
        self._window.mainloop()

    def _refresh_microphones(self) -> None:
        """Refresh the microphone device list."""
        self._load_microphones()
        mic_names = self._get_mic_display_names()
        self._mic_combo['values'] = mic_names

        # Try to keep current selection, or reset to default
        current_name = self._mic_var.get()
        if current_name in mic_names:
            self._mic_combo.set(current_name)
        else:
            self._mic_combo.current(0)

        print(f"Refreshed microphones: {len(mic_names)} devices found")

    def _test_microphone(self) -> None:
        """Test the selected microphone."""
        device_id = self._get_selected_mic_id()
        device_name = self._mic_var.get()

        print(f"Testing microphone: {device_name} (ID: {device_id})")

        if AudioCapture.test_device(device_id):
            messagebox.showinfo(
                "Microphone Test",
                f"Success!\n\nMicrophone '{device_name}' is working correctly."
            )
        else:
            messagebox.showerror(
                "Microphone Test",
                f"Failed!\n\nCould not open microphone '{device_name}'.\n\n"
                "Please check:\n"
                "- The device is connected\n"
                "- No other app is using it\n"
                "- Microphone permissions are granted"
            )

    def _get_selected_mic_id(self) -> Optional[int]:
        """Get the device ID of the selected microphone."""
        selected_name = self._mic_var.get()
        for idx, (device_id, name) in enumerate(self._mic_devices):
            if name == selected_name:
                return device_id
        return None

    def _on_save(self) -> None:
        """Save settings and close."""
        new_model = self._model_var.get()
        old_model = self.config_manager.config.model_size

        new_mic = self._get_selected_mic_id()
        old_mic = self.config_manager.config.microphone_device

        self.config_manager.update(
            hotkey=self._hotkey_var.get().lower().strip(),
            toggle_hotkey=self._toggle_hotkey_var.get().lower().strip(),
            model_size=new_model,
            language=self._language_var.get(),
            auto_paste=self._auto_paste_var.get(),
            microphone_device=new_mic
        )

        if self.on_save:
            # Pass whether model changed (requires reload) and if mic changed
            self.on_save(
                model_changed=(new_model != old_model),
                mic_changed=(new_mic != old_mic)
            )

        self._close()

    def _on_cancel(self) -> None:
        """Cancel and close without saving."""
        self._close()

    def _close(self) -> None:
        """Close the window."""
        self._is_open = False
        if self._window:
            self._window.destroy()
            self._window = None


def show_settings_window(
    config_manager: ConfigManager,
    on_save: Optional[Callable] = None
) -> None:
    """Show settings window in a new thread."""
    ui = SettingsUI(config_manager, on_save)
    ui.show()
