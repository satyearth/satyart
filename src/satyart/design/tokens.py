"""Master design tokens extracted from SatyArt Figma / SVG reference assets."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SatyArtTokens:
    """Immutable design specification for the single signature SatyArt visual identity."""

    # Surfaces & Chrome
    gallery_bg: str = "#F5F6FA"
    surface: str = "#FFFFFF"
    gridline: str = "#E5E7EF"
    text_primary: str = "#202438"
    text_secondary: str = "#596174"

    # Signature 4-color core palette + harmonized extensions
    purple: str = "#7959F5"
    teal: str = "#19BFAE"
    gold: str = "#E9B92F"
    coral: str = "#F77E70"
    sky_blue: str = "#4E8DF5"
    orchid: str = "#B565F7"
    amber: str = "#F2994A"
    cerulean: str = "#2D9CDB"

    # Area & Tint
    area_fill_primary: str = "#E4DEFF"
    area_fill_alpha: float = 0.20

    # Sequential Heatmap Stops (Low -> High)
    heatmap_stops: tuple[str, ...] = (
        "#F0EBFF",
        "#D8CCFF",
        "#B39DFF",
        "#9478FA",
        "#7959F5",
    )

    # Diverging Palette (Negative -> Neutral -> Positive)
    diverging_stops: tuple[str, ...] = ("#F77E70", "#F5F6FA", "#19BFAE")

    # Geometry & Strokes (in reference px / pt)
    card_radius_px: int = 14
    bar_corner_radius_px: int = 3
    heatmap_cell_radius_px: int = 3
    gridline_width_px: float = 1.0
    line_width_px: float = 3.0
    line_width_pt: float = 2.6
    line_marker_radius_px: float = 3.5
    line_marker_size_pt: float = 6.0
    scatter_marker_radius_px: float = 4.0
    scatter_marker_area_pt2: float = 48.0
    legend_dot_radius_px: float = 4.5
    donut_hole_ratio: float = 0.66
    donut_ring_width_ratio: float = 0.34
    bar_width_ratio: float = 0.54
    grouped_bar_width_ratio: float = 0.72
    hbar_height_ratio: float = 0.62

    # Typography
    font_family_web: str = (
        "Inter, Segoe UI, -apple-system, BlinkMacSystemFont, "
        "Helvetica Neue, Arial, sans-serif"
    )
    font_families_mpl: tuple[str, ...] = (
        "Inter",
        "Segoe UI",
        "DejaVu Sans",
        "Arial",
        "sans-serif",
    )
    title_size_px: int = 22
    title_size_pt: float = 15.0
    subtitle_size_px: int = 12
    subtitle_size_pt: float = 9.5
    donut_center_size_px: int = 24
    donut_center_size_pt: float = 17.5
    tick_size_px: int = 11
    tick_size_pt: float = 9.0
    legend_size_px: int = 12
    legend_size_pt: float = 9.5
    axis_label_size_pt: float = 10.0

    # Layout / Spacing
    figure_dpi: int = 150
    figure_width_in: float = 6.4
    figure_height_in: float = 4.5


TOKENS = SatyArtTokens()
