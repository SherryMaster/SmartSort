"""Shared GUI theme constants and Lucide icon rendering helpers."""

from __future__ import annotations

import io
import importlib
import logging
from typing import Dict, Optional, Tuple

import customtkinter as ctk
from PIL import Image

try:
    lucide_module = importlib.import_module("lucide")
    lucide_icon = getattr(lucide_module, "lucide_icon", None)
except Exception:  # pragma: no cover - optional at import time
    lucide_icon = None

try:
    cairosvg = importlib.import_module("cairosvg")
except Exception:  # pragma: no cover - optional at import time
    cairosvg = None

logger = logging.getLogger(__name__)
_backend_warning_reported = False

COLORS = {
    "bg": "#F4F6F8",
    "surface": "#FFFFFF",
    "surface_alt": "#EDF2F7",
    "primary": "#0F6CBD",
    "primary_hover": "#0C568F",
    "success": "#198754",
    "success_hover": "#13663F",
    "warning": "#B7791F",
    "warning_hover": "#8C5E18",
    "danger": "#C0392B",
    "danger_hover": "#992D22",
    "muted": "#5F6B7A",
    "text": "#1F2A37",
}

ICON_SIZE_BUTTON = 16
ICON_SIZE_COMPACT = 14


class IconManager:
    """Render Lucide SVG strings into CTkImage objects with caching."""

    def __init__(self) -> None:
        self._cache: Dict[Tuple[str, int, str, float], ctk.CTkImage] = {}

    def get(
        self,
        name: str,
        *,
        size: int = ICON_SIZE_BUTTON,
        stroke: str = "#FFFFFF",
        stroke_width: float = 2,
    ) -> Optional[ctk.CTkImage]:
        """Return a cached icon or create it from the Lucide SVG definition."""
        cache_key = (name, size, stroke, float(stroke_width))
        if cache_key in self._cache:
            return self._cache[cache_key]

        if lucide_icon is None or cairosvg is None:
            global _backend_warning_reported
            if not _backend_warning_reported:
                logger.warning(
                    "Lucide icon rendering is unavailable. "
                    "Ensure python-lucide and CairoSVG are installed."
                )
                _backend_warning_reported = True
            return None

        try:
            render_size = max(16, size * 2)
            svg = lucide_icon(
                name,
                width=render_size,
                height=render_size,
                stroke=stroke,
                fill="none",
                stroke_width=stroke_width,
                stroke_linecap="round",
                stroke_linejoin="round",
            )
            png_data = cairosvg.svg2png(
                bytestring=svg.encode("utf-8"),
                output_width=render_size,
                output_height=render_size,
            )
            pil_image = Image.open(io.BytesIO(png_data)).convert("RGBA")
            ctk_image = ctk.CTkImage(
                light_image=pil_image,
                dark_image=pil_image,
                size=(size, size),
            )
            self._cache[cache_key] = ctk_image
            return ctk_image
        except Exception as exc:  # pragma: no cover - runtime UI path
            logger.warning("Failed to render icon '%s': %s", name, exc)
            return None
