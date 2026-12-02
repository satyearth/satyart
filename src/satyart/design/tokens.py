"""Master design token definitions for SatyArt's built-in styles.

Two built-in styles are supported:
- ``"normal"`` (default): Botanical Terracotta, warm linen ground (#FAF8F4),
  mineral terracotta/pine/saffron/aubergine pigments, and DM Sans typography.
- ``"premium"``: Premium Editorial, warm ivory paper (#F5F3ED / #FFFEFB),
  indigo/teal/gold/coral palette, top accent rule, and serif + sans pairing.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final, Literal

from satyart.exceptions import InvalidStyleError

StyleName = Literal["normal", "premium"]
VALID_STYLES: Final[tuple[StyleName, ...]] = ("normal", "premium")


def validate_style(style: str) -> StyleName:
    """Validate and return one of the supported style names (``'normal'`` or ``'premium'``)."""
    if not isinstance(style, str) or style not in VALID_STYLES:
        raise InvalidStyleError(
            f"Invalid style {style!r}. Supported styles are 'normal' and 'premium'."
        )
    return style  # type: ignore[return-value]


@dataclass(frozen=True)
class SatyArtTokens:
    """Immutable design specification for a SatyArt visual style."""

    name: StyleName

    # Surfaces & Chrome
    figure_bg: str
    surface: str
    gridline: str
    gridline_style: str
    gridline_width_pt: float
    baseline_color: str
    baseline_width_pt: float
    top_accent_rule: bool
    top_accent_color: str
    top_accent_width_pt: float
    text_primary: str
    text_secondary: str
    text_muted: str

    # Core 4-color palette + harmonized 4-color extension (8 total)
    primary: str
    secondary: str
    tertiary: str
    quaternary: str
    series_palette: tuple[str, ...]

    # Bounded gauge track & fills
    bar_track_bg: str | None
    area_fill_primary: str
    area_fill_alpha: float

    # Sequential Heatmap Stops (Low -> High) & Diverging Stops
    heatmap_stops: tuple[str, ...]
    diverging_stops: tuple[str, ...]

    # Geometry & Strokes
    bar_corner_radius_px: float
    heatmap_cell_radius_px: float
    line_width_px: float
    line_width_pt: float
    line_marker_size_pt: float
    line_marker_edge_pt: float
    scatter_marker_size_px: float
    scatter_marker_area_pt2: float
    scatter_marker_edge_pt: float
    legend_dot_radius_px: float
    donut_hole_ratio: float
    donut_ring_width_ratio: float
    donut_edge_width_pt: float
    bar_width_ratio: float
    grouped_bar_width_ratio: float
    hbar_height_ratio: float
    stacked_bar_gap_lw: float

    # Typography
    title_font_web: str
    body_font_web: str
    title_font_families_mpl: tuple[str, ...]
    body_font_families_mpl: tuple[str, ...]
    title_weight: str
    subtitle_italic: bool
    title_size_px: int
    title_size_pt: float
    subtitle_size_px: int
    subtitle_size_pt: float
    donut_center_size_px: int
    donut_center_size_pt: float
    tick_size_px: int
    tick_size_pt: float
    legend_size_px: int
    legend_size_pt: float
    axis_label_size_pt: float

    # Annotations & Chart-Specific Rules
    show_horizontal_value_labels: bool
    show_vertical_peak_label: bool
    show_direct_line_labels: bool
    figure_dpi: int = 150
    figure_width_in: float = 6.6
    figure_height_in: float = 4.5


NORMAL_TOKENS: Final[SatyArtTokens] = SatyArtTokens(
    name="normal",
    # Warm Linen Ground & Mineral Chrome (Botanical Terracotta)
    figure_bg="#FAF8F4",
    surface="#FAF8F4",
    gridline="#E6E0D6",
    gridline_style=":",
    gridline_width_pt=0.95,
    baseline_color="#8C8478",
    baseline_width_pt=1.05,
    top_accent_rule=False,
    top_accent_color="#1D1B18",
    top_accent_width_pt=0.0,
    text_primary="#1D1B18",
    text_secondary="#4E483F",
    text_muted="#6B645A",
    # Mineral Terracotta / Pine / Saffron / Aubergine + Harmonized Extensions
    primary="#C85032",
    secondary="#1F6E58",
    tertiary="#D99B26",
    quaternary="#5C4D7D",
    series_palette=(
        "#C85032",
        "#1F6E58",
        "#D99B26",
        "#5C4D7D",
        "#3B6D8C",
        "#B86B35",
        "#5D8256",
        "#A84A5C",
    ),
    bar_track_bg="#EFEBE2",
    area_fill_primary="#EFE3DA",
    area_fill_alpha=0.20,
    heatmap_stops=("#F6EEE3", "#F0D1AE", "#E59D70", "#D96B43", "#AE4322"),
    diverging_stops=("#C85032", "#FAF8F4", "#1F6E58"),
    # Geometry
    bar_corner_radius_px=3.5,
    heatmap_cell_radius_px=3.5,
    line_width_px=2.5,
    line_width_pt=2.3,
    line_marker_size_pt=5.4,
    line_marker_edge_pt=1.5,
    scatter_marker_size_px=8.0,
    scatter_marker_area_pt2=54.0,
    scatter_marker_edge_pt=1.35,
    legend_dot_radius_px=4.5,
    donut_hole_ratio=0.69,
    donut_ring_width_ratio=0.31,
    donut_edge_width_pt=2.4,
    bar_width_ratio=0.46,
    grouped_bar_width_ratio=0.66,
    hbar_height_ratio=0.50,
    stacked_bar_gap_lw=1.3,
    # Typography (DM Sans)
    title_font_web="DM Sans, -apple-system, BlinkMacSystemFont, Segoe UI, Helvetica Neue, Arial, sans-serif",
    body_font_web="DM Sans, -apple-system, BlinkMacSystemFont, Segoe UI, Helvetica Neue, Arial, sans-serif",
    title_font_families_mpl=("DM Sans", "Segoe UI", "DejaVu Sans", "Arial", "sans-serif"),
    body_font_families_mpl=("DM Sans", "Segoe UI", "DejaVu Sans", "Arial", "sans-serif"),
    title_weight="bold",
    subtitle_italic=False,
    title_size_px=19,
    title_size_pt=13.5,
    subtitle_size_px=12,
    subtitle_size_pt=9.0,
    donut_center_size_px=22,
    donut_center_size_pt=15.5,
    tick_size_px=11,
    tick_size_pt=8.6,
    legend_size_px=12,
    legend_size_pt=8.8,
    axis_label_size_pt=9.4,
    # Direct chart labeling policy matching Botanical Terracotta reference
    show_horizontal_value_labels=False,
    show_vertical_peak_label=False,
    show_direct_line_labels=True,
)


PREMIUM_TOKENS: Final[SatyArtTokens] = SatyArtTokens(
    name="premium",
    # Warm Ivory Paper & Editorial Plate (Premium Editorial)
    figure_bg="#F5F3ED",
    surface="#FFFEFB",
    gridline="#EAE6DC",
    gridline_style=":",
    gridline_width_pt=0.95,
    baseline_color="#8E897C",
    baseline_width_pt=1.1,
    top_accent_rule=True,
    top_accent_color="#181A20",
    top_accent_width_pt=1.35,
    text_primary="#181A20",
    text_secondary="#524F47",
    text_muted="#757168",
    # Indigo / Teal / Gold / Coral + Editorial Print Extensions
    primary="#3C3499",
    secondary="#0E8B7A",
    tertiary="#C88919",
    quaternary="#CC5547",
    series_palette=(
        "#3C3499",
        "#0E8B7A",
        "#C88919",
        "#CC5547",
        "#3D6B99",
        "#7A3E65",
        "#6D7D36",
        "#8C5638",
    ),
    bar_track_bg=None,
    area_fill_primary="#E6E4F2",
    area_fill_alpha=0.18,
    heatmap_stops=("#F3F0E8", "#D6D1EB", "#A197D1", "#6C60B5", "#3C3499"),
    diverging_stops=("#CC5547", "#F5F3ED", "#0E8B7A"),
    # Geometry
    bar_corner_radius_px=1.5,
    heatmap_cell_radius_px=2.0,
    line_width_px=2.3,
    line_width_pt=2.1,
    line_marker_size_pt=5.0,
    line_marker_edge_pt=1.4,
    scatter_marker_size_px=7.5,
    scatter_marker_area_pt2=46.0,
    scatter_marker_edge_pt=1.25,
    legend_dot_radius_px=4.0,
    donut_hole_ratio=0.73,
    donut_ring_width_ratio=0.27,
    donut_edge_width_pt=2.4,
    bar_width_ratio=0.46,
    grouped_bar_width_ratio=0.66,
    hbar_height_ratio=0.48,
    stacked_bar_gap_lw=1.3,
    # Typography (Serif title + clean Sans body)
    title_font_web="Lora, Georgia Pro, Georgia, Times New Roman, serif",
    body_font_web="Inter, Arial Nova, Segoe UI, Helvetica Neue, Arial, sans-serif",
    title_font_families_mpl=("Lora", "Georgia Pro", "Georgia", "DejaVu Serif", "serif"),
    body_font_families_mpl=("Inter", "Arial Nova", "Segoe UI", "DejaVu Sans", "Arial", "sans-serif"),
    title_weight="bold",
    subtitle_italic=True,
    title_size_px=19,
    title_size_pt=13.5,
    subtitle_size_px=12,
    subtitle_size_pt=8.8,
    donut_center_size_px=22,
    donut_center_size_pt=15.5,
    tick_size_px=11,
    tick_size_pt=8.5,
    legend_size_px=12,
    legend_size_pt=8.6,
    axis_label_size_pt=9.2,
    # Publication-grade direct labels matching Premium Editorial reference
    show_horizontal_value_labels=True,
    show_vertical_peak_label=True,
    show_direct_line_labels=True,
)


STYLE_TOKENS: Final[dict[StyleName, SatyArtTokens]] = {
    "normal": NORMAL_TOKENS,
    "premium": PREMIUM_TOKENS,
}

# Default token reference (Botanical Terracotta)
TOKENS: Final[SatyArtTokens] = NORMAL_TOKENS


def resolve_style_tokens(style: str = "normal") -> SatyArtTokens:
    """Return immutable design tokens for ``'normal'`` or ``'premium'``."""
    return STYLE_TOKENS[validate_style(style)]
