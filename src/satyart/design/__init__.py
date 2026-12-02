"""Design tokens, palettes, and typography for SatyArt."""

from satyart.design.palette import (
    DIVERGING_PALETTE,
    HEATMAP_PALETTE,
    SIGNATURE_PALETTE,
    hex_to_css_rgba,
    hex_to_rgb,
    hex_to_rgba,
    is_default_library_color,
    palette_for,
    remap_default_library_color,
    rgba_to_hex,
    series_color,
)
from satyart.design.tokens import TOKENS, SatyArtTokens
from satyart.design.typography import (
    matplotlib_font_list,
    resolve_installed_matplotlib_font,
    web_font_family,
)

__all__ = [
    "DIVERGING_PALETTE",
    "HEATMAP_PALETTE",
    "SIGNATURE_PALETTE",
    "TOKENS",
    "SatyArtTokens",
    "hex_to_css_rgba",
    "hex_to_rgb",
    "hex_to_rgba",
    "is_default_library_color",
    "matplotlib_font_list",
    "palette_for",
    "remap_default_library_color",
    "resolve_installed_matplotlib_font",
    "rgba_to_hex",
    "series_color",
    "web_font_family",
]
