"""macOS menu bar icon with status feedback using rumps."""
import threading
from typing import Callable, Optional

# Try rumps first (better macOS integration), fall back to pystray
try:
    import rumps
    HAS_RUMPS = True
except ImportError:
    HAS_RUMPS = False
    from PIL import Image, ImageDraw
    import pystray


class TrayIconRumps:
    """macOS menu bar app using rumps (native feel)."""

    STATUS_ICONS = {
        "idle": "🎙️",
        "recording": "🔴",
        "transcribing": "⏳",
        "error": "⚠️",
    }

    def __init__(
        self,
        on_settings: Optional[Callable] = None,
        on_quit: Optional[Callable] = None
    ):
        self._on_settings = on_settings
        self._on_quit = on_quit
        self._status = "idle"
        self._app: Optional[rumps.App] = None

    def start(self) -> None:
        """Start the menu bar app."""
        self._app = rumps.App(
            "Cog Speak",
            title=self.STATUS_ICONS["idle"],
            quit_button=None  # We'll add our own
        )

        # Add menu items
        self._app.menu = [
            rumps.MenuItem("Cog Speak - Ready", callback=None),
            None,  # Separator
            rumps.MenuItem("Settings", callback=self._settings_clicked),
            None,  # Separator
            rumps.MenuItem("Quit", callback=self._quit_clicked),
        ]

        # Run in background thread
        threading.Thread(target=self._app.run, daemon=True).start()

    def _settings_clicked(self, sender) -> None:
        """Handle settings click."""
        if self._on_settings:
            threading.Thread(target=self._on_settings, daemon=True).start()

    def _quit_clicked(self, sender) -> None:
        """Handle quit click."""
        if self._on_quit:
            self._on_quit()
        rumps.quit_application()

    def stop(self) -> None:
        """Stop the app."""
        if self._app:
            rumps.quit_application()

    def set_status(self, status: str) -> None:
        """Update the menu bar icon status."""
        self._status = status
        if self._app:
            self._app.title = self.STATUS_ICONS.get(status, self.STATUS_ICONS["idle"])

            tooltips = {
                "idle": "Cog Speak - Ready",
                "recording": "Cog Speak - Recording...",
                "transcribing": "Cog Speak - Transcribing...",
                "error": "Cog Speak - Error",
            }
            # Update first menu item text
            if self._app.menu:
                first_item = list(self._app.menu.values())[0]
                if hasattr(first_item, 'title'):
                    first_item.title = tooltips.get(status, "Cog Speak")

    @property
    def status(self) -> str:
        return self._status


class TrayIconPystray:
    """Fallback menu bar using pystray."""

    COLORS = {
        "idle": "#4CAF50",
        "recording": "#F44336",
        "transcribing": "#FF9800",
        "error": "#9E9E9E",
    }

    def __init__(
        self,
        on_settings: Optional[Callable] = None,
        on_quit: Optional[Callable] = None
    ):
        self._on_settings = on_settings
        self._on_quit = on_quit
        self._icon = None
        self._status = "idle"
        self._thread = None

    def _create_icon_image(self, color: str):
        """Create a circular icon."""
        size = 22  # macOS menu bar size
        image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        draw.ellipse([2, 2, size-2, size-2], fill=color)
        return image

    def _create_menu(self):
        return pystray.Menu(
            pystray.MenuItem("Cog Speak", lambda: None, enabled=False),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Settings", self._on_settings_click),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Quit", self._on_quit_click),
        )

    def _on_settings_click(self, icon, item):
        if self._on_settings:
            threading.Thread(target=self._on_settings, daemon=True).start()

    def _on_quit_click(self, icon, item):
        if self._on_quit:
            self._on_quit()
        self.stop()

    def start(self) -> None:
        self._icon = pystray.Icon(
            "Cog Speak",
            self._create_icon_image(self.COLORS["idle"]),
            "Cog Speak",
            self._create_menu()
        )
        self._thread = threading.Thread(target=self._icon.run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        if self._icon:
            self._icon.stop()
            self._icon = None

    def set_status(self, status: str) -> None:
        self._status = status
        color = self.COLORS.get(status, self.COLORS["idle"])
        if self._icon:
            self._icon.icon = self._create_icon_image(color)

    @property
    def status(self) -> str:
        return self._status


# Use rumps if available, otherwise pystray
def TrayIcon(on_settings=None, on_quit=None):
    """Factory function to create the appropriate tray icon."""
    if HAS_RUMPS:
        return TrayIconRumps(on_settings=on_settings, on_quit=on_quit)
    else:
        return TrayIconPystray(on_settings=on_settings, on_quit=on_quit)
