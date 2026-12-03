"""Color palette utilities, style mapping, and default-color detection helpers."""

from __future__ import annotations

from typing import Sequence

from satyart.design.tokens import (
    NORMAL_TOKENS,
    PREMIUM_TOKENS,
    STYLE_TOKENS,
    resolve_style_tokens,
)

# Default ('normal') exported palette constants
SIGNATURE_PALETTE: tuple[str, ...] = NORMAL_TOKENS.series_palette
NORMAL_PALETTE: tuple[str, ...] = NORMAL_TOKENS.series_palette
PREMIUM_PALETTE: tuple[str, ...] = PREMIUM_TOKENS.series_palette

HEATMAP_PALETTE: tuple[str, ...] = NORMAL_TOKENS.heatmap_stops
DIVERGING_PALETTE: tuple[str, ...] = NORMAL_TOKENS.diverging_stops


def get_palette(style: str = "normal") -> tuple[str, ...]:
    """Return the 8-color categorical palette for the given style."""
    return resolve_style_tokens(style).series_palette


def heatmap_palette(style: str = "normal") -> tuple[str, ...]:
    """Return the 5-stop sequential heatmap scale for the given style."""
    return resolve_style_tokens(style).heatmap_stops


def diverging_palette(style: str = "normal") -> tuple[str, ...]:
    """Return the 3-stop diverging palette for the given style."""
    return resolve_style_tokens(style).diverging_stops


def series_color(index: int, style: str = "normal") -> str:
    """Return the color for a 0-based series index in ``style``, cycling safely."""
    pal = get_palette(style)
    return pal[index % len(pal)]


def palette_for(count: int, style: str = "normal") -> list[str]:
    """Return a list of ``count`` colors for ``style``."""
    return [series_color(i, style=style) for i in range(max(0, count))]


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Convert ``#RRGGBB`` (or ``#RGB``) into an integer RGB tuple."""
    cleaned = hex_color.strip().lstrip("#")
    if len(cleaned) == 3:
        cleaned = "".join(ch * 2 for ch in cleaned)
    if len(cleaned) != 6:
        raise ValueError(f"Invalid hex color: {hex_color!r}")
    return (
        int(cleaned[0:2], 16),
        int(cleaned[2:4], 16),
        int(cleaned[4:6], 16),
    )


def hex_to_rgba(hex_color: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    """Convert ``#RRGGBB`` into a normalized 0..1 RGBA tuple."""
    r, g, b = hex_to_rgb(hex_color)
    return (r / 255.0, g / 255.0, b / 255.0, float(alpha))


def hex_to_css_rgba(hex_color: str, alpha: float = 1.0) -> str:
    """Convert ``#RRGGBB`` into a CSS ``rgba(r, g, b, a)`` string."""
    r, g, b = hex_to_rgb(hex_color)
    return f"rgba({r}, {g}, {b}, {alpha:.3g})"


def blend_hex(fg_hex: str, bg_hex: str, fg_weight: float) -> str:
    """Linearly blend ``fg_hex`` over ``bg_hex`` and return uppercase ``#RRGGBB``."""
    w = max(0.0, min(1.0, float(fg_weight)))
    fr, fg, fb = hex_to_rgb(fg_hex)
    br, bg, bb = hex_to_rgb(bg_hex)
    r = max(0, min(255, round(w * fr + (1.0 - w) * br)))
    g = max(0, min(255, round(w * fg + (1.0 - w) * bg)))
    b = max(0, min(255, round(w * fb + (1.0 - w) * bb)))
    return f"#{r:02X}{g:02X}{b:02X}"


def resolve_area_fill_spec(
    base_hex: str,
    surface_hex: str,
    *,
    series_index: int,
    overlapping: bool,
    base_alpha: float,
) -> tuple[str, float]:
    """Return ``(fill_hex, alpha)`` avoiding muddy pigment cancellation in overlaps.

    When multiple non-stacked area series overlap on the same baseline, layering
    translucent complementary hues mixes into dull grey-brown mud. Subsequent
    overlapping series use a light surface-blended wash at higher soft-shield
    opacity so every series retains a clean hue while curve lines stay crisp above.
    """
    if not overlapping or series_index <= 0:
        return (base_hex, float(base_alpha))
    tint_weight = min(0.26, max(0.18, float(base_alpha) + 0.02))
    return (blend_hex(base_hex, surface_hex, tint_weight), 0.85)


def rgba_to_hex(rgba: Sequence[float]) -> str:
    """Convert a 0..1 RGB(A) sequence into an uppercase ``#RRGGBB`` hex string."""
    r = max(0, min(255, round(float(rgba[0]) * 255)))
    g = max(0, min(255, round(float(rgba[1]) * 255)))
    b = max(0, min(255, round(float(rgba[2]) * 255)))
    return f"#{r:02X}{g:02X}{b:02X}"


# Known default cycles across Matplotlib, Seaborn, Plotly, Bokeh, and Vega/Altair.
DEFAULT_LIBRARY_HEX_COLORS: frozenset[str] = frozenset(
    {
        # Matplotlib tab10 / v2 cycle
        "#1F77B4",
        "#FF7F0E",
        "#2CA02C",
        "#D62728",
        "#9467BD",
        "#8C564B",
        "#E377C2",
        "#7F7F7F",
        "#BCBD22",
        "#17BECF",
        # Classic single-letter Matplotlib defaults ('b', 'g', 'r', 'c', 'm', 'y', 'k')
        "#0000FF",
        "#008000",
        "#FF0000",
        "#00BFBF",
        "#BF00BF",
        "#BFBF00",
        "#000000",
        # Seaborn deep palette
        "#4C72B0",
        "#DD8452",
        "#55A868",
        "#C44E52",
        "#8172B3",
        "#937860",
        "#DA8BC3",
        "#8C8C8C",
        "#CCB974",
        "#64B5CD",
        # Plotly default colorway
        "#636EFA",
        "#EF553B",
        "#00CC96",
        "#AB63FA",
        "#FFA15A",
        "#19D3F3",
        "#FF6692",
        "#B6E880",
        "#FF97FF",
        "#FECB52",
        # Vega / Altair tableau10 default
        "#4C78A8",
        "#F58518",
        "#E45756",
        "#72B7B2",
        "#54A24B",
        "#EECA3B",
        "#B279A2",
        "#FF9DA6",
        "#9D755D",
        "#BAB0AC",
    }
)

_ALL_STYLE_PALETTE_HEXES: frozenset[str] = frozenset(
    hex_c.upper()
    for tok in STYLE_TOKENS.values()
    for hex_c in tok.series_palette
)

_ORDERED_CYCLES: tuple[tuple[str, ...], ...] = (
    # Built-in SatyArt palettes first for exact bijective switching normal <-> premium
    NORMAL_TOKENS.series_palette,
    PREMIUM_TOKENS.series_palette,
    # Matplotlib tab10
    (
        "#1F77B4",
        "#FF7F0E",
        "#2CA02C",
        "#D62728",
        "#9467BD",
        "#8C564B",
        "#E377C2",
        "#7F7F7F",
        "#BCBD22",
        "#17BECF",
    ),
    # Seaborn deep
    (
        "#4C72B0",
        "#DD8452",
        "#55A868",
        "#C44E52",
        "#8172B3",
        "#937860",
        "#DA8BC3",
        "#8C8C8C",
        "#CCB974",
        "#64B5CD",
    ),
    # Classic Matplotlib single-letter colors
    ("#0000FF", "#FF0000", "#008000", "#00BFBF", "#BF00BF", "#BFBF00", "#000000"),
    # Plotly default colorway
    (
        "#636EFA",
        "#EF553B",
        "#00CC96",
        "#AB63FA",
        "#FFA15A",
        "#19D3F3",
        "#FF6692",
        "#B6E880",
        "#FF97FF",
        "#FECB52",
    ),
    # Vega / Altair tableau10
    (
        "#4C78A8",
        "#F58518",
        "#E45756",
        "#72B7B2",
        "#54A24B",
        "#EECA3B",
        "#B279A2",
        "#FF9DA6",
        "#9D755D",
        "#BAB0AC",
    ),
)


def remap_default_library_color(
    hex_color: str,
    offset: int = 0,
    style: str = "normal",
) -> str | None:
    """Map a default library cycle or another SatyArt style color to ``style``.

    Preserves exact category-to-legend correspondence even when a plotting library
    draws artists in reverse order of legend entries, and preserves series indices
    when switching between ``normal`` and ``premium``. Returns ``None`` when
    ``hex_color`` is a user-defined custom color.
    """
    normalized = hex_color.strip().upper()
    for cycle in _ORDERED_CYCLES:
        if normalized in cycle:
            idx = cycle.index(normalized)
            return series_color(idx + offset, style=style)
    if normalized == "#1F78B4":  # NetworkX default node color
        return series_color(offset, style=style)
    return None


def is_default_library_color(hex_color: str) -> bool:
    """Return True if ``hex_color`` matches a default library cycle or built-in style color."""
    normalized = hex_color.strip().upper()
    return normalized in DEFAULT_LIBRARY_HEX_COLORS or normalized in _ALL_STYLE_PALETTE_HEXES
