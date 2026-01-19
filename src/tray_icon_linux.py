"""Linux system tray icon with status feedback using pystray with AppIndicator support."""
import threading
import math
import os
from typing import Callable, Optional
from PIL import Image, ImageDraw, ImageFont
import pystray


class TrayIcon:
    """System tray icon showing recording status for Linux."""

    # Status colors
    COLORS = {
        "idle": "#4CAF50",        # Green - ready
        "recording": "#F44336",   # Red - recording
        "transcribing": "#FF9800", # Orange - processing
        "error": "#9E9E9E",       # Gray - error
    }

    def __init__(
        self,
        on_settings: Optional[Callable] = None,
        on_quit: Optional[Callable] = None
    ):
        self._on_settings = on_settings
        self._on_quit = on_quit
        self._icon: Optional[pystray.Icon] = None
        self._status = "idle"
        self._thread: Optional[threading.Thread] = None

    def _create_icon_image(self, color: str) -> Image.Image:
        """Create a cog wheel icon with 'C' in the center."""
        size = 64
        image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)

        center = size // 2
        outer_radius = 28
        inner_radius = 18
        tooth_height = 6
        num_teeth = 8

        # Draw cog wheel teeth
        for i in range(num_teeth):
            angle = (2 * math.pi * i) / num_teeth

            # Outer tooth points
            tooth_inner_start = (
                center + inner_radius * math.cos(angle - 0.15),
                center + inner_radius * math.sin(angle - 0.15)
            )
            tooth_outer_start = (
                center + (outer_radius + tooth_height) * math.cos(angle - 0.12),
                center + (outer_radius + tooth_height) * math.sin(angle - 0.12)
            )
            tooth_outer_end = (
                center + (outer_radius + tooth_height) * math.cos(angle + 0.12),
                center + (outer_radius + tooth_height) * math.sin(angle + 0.12)
            )
            tooth_inner_end = (
                center + inner_radius * math.cos(angle + 0.15),
                center + inner_radius * math.sin(angle + 0.15)
            )

            # Draw each tooth as a polygon
            draw.polygon([
                tooth_inner_start,
                tooth_outer_start,
                tooth_outer_end,
                tooth_inner_end
            ], fill=color)

        # Draw main cog body (circle)
        draw.ellipse(
            [center - outer_radius, center - outer_radius,
             center + outer_radius, center + outer_radius],
            fill=color,
            outline="#FFFFFF",
            width=2
        )

        # Draw center hole
        hole_radius = 8
        draw.ellipse(
            [center - hole_radius, center - hole_radius,
             center + hole_radius, center + hole_radius],
            fill="#FFFFFF"
        )

        # Draw "C" letter in center
        try:
            # Try common Linux font paths
            font_paths = [
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
                "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
            ]
            font = None
            for font_path in font_paths:
                if os.path.exists(font_path):
                    font = ImageFont.truetype(font_path, 14)
                    break
            if font is None:
                font = ImageFont.load_default()
        except (OSError, IOError):
            font = ImageFont.load_default()

        # Get text bounding box for centering
        bbox = draw.textbbox((0, 0), "C", font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        text_x = center - text_width // 2 - 1
        text_y = center - text_height // 2 - 2

        draw.text((text_x, text_y), "C", fill=color, font=font)

        return image

    def _create_menu(self) -> pystray.Menu:
        """Create the tray context menu."""
        return pystray.Menu(
            pystray.MenuItem(
                "Cog Speak",
                lambda: None,
                enabled=False
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                "Settings",
                self._on_settings_click
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                "Quit",
                self._on_quit_click
            )
        )

    def _on_settings_click(self, icon, item) -> None:
        """Handle settings menu click."""
        if self._on_settings:
            threading.Thread(target=self._on_settings, daemon=True).start()

    def _on_quit_click(self, icon, item) -> None:
        """Handle quit menu click."""
        if self._on_quit:
            self._on_quit()
        self.stop()

    def start(self) -> None:
        """Start the tray icon in a background thread."""
        self._icon = pystray.Icon(
            "CogSpeak",
            self._create_icon_image(self.COLORS["idle"]),
            "Cog Speak - Ready",
            self._create_menu()
        )

        self._thread = threading.Thread(target=self._icon.run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        """Stop the tray icon."""
        if self._icon:
            self._icon.stop()
            self._icon = None

    def set_status(self, status: str) -> None:
        """
        Update the tray icon status.

        Args:
            status: One of 'idle', 'recording', 'transcribing', 'error'
        """
        self._status = status
        color = self.COLORS.get(status, self.COLORS["idle"])

        tooltips = {
            "idle": "Cog Speak - Ready",
            "recording": "Cog Speak - Recording...",
            "transcribing": "Cog Speak - Transcribing...",
            "error": "Cog Speak - Error",
        }

        if self._icon:
            self._icon.icon = self._create_icon_image(color)
            self._icon.title = tooltips.get(status, "Cog Speak")

    @property
    def status(self) -> str:
        """Get current status."""
        return self._status
