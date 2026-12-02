"""SatyArt — Signature Design Exploration V2.

Generates five completely new, standalone visual directions for SatyArt's
default Signature style (45 individual charts across 5 galleries) plus a
side-by-side 9x5 comparison gallery comparing all 5 directions per chart.

Aesthetic foundations (original systems, zero dashboard cards, zero shadows,
zero artificial KPI badges, 100% honest data representation):
  1. Nordic Signal        (Linear + Observable Plot + Swiss precision)
  2. Chromatic Studio     (LS Graphics + Apple + Stripe luminosity)
  3. Botanical Terracotta (Flourish + warm mineral organic storytelling)
  4. Swiss Graphite       (Vignelli + Linear monochrome + surgical vermilion)
  5. Luminous Coast       (Apple + Stripe + Flourish daylight clarity)

Outputs live exclusively in references/design-exploration-v2/.
Approved Premium Editorial (references/design-exploration/) and production code
(src/satyart/) are untouched.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import matplotlib
matplotlib.use("Agg")

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, PathPatch, Polygon
from matplotlib.path import Path as MplPath
import numpy as np


OUT_DIR = Path(__file__).resolve().parent
_LOCAL_FONTS = OUT_DIR / "_fonts"
FONT_DIR = _LOCAL_FONTS if _LOCAL_FONTS.exists() else (OUT_DIR.parent.parent / "src" / "satyart" / "fonts")


# ---------------------------------------------------------------------------
# Identical Datasets Across All Five Directions
# ---------------------------------------------------------------------------
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
VALS_A = np.array([42, 68, 54, 89, 73, 96], dtype=float)
VALS_B = np.array([26, 44, 38, 57, 49, 64], dtype=float)

H_LABELS = ["Enterprise", "Mid-Market", "Self-Serve", "Partners", "Referral", "Organic"]
H_VALS = np.array([94, 78, 66, 52, 41, 28], dtype=float)

DONUT_VALS = [42, 29, 29]
DONUT_LABELS = ["Enterprise", "Growth", "Starter"]

_IDX = np.arange(18, dtype=float)
SCATTER_X = np.linspace(8, 96, 18)
SCATTER_YA = np.clip(np.linspace(22, 92, 18) + np.sin(_IDX * 0.95) * 4.5, 6, 97)
SCATTER_YB = np.clip(np.linspace(8, 72, 18) + np.cos(_IDX * 0.85) * 4.0, 5, 86)

HEAT_DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
HEAT_WEEKS = ["W1", "W2", "W3", "W4", "W5"]
HEAT_DATA = np.array(
    [
        [18, 34, 48, 62, 55, 29, 14],
        [26, 45, 71, 86, 68, 38, 22],
        [32, 58, 82, 94, 79, 44, 27],
        [29, 51, 66, 77, 88, 52, 31],
        [41, 64, 75, 91, 84, 47, 25],
    ],
    dtype=float,
)

# Exact sum = [42, 68, 54, 89, 73, 96]
STACK_1 = np.array([14, 22, 18, 29, 24, 31], dtype=float)
STACK_2 = np.array([16, 26, 21, 34, 28, 37], dtype=float)
STACK_3 = np.array([12, 20, 15, 26, 21, 28], dtype=float)

CHART_METADATA: list[tuple[str, str, str]] = [
    ("vertical_bar", "Monthly active users", "Retained accounts (thousands)"),
    ("horizontal_bar", "Net revenue retention", "Channel index score (0–100)"),
    ("line", "Conversion trajectory", "Qualified signups activating (%)"),
    ("area", "Throughput utilization", "Peak sustained bandwidth (GB/s)"),
    ("donut", "Revenue composition", "Annual recurring contract share"),
    ("scatter", "Engagement vs. retention", "90-day cohort retention distribution"),
    ("heatmap", "Weekly activity cadence", "Normalized daily session intensity"),
    ("grouped_bar", "Pipeline vs. closed-won", "Quarterly bookings funnel ($k)"),
    ("stacked_bar", "Bookings mix by tier", "Monthly contract value ($k)"),
]


# ---------------------------------------------------------------------------
# Typography Loader (Static OFL TTFs per Weight — Zero Fallback Warnings)
# ---------------------------------------------------------------------------
def _fp(filename: str, size: float) -> FontProperties:
    return FontProperties(fname=str(FONT_DIR / filename), size=size)


@dataclass(frozen=True)
class DirectionSpec:
    idx: int
    slug: str
    name: str
    inspiration: str
    thesis: str
    ground_bg: str
    title_font_file: str
    subtitle_font_file: str
    tick_font_file: str
    callout_font_file: str
    title_size: float
    subtitle_size: float
    tick_size: float
    text_primary: str
    text_secondary: str
    text_muted: str
    grid_color: str
    grid_style: str
    grid_lw: float
    baseline_color: str
    baseline_lw: float
    header_rule_color: str | None  # Optional crisp horizontal hairline under title block
    baseline_ticks: bool  # Observable-style tiny tick marks on ground baseline
    palette: tuple[str, str, str, str]
    heat_stops: tuple[str, str, str, str, str]
    bar_radius_px: float
    bar_gradient: bool
    bar_track_bg: str | None  # Optional full-width gauge track for Horizontal Bar
    peak_spotlight_color: str | None  # Optional focal color for single-series peak bar
    value_labels_on_bars: bool
    direct_line_labels: bool
    direct_donut_labels: bool
    heatmap_cell_values: bool
    bar_width_v: float
    bar_width_g: float
    bar_width_s: float
    bar_height_h: float
    stack_gap: float
    heat_radius_px: float
    heat_gutter: float
    line_lw: float
    area_alpha_top: float
    donut_width: float
    legend_mode: str  # "top_right" | "bottom" | "top_left"
    legend_glyph: str  # "dot" | "square" | "shape_pair"
    secondary_marker: str  # "o" | "D" | "s" | "hollow"
    secondary_linestyle: str


DIRECTIONS: list[DirectionSpec] = [
    # 1. Nordic Signal — Linear + Observable Plot + Swiss Engineering
    DirectionSpec(
        idx=1,
        slug="direction_1_nordic_signal",
        name="Nordic Signal",
        inspiration="Linear · Observable Plot · Swiss Precision",
        thesis="Engineering austerity, crisp structural hairlines, tabular mono metrics, and shape+color redundancy.",
        ground_bg="#FFFFFF",
        title_font_file="IBMPlexSans-600.ttf",
        subtitle_font_file="IBMPlexSans-400.ttf",
        tick_font_file="IBMPlexMono-400.ttf",
        callout_font_file="IBMPlexMono-500.ttf",
        title_size=12.4,
        subtitle_size=8.6,
        tick_size=7.9,
        text_primary="#0F172A",
        text_secondary="#3F4B5E",
        text_muted="#5D6B7E",
        grid_color="#E5E9F0",
        grid_style="-",
        grid_lw=0.65,
        baseline_color="#64748B",
        baseline_lw=1.0,
        header_rule_color="#DCE2EC",
        baseline_ticks=True,
        palette=("#1E40AF", "#0D9488", "#D97706", "#E11D48"),
        heat_stops=("#F1F5F9", "#DBEAFE", "#93C5FD", "#3B82F6", "#1E3A8A"),
        bar_radius_px=1.0,
        bar_gradient=False,
        bar_track_bg=None,
        peak_spotlight_color=None,
        value_labels_on_bars=False,
        direct_line_labels=False,
        direct_donut_labels=False,
        heatmap_cell_values=False,
        bar_width_v=0.45,
        bar_width_g=0.31,
        bar_width_s=0.44,
        bar_height_h=0.48,
        stack_gap=1.1,
        heat_radius_px=1.0,
        heat_gutter=0.075,
        line_lw=1.9,
        area_alpha_top=0.16,
        donut_width=0.25,
        legend_mode="top_right",
        legend_glyph="shape_pair",
        secondary_marker="D",
        secondary_linestyle="-",
    ),
    # 2. Chromatic Studio — LS Graphics + Apple + Stripe Luminosity
    DirectionSpec(
        idx=2,
        slug="direction_2_chromatic_studio",
        name="Chromatic Studio",
        inspiration="LS Graphics Charts · Apple · Stripe",
        thesis="Tactile capsule geometry, subtle bar luminosity gradients, open whitespace, and crisp ocean-cyan & coral contrast.",
        ground_bg="#FFFFFF",
        title_font_file="PlusJakartaSans-700.ttf",
        subtitle_font_file="PlusJakartaSans-400.ttf",
        tick_font_file="PlusJakartaSans-500.ttf",
        callout_font_file="PlusJakartaSans-600.ttf",
        title_size=12.6,
        subtitle_size=8.6,
        tick_size=8.1,
        text_primary="#14182B",
        text_secondary="#454C66",
        text_muted="#636B84",
        grid_color="#EDF0F7",
        grid_style="-",
        grid_lw=0.85,
        baseline_color="#C9D0E0",
        baseline_lw=1.0,
        header_rule_color=None,
        baseline_ticks=False,
        palette=("#0891B2", "#F43F5E", "#4F46E5", "#F59E0B"),
        heat_stops=("#ECFEFF", "#A5F3FC", "#22D3EE", "#0891B2", "#155E75"),
        bar_radius_px=7.0,
        bar_gradient=True,
        bar_track_bg=None,
        peak_spotlight_color=None,
        value_labels_on_bars=False,
        direct_line_labels=False,
        direct_donut_labels=False,
        heatmap_cell_values=False,
        bar_width_v=0.48,
        bar_width_g=0.33,
        bar_width_s=0.46,
        bar_height_h=0.52,
        stack_gap=1.6,
        heat_radius_px=6.5,
        heat_gutter=0.105,
        line_lw=2.5,
        area_alpha_top=0.26,
        donut_width=0.37,
        legend_mode="bottom",
        legend_glyph="dot",
        secondary_marker="o",
        secondary_linestyle="-",
    ),
    # 3. Botanical Terracotta — Flourish + Warm Mineral Organic Clarity
    DirectionSpec(
        idx=3,
        slug="direction_3_botanical_terracotta",
        name="Botanical Terracotta",
        inspiration="Flourish · Mineral Print · Humanist Storytelling",
        thesis="Warm linen ground, burnt terracotta & pine pigments, gauge-tracked bars, and direct end-of-line storytelling.",
        ground_bg="#FAF8F4",
        title_font_file="DMSans-700.ttf",
        subtitle_font_file="DMSans-400.ttf",
        tick_font_file="DMSans-500.ttf",
        callout_font_file="DMSans-700.ttf",
        title_size=12.6,
        subtitle_size=8.6,
        tick_size=8.1,
        text_primary="#1D1B18",
        text_secondary="#4E483F",
        text_muted="#6B645A",
        grid_color="#E6E0D6",
        grid_style=":",
        grid_lw=0.95,
        baseline_color="#8C8478",
        baseline_lw=1.05,
        header_rule_color=None,
        baseline_ticks=False,
        palette=("#C85032", "#1F6E58", "#D99B26", "#5C4D7D"),
        heat_stops=("#F6EEE3", "#F0D1AE", "#E59D70", "#D96B43", "#AE4322"),
        bar_radius_px=3.5,
        bar_gradient=False,
        bar_track_bg="#EFEBE2",
        peak_spotlight_color=None,
        value_labels_on_bars=False,
        direct_line_labels=True,
        direct_donut_labels=False,
        heatmap_cell_values=False,
        bar_width_v=0.43,
        bar_width_g=0.30,
        bar_width_s=0.43,
        bar_height_h=0.46,
        stack_gap=1.2,
        heat_radius_px=3.5,
        heat_gutter=0.085,
        line_lw=2.3,
        area_alpha_top=0.20,
        donut_width=0.31,
        legend_mode="top_left",
        legend_glyph="dot",
        secondary_marker="o",
        secondary_linestyle="-",
    ),
    # 4. Swiss Graphite — Vignelli + Linear Monochrome + Surgical Vermilion
    DirectionSpec(
        idx=4,
        slug="direction_4_swiss_graphite",
        name="Swiss Graphite",
        inspiration="Massimo Vignelli · Linear Light · Bauhaus Grid",
        thesis="Monochrome carbon ink authority punctuated by surgical vermilion focus, sharp 0px geometry, and numeric heatmap rigor.",
        ground_bg="#FFFFFF",
        title_font_file="SpaceGrotesk-700.ttf",
        subtitle_font_file="Inter-400.ttf",
        tick_font_file="Inter-500.ttf",
        callout_font_file="Inter-600.ttf",
        title_size=12.6,
        subtitle_size=8.4,
        tick_size=7.9,
        text_primary="#111318",
        text_secondary="#404552",
        text_muted="#5C6270",
        grid_color="#E8EAEE",
        grid_style="-",
        grid_lw=0.7,
        baseline_color="#181A20",
        baseline_lw=1.3,
        header_rule_color="#181A20",
        baseline_ticks=False,
        palette=("#232732", "#E64833", "#4A759E", "#C8921B"),
        heat_stops=("#F4F4F5", "#D4D4D8", "#A1A1AA", "#52525B", "#18181B"),
        bar_radius_px=0.0,
        bar_gradient=False,
        bar_track_bg=None,
        peak_spotlight_color="#E64833",
        value_labels_on_bars=False,
        direct_line_labels=False,
        direct_donut_labels=False,
        heatmap_cell_values=True,
        bar_width_v=0.47,
        bar_width_g=0.32,
        bar_width_s=0.46,
        bar_height_h=0.50,
        stack_gap=1.2,
        heat_radius_px=0.0,
        heat_gutter=0.06,
        line_lw=2.1,
        area_alpha_top=0.14,
        donut_width=0.34,
        legend_mode="top_right",
        legend_glyph="square",
        secondary_marker="hollow",
        secondary_linestyle="-",
    ),
    # 5. Luminous Coast — Apple + Stripe + Flourish Daylight Clarity
    DirectionSpec(
        idx=5,
        slug="direction_5_luminous_coast",
        name="Luminous Coast",
        inspiration="Apple · Stripe · Flourish Daylight Clarity",
        thesis="Open daylight poise, emerald jade & coastal cerulean harmony, value-labeled bars, and direct radial donut callouts.",
        ground_bg="#FFFFFF",
        title_font_file="Manrope-700.ttf",
        subtitle_font_file="Manrope-400.ttf",
        tick_font_file="Manrope-500.ttf",
        callout_font_file="Manrope-700.ttf",
        title_size=12.4,
        subtitle_size=8.6,
        tick_size=8.0,
        text_primary="#0F1B2D",
        text_secondary="#42526B",
        text_muted="#5C6E8A",
        grid_color="#E9EFF6",
        grid_style="--",
        grid_lw=0.8,
        baseline_color="#9DB2CC",
        baseline_lw=1.05,
        header_rule_color=None,
        baseline_ticks=False,
        palette=("#0D9468", "#0E74E8", "#F06449", "#E5A00D"),
        heat_stops=("#ECFDF5", "#A7F3D0", "#34D399", "#059669", "#065F46"),
        bar_radius_px=5.0,
        bar_gradient=False,
        bar_track_bg=None,
        peak_spotlight_color=None,
        value_labels_on_bars=True,
        direct_line_labels=False,
        direct_donut_labels=True,
        heatmap_cell_values=False,
        bar_width_v=0.46,
        bar_width_g=0.31,
        bar_width_s=0.45,
        bar_height_h=0.50,
        stack_gap=1.5,
        heat_radius_px=5.5,
        heat_gutter=0.095,
        line_lw=2.3,
        area_alpha_top=0.22,
        donut_width=0.30,
        legend_mode="top_left",
        legend_glyph="dot",
        secondary_marker="o",
        secondary_linestyle="-",
    ),
]


# ---------------------------------------------------------------------------
# Color & Geometry Primitives
# ---------------------------------------------------------------------------
def _blend_with_white(hex_col: str, ratio_white: float) -> str:
    r, g, b = mcolors.to_rgb(hex_col)
    nr = r + (1.0 - r) * ratio_white
    ng = g + (1.0 - g) * ratio_white
    nb = b + (1.0 - b) * ratio_white
    return mcolors.to_hex((nr, ng, nb))


def _px_to_data(ax: plt.Axes, fig: plt.Figure, radius_px: float) -> tuple[float, float]:
    pos = ax.get_position()
    fig_w_px, fig_h_px = fig.get_size_inches() * fig.dpi
    ax_w_px = max(pos.width * fig_w_px, 1.0)
    ax_h_px = max(pos.height * fig_h_px, 1.0)
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    return (
        radius_px * abs(x1 - x0) / ax_w_px,
        radius_px * abs(y1 - y0) / ax_h_px,
    )


def _rounded_rect_path(
    ax: plt.Axes,
    fig: plt.Figure,
    x: float,
    y: float,
    w: float,
    h: float,
    tl_px: float = 0.0,
    tr_px: float = 0.0,
    br_px: float = 0.0,
    bl_px: float = 0.0,
) -> MplPath:
    rx_unit, ry_unit = _px_to_data(ax, fig, 1.0)

    def _clamp(r_px: float) -> tuple[float, float]:
        return (min(r_px * rx_unit, w * 0.48), min(r_px * ry_unit, h * 0.48))

    tlx, tly = _clamp(tl_px)
    trx, try_ = _clamp(tr_px)
    brx, bry = _clamp(br_px)
    blx, bly = _clamp(bl_px)

    k = 0.55228475
    verts = [(x + blx, y)]
    codes = [MplPath.MOVETO]

    verts.append((x + w - brx, y))
    codes.append(MplPath.LINETO)
    if brx > 0 or bry > 0:
        verts.extend([(x + w - brx * (1 - k), y), (x + w, y + bry * (1 - k)), (x + w, y + bry)])
        codes.extend([MplPath.CURVE4] * 3)

    verts.append((x + w, y + h - try_))
    codes.append(MplPath.LINETO)
    if trx > 0 or try_ > 0:
        verts.extend([(x + w, y + h - try_ * (1 - k)), (x + w - trx * (1 - k), y + h), (x + w - trx, y + h)])
        codes.extend([MplPath.CURVE4] * 3)

    verts.append((x + tlx, y + h))
    codes.append(MplPath.LINETO)
    if tlx > 0 or tly > 0:
        verts.extend([(x + tlx * (1 - k), y + h), (x, y + h - tly * (1 - k)), (x, y + h - tly)])
        codes.extend([MplPath.CURVE4] * 3)

    verts.append((x, y + bly))
    codes.append(MplPath.LINETO)
    if blx > 0 or bly > 0:
        verts.extend([(x, y + bly * (1 - k)), (x + blx * (1 - k), y), (x + blx, y)])
        codes.extend([MplPath.CURVE4] * 3)

    verts.append((x + blx, y))
    codes.append(MplPath.CLOSEPOLY)
    return MplPath(verts, codes)


def _draw_rounded_bar(
    ax: plt.Axes,
    fig: plt.Figure,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    tl_px: float = 0.0,
    tr_px: float = 0.0,
    br_px: float = 0.0,
    bl_px: float = 0.0,
    color: str = "#3B5BDB",
    gradient: bool = False,
    horizontal: bool = False,
    zorder: float = 3.0,
) -> None:
    path = _rounded_rect_path(ax, fig, x, y, w, h, tl_px=tl_px, tr_px=tr_px, br_px=br_px, bl_px=bl_px)
    if not gradient:
        ax.add_patch(PathPatch(path, facecolor=color, edgecolor="none", zorder=zorder))
        return

    # Subtle within-bar studio luminosity gradient clipped cleanly to rounded cap
    rgb_top = mcolors.to_rgb(color)
    rgb_bot = mcolors.to_rgb(_blend_with_white(color, 0.20))
    clip_patch = PathPatch(path, facecolor="none", edgecolor="none")
    ax.add_patch(clip_patch)

    if horizontal:
        grad = np.zeros((1, 64, 3), dtype=float)
        t = np.linspace(0.0, 1.0, 64)[None, :, None]
        grad[:, :, :] = (1 - t) * np.array(rgb_bot)[None, None, :] + t * np.array(rgb_top)[None, None, :]
    else:
        grad = np.zeros((64, 1, 3), dtype=float)
        t = np.linspace(0.0, 1.0, 64)[:, None, None]
        grad[:, :, :] = (1 - t) * np.array(rgb_bot)[None, None, :] + t * np.array(rgb_top)[None, None, :]

    im = ax.imshow(
        grad,
        aspect="auto",
        extent=[x, x + w, y, y + h],
        origin="lower",
        zorder=zorder,
        interpolation="bilinear",
    )
    im.set_clip_path(clip_patch)


def _gradient_area_fill(
    ax: plt.Axes,
    x: Sequence[float],
    y: Sequence[float],
    color: str,
    alpha_top: float,
    zorder: float = 2.0,
) -> None:
    xs = np.asarray(x, dtype=float)
    ys = np.asarray(y, dtype=float)
    rgb = mcolors.to_rgb(color)
    grad = np.zeros((256, 1, 4), dtype=float)
    grad[:, 0, :3] = rgb
    grad[:, 0, 3] = np.linspace(0.01, alpha_top, 256) ** 1.12

    poly_xy = np.column_stack([
        np.concatenate([[xs[0]], xs, [xs[-1]]]),
        np.concatenate([[0.0], ys, [0.0]]),
    ])
    clip_poly = Polygon(poly_xy, closed=True, facecolor="none", edgecolor="none")
    ax.add_patch(clip_poly)

    im = ax.imshow(
        grad,
        aspect="auto",
        extent=[float(xs.min()), float(xs.max()), 0.0, max(float(ys.max()), 1.0)],
        origin="lower",
        zorder=zorder,
        interpolation="bicubic",
    )
    im.set_clip_path(clip_poly)


def _draw_legend(
    fig: plt.Figure,
    items: list[tuple[str, str]],
    x: float,
    y: float,
    ha: str,
    spec: DirectionSpec,
    *,
    font_scale: float = 1.0,
    as_shapes: bool = False,
) -> None:
    """Draw concise vector dot, square, or shape-encoded legend."""
    handles = []
    for idx, (lbl, col) in enumerate(items):
        marker = "o"
        mfc = col
        mec = col
        mew = 0.8
        ms = 5.6 * font_scale
        if spec.legend_glyph == "square":
            marker = "s"
            ms = 5.2 * font_scale
        elif spec.legend_glyph == "shape_pair" and as_shapes and idx == 1:
            marker = "D"
            mfc = spec.ground_bg
            mec = col
            mew = 1.4
            ms = 5.0 * font_scale
        elif spec.secondary_marker == "hollow" and as_shapes and idx == 1:
            marker = "o"
            mfc = spec.ground_bg
            mec = col
            mew = 1.5
        handles.append(
            Line2D(
                [0],
                [0],
                marker=marker,
                linestyle="none",
                markersize=ms,
                markerfacecolor=mfc,
                markeredgecolor=mec,
                markeredgewidth=mew,
                label=lbl,
            )
        )
    anchor_ax = fig.add_axes([x, y, 0.001, 0.001])
    anchor_ax.set_zorder(4.0)
    anchor_ax.axis("off")
    loc = "center" if ha == "center" else ("center left" if ha == "left" else "center right")
    anchor_ax.legend(
        handles=handles,
        loc=loc,
        bbox_to_anchor=(0.0, 0.0),
        ncol=len(items),
        frameon=False,
        handletextpad=0.28 if font_scale < 0.85 else 0.35,
        columnspacing=0.68 if font_scale < 0.85 else 1.15,
        borderpad=0.0,
        prop=_fp(spec.tick_font_file, max(spec.tick_size * font_scale, 5.8)),
        labelcolor=spec.text_secondary,
    )


def _setup_axes_chrome(
    ax: plt.Axes,
    spec: DirectionSpec,
    *,
    font_scale: float = 1.0,
    horizontal_grid: bool = True,
    vertical_grid: bool = False,
    xtick_marks: bool = False,
) -> None:
    ax.set_facecolor(spec.ground_bg)
    ax.set_zorder(2.0)
    for side in ("top", "right", "bottom", "left"):
        ax.spines[side].set_visible(False)

    ax.tick_params(
        axis="y",
        which="both",
        length=0,
        pad=5 * font_scale,
        colors=spec.text_secondary,
    )
    ax.tick_params(
        axis="x",
        which="both",
        length=3.2 * font_scale if (xtick_marks and spec.baseline_ticks) else 0,
        width=0.8,
        color=spec.baseline_color,
        pad=5 * font_scale,
        colors=spec.text_secondary,
    )
    tick_fp = _fp(spec.tick_font_file, max(spec.tick_size * font_scale, 6.0))
    for lbl in ax.get_xticklabels() + ax.get_yticklabels():
        lbl.set_fontproperties(tick_fp)

    ax.set_axisbelow(True)
    if horizontal_grid:
        ax.yaxis.grid(
            True,
            color=spec.grid_color,
            linestyle=spec.grid_style,
            linewidth=spec.grid_lw,
            zorder=0.5,
        )
    else:
        ax.yaxis.grid(False)
    if vertical_grid:
        ax.xaxis.grid(
            True,
            color=spec.grid_color,
            linestyle=spec.grid_style,
            linewidth=spec.grid_lw,
            zorder=0.5,
        )
    else:
        ax.xaxis.grid(False)


# ---------------------------------------------------------------------------
# Standalone Chart Container (NO Dashboard Boxes, NO Shadows, NO Fake Pills)
# ---------------------------------------------------------------------------
def _prepare_chart_slot(
    fig: plt.Figure,
    slot: tuple[float, float, float, float],
    title: str,
    subtitle: str,
    spec: DirectionSpec,
    *,
    chart_kind: str = "standard",
    legend_items: list[tuple[str, str]] | None = None,
    as_shapes: bool = False,
    compact_mode: bool = False,
    show_title_block: bool = True,
) -> plt.Axes:
    """Position standalone chart typography, optional inline legend, and plot axes."""
    sx, sy, sw, sh = slot
    s_scale = 0.74 if compact_mode else 1.0

    # Left optical alignment for header & axes
    title_y = sy + sh - (0.004 if compact_mode else 0.008)
    sub_y = title_y - (0.011 if compact_mode else 0.022)

    if show_title_block:
        fig.text(
            sx,
            title_y,
            title,
            ha="left",
            va="top",
            fontproperties=_fp(spec.title_font_file, spec.title_size * s_scale),
            color=spec.text_primary,
            zorder=5.0,
        )
        fig.text(
            sx,
            sub_y,
            subtitle,
            ha="left",
            va="top",
            fontproperties=_fp(spec.subtitle_font_file, spec.subtitle_size * s_scale),
            color=spec.text_muted,
            zorder=5.0,
        )

    if spec.header_rule_color and show_title_block:
        rule_y = sub_y - (0.009 if compact_mode else 0.018)
        fig.add_artist(
            Line2D(
                [sx, sx + sw],
                [rule_y, rule_y],
                transform=fig.transFigure,
                color=spec.header_rule_color,
                linewidth=0.85 if spec.idx == 1 else 1.1,
                zorder=3.0,
            )
        )

    # Uniform per-direction row baselines so charts align across columns!
    if show_title_block:
        if spec.legend_mode == "bottom":
            top_reserve = 0.052
            bottom_reserve = 0.048
        elif spec.header_rule_color:
            top_reserve = 0.078
            bottom_reserve = 0.030
        else:
            top_reserve = 0.072
            bottom_reserve = 0.030
    else:
        top_reserve = 0.020 if spec.legend_mode in ("top_left", "top_right") else 0.012
        bottom_reserve = 0.024 if spec.legend_mode == "bottom" else 0.014

    if chart_kind == "heatmap":
        top_reserve = max(top_reserve, (0.086 if show_title_block else 0.021) if not compact_mode else 0.021)

    if legend_items:
        if spec.legend_mode == "bottom":
            _draw_legend(
                fig,
                legend_items,
                sx + sw * 0.5,
                sy + (0.007 if compact_mode else 0.014),
                "center",
                spec,
                font_scale=s_scale * (0.94 if compact_mode else 1.0),
                as_shapes=as_shapes,
            )
        elif spec.legend_mode == "top_right":
            rule_anchor = sub_y - (0.009 if compact_mode else 0.018)
            leg_y = (rule_anchor - (0.009 if compact_mode else 0.015)) if show_title_block else (sy + sh - 0.004)
            _draw_legend(
                fig,
                legend_items,
                sx + sw,
                leg_y,
                "right",
                spec,
                font_scale=s_scale * (0.90 if compact_mode else 1.0),
                as_shapes=as_shapes,
            )
        elif spec.legend_mode == "top_left":
            leg_y = (sub_y - (0.009 if compact_mode else 0.020)) if show_title_block else (sy + sh - 0.004)
            _draw_legend(
                fig,
                legend_items,
                sx,
                leg_y,
                "left",
                spec,
                font_scale=s_scale * (0.90 if compact_mode else 1.0),
                as_shapes=as_shapes,
            )

    if chart_kind == "donut":
        left_pad = 0.006 if compact_mode else 0.010
        right_pad = 0.006 if compact_mode else 0.010
    elif chart_kind == "horizontal":
        left_pad = 0.036 if compact_mode else 0.054
        right_pad = 0.010 if compact_mode else 0.016
    elif chart_kind == "heatmap":
        left_pad = 0.016 if compact_mode else 0.024
        right_pad = 0.004 if compact_mode else 0.008
    else:
        left_pad = 0.019 if compact_mode else 0.027
        right_pad = 0.006 if compact_mode else 0.010
        if spec.direct_line_labels and chart_kind in ("line", "area"):
            right_pad = 0.026 if compact_mode else 0.042

    ax = fig.add_axes([
        sx + left_pad,
        sy + bottom_reserve,
        max(sw - left_pad - right_pad, 0.02),
        max(sh - top_reserve - bottom_reserve, 0.02),
    ])
    return ax


# ---------------------------------------------------------------------------
# Individual Chart Renderers (Identical Data Across All 5 Directions)
# ---------------------------------------------------------------------------
def _plot_vertical_bar(
    fig: plt.Figure,
    slot: tuple,
    spec: DirectionSpec,
    *,
    compact: bool = False,
    show_title_block: bool = True,
) -> None:
    _, title, sub = CHART_METADATA[0]
    ax = _prepare_chart_slot(fig, slot, title, sub, spec, compact_mode=compact, show_title_block=show_title_block)
    fs = 0.72 if compact else 1.0
    _setup_axes_chrome(ax, spec, font_scale=fs, xtick_marks=True)

    xs = np.arange(len(MONTHS))
    ax.set_xlim(-0.55, len(MONTHS) - 0.45)
    ax.set_ylim(0, 118 if spec.value_labels_on_bars else 108)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xticks(xs)
    ax.set_xticklabels(MONTHS)
    ax.axhline(0, color=spec.baseline_color, linewidth=spec.baseline_lw, zorder=2.5)

    peak_idx = int(np.argmax(VALS_A))
    w = spec.bar_width_v
    r_px = spec.bar_radius_px * (0.75 if compact else 1.0)
    for i, val in enumerate(VALS_A):
        col = spec.peak_spotlight_color if (spec.peak_spotlight_color and i == peak_idx) else spec.palette[0]
        _draw_rounded_bar(
            ax,
            fig,
            xs[i] - w / 2,
            0.0,
            w,
            val,
            tl_px=r_px,
            tr_px=r_px,
            color=col,
            gradient=spec.bar_gradient,
            zorder=3.0,
        )
        if spec.value_labels_on_bars:
            ax.text(
                xs[i],
                val + 2.8,
                f"{int(val)}",
                ha="center",
                va="bottom",
                fontproperties=_fp(spec.callout_font_file, 7.6 * fs),
                color=spec.text_secondary,
                zorder=4.0,
            )


def _plot_horizontal_bar(
    fig: plt.Figure,
    slot: tuple,
    spec: DirectionSpec,
    *,
    compact: bool = False,
    show_title_block: bool = True,
) -> None:
    _, title, sub = CHART_METADATA[1]
    ax = _prepare_chart_slot(
        fig, slot, title, sub, spec, chart_kind="horizontal", compact_mode=compact, show_title_block=show_title_block
    )
    fs = 0.72 if compact else 1.0
    _setup_axes_chrome(ax, spec, font_scale=fs, horizontal_grid=False, vertical_grid=True)

    y_pos = np.arange(len(H_LABELS))[::-1]
    ax.set_ylim(-0.55, len(H_LABELS) - 0.45)
    ax.set_xlim(0, 112 if spec.value_labels_on_bars else 106)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_yticks(y_pos)
    ax.set_yticklabels(H_LABELS)
    ax.axvline(0, color=spec.baseline_color, linewidth=spec.baseline_lw, zorder=2.5)

    h = spec.bar_height_h
    r_px = spec.bar_radius_px * (0.75 if compact else 1.0)
    peak_idx = int(np.argmax(H_VALS))
    for i, val in enumerate(H_VALS):
        if spec.bar_track_bg:
            _draw_rounded_bar(
                ax,
                fig,
                0.0,
                y_pos[i] - h / 2,
                100.0,
                h,
                tl_px=r_px,
                tr_px=r_px,
                br_px=r_px,
                bl_px=r_px,
                color=spec.bar_track_bg,
                gradient=False,
                zorder=2.0,
            )
        col = spec.peak_spotlight_color if (spec.peak_spotlight_color and i == peak_idx) else spec.palette[0]
        _draw_rounded_bar(
            ax,
            fig,
            0.0,
            y_pos[i] - h / 2,
            val,
            h,
            tr_px=r_px,
            br_px=r_px,
            color=col,
            gradient=spec.bar_gradient,
            horizontal=True,
            zorder=3.0,
        )
        if spec.value_labels_on_bars:
            ax.text(
                val + 2.4,
                y_pos[i],
                f"{int(val)}",
                ha="left",
                va="center",
                fontproperties=_fp(spec.callout_font_file, 7.5 * fs),
                color=spec.text_secondary,
                zorder=4.0,
            )


def _plot_line(
    fig: plt.Figure,
    slot: tuple,
    spec: DirectionSpec,
    *,
    compact: bool = False,
    show_title_block: bool = True,
) -> None:
    _, title, sub = CHART_METADATA[2]
    legend = [("Series A", spec.palette[0]), ("Series B", spec.palette[1])]
    ax = _prepare_chart_slot(
        fig,
        slot,
        title,
        sub,
        spec,
        chart_kind="line",
        legend_items=None if spec.direct_line_labels else legend,
        as_shapes=True,
        compact_mode=compact,
        show_title_block=show_title_block,
    )
    fs = 0.72 if compact else 1.0
    _setup_axes_chrome(ax, spec, font_scale=fs, xtick_marks=True)

    xs = np.arange(len(MONTHS))
    ax.set_xlim(-0.32, len(MONTHS) - 0.68)
    ax.set_ylim(0, 108)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xticks(xs)
    ax.set_xticklabels(MONTHS)
    ax.axhline(0, color=spec.baseline_color, linewidth=spec.baseline_lw, zorder=2.0)

    ms_a = 5.4 * fs
    ax.plot(
        xs,
        VALS_A,
        color=spec.palette[0],
        linewidth=spec.line_lw * (0.88 if compact else 1.0),
        marker="o",
        markersize=ms_a,
        markerfacecolor=spec.palette[0],
        markeredgecolor=spec.ground_bg,
        markeredgewidth=1.5 * fs,
        zorder=4.0,
    )

    m2 = "o" if spec.secondary_marker == "hollow" else spec.secondary_marker
    mfc2 = spec.ground_bg if spec.secondary_marker in ("hollow", "D", "s") else spec.palette[1]
    mec2 = spec.palette[1] if spec.secondary_marker in ("hollow", "D", "s") else spec.ground_bg
    ms_b = (4.8 if spec.secondary_marker != "D" else 4.3) * fs
    ax.plot(
        xs,
        VALS_B,
        color=spec.palette[1],
        linestyle=spec.secondary_linestyle,
        linewidth=spec.line_lw * (0.80 if compact else 0.90),
        marker=m2,
        markersize=ms_b,
        markerfacecolor=mfc2,
        markeredgecolor=mec2,
        markeredgewidth=1.5 * fs,
        zorder=3.6,
    )

    if spec.direct_line_labels:
        ax.text(xs[-1] + 0.20, VALS_A[-1], "Series A", va="center", ha="left", fontproperties=_fp(spec.callout_font_file, 7.6 * fs), color=spec.palette[0])
        ax.text(xs[-1] + 0.20, VALS_B[-1], "Series B", va="center", ha="left", fontproperties=_fp(spec.callout_font_file, 7.6 * fs), color=spec.palette[1])


def _plot_area(
    fig: plt.Figure,
    slot: tuple,
    spec: DirectionSpec,
    *,
    compact: bool = False,
    show_title_block: bool = True,
) -> None:
    _, title, sub = CHART_METADATA[3]
    legend = [("Series A", spec.palette[0]), ("Series B", spec.palette[1])]
    ax = _prepare_chart_slot(
        fig,
        slot,
        title,
        sub,
        spec,
        chart_kind="area",
        legend_items=None if spec.direct_line_labels else legend,
        as_shapes=False,
        compact_mode=compact,
        show_title_block=show_title_block,
    )
    fs = 0.72 if compact else 1.0
    _setup_axes_chrome(ax, spec, font_scale=fs, xtick_marks=True)

    xs = np.arange(len(MONTHS))
    ax.set_xlim(-0.22, len(MONTHS) - 0.78)
    ax.set_ylim(0, 108)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xticks(xs)
    ax.set_xticklabels(MONTHS)
    ax.axhline(0, color=spec.baseline_color, linewidth=spec.baseline_lw, zorder=2.5)

    _gradient_area_fill(ax, xs, VALS_A, spec.palette[0], spec.area_alpha_top, zorder=2.0)
    _gradient_area_fill(ax, xs, VALS_B, spec.palette[1], spec.area_alpha_top * 0.85, zorder=2.1)

    ax.plot(
        xs,
        VALS_A,
        color=spec.palette[0],
        linewidth=spec.line_lw * (0.88 if compact else 1.0),
        marker="o",
        markersize=5.2 * fs,
        markerfacecolor=spec.palette[0],
        markeredgecolor=spec.ground_bg,
        markeredgewidth=1.5 * fs,
        zorder=4.0,
    )
    ax.plot(
        xs,
        VALS_B,
        color=spec.palette[1],
        linewidth=spec.line_lw * (0.80 if compact else 0.90),
        zorder=3.6,
    )

    if spec.direct_line_labels:
        ax.text(xs[-1] + 0.18, VALS_A[-1], "Series A", va="center", ha="left", fontproperties=_fp(spec.callout_font_file, 7.6 * fs), color=spec.palette[0])
        ax.text(xs[-1] + 0.18, VALS_B[-1], "Series B", va="center", ha="left", fontproperties=_fp(spec.callout_font_file, 7.6 * fs), color=spec.palette[1])


def _plot_donut(
    fig: plt.Figure,
    slot: tuple,
    spec: DirectionSpec,
    *,
    compact: bool = False,
    show_title_block: bool = True,
) -> None:
    _, title, sub = CHART_METADATA[4]
    legend = [
        (f"{lbl} · {val}%", spec.palette[i])
        for i, (lbl, val) in enumerate(zip(DONUT_LABELS, DONUT_VALS))
    ]
    ax = _prepare_chart_slot(
        fig,
        slot,
        title,
        sub,
        spec,
        chart_kind="donut",
        legend_items=None if spec.direct_donut_labels else legend,
        compact_mode=compact,
        show_title_block=show_title_block,
    )
    fs = 0.72 if compact else 1.0
    ax.set_facecolor(spec.ground_bg)
    ax.set_zorder(2.0)
    ax.set_aspect("equal")
    ax.axis("off")

    rad = 0.88 if spec.direct_donut_labels else 1.08
    wedges, _ = ax.pie(
        DONUT_VALS,
        colors=list(spec.palette[:3]),
        startangle=90,
        counterclock=False,
        radius=rad,
        wedgeprops={
            "width": spec.donut_width * rad,
            "edgecolor": spec.ground_bg,
            "linewidth": 2.4 * fs,
        },
    )
    for w in wedges:
        w.set_zorder(3)

    ax.text(
        0,
        0.04,
        "100%",
        ha="center",
        va="center",
        fontproperties=_fp(spec.title_font_file, 14.5 * fs),
        color=spec.text_primary,
    )
    ax.text(
        0,
        -0.16,
        "total share",
        ha="center",
        va="center",
        fontproperties=_fp(spec.subtitle_font_file, 7.6 * fs),
        color=spec.text_muted,
    )

    if spec.direct_donut_labels:
        # Clean radial elbow external callouts (Enterprise 42%, Growth 29%, Starter 29%)
        ax.set_xlim(-1.72, 1.72)
        ax.set_ylim(-1.26, 1.26)
        for w, lbl, val in zip(wedges, DONUT_LABELS, DONUT_VALS):
            ang = np.deg2rad(0.5 * (w.theta1 + w.theta2))
            cos_a, sin_a = np.cos(ang), np.sin(ang)
            x0, y0 = cos_a * (rad + 0.03), sin_a * (rad + 0.03)
            x1, y1 = cos_a * (rad + 0.17), sin_a * (rad + 0.17)
            sgn = 1.0 if cos_a >= 0 else -1.0
            x2 = x1 + sgn * 0.11
            ax.plot([x0, x1, x2], [y0, y1, y1], color="#9DB2CC", linewidth=0.9 * fs, zorder=2)
            ha = "left" if sgn > 0 else "right"
            ax.text(
                x2 + sgn * 0.05,
                y1,
                f"{lbl}\n{val}%",
                ha=ha,
                va="center",
                fontproperties=_fp(spec.callout_font_file, 7.2 * fs),
                color=spec.text_secondary,
            )


def _plot_scatter(
    fig: plt.Figure,
    slot: tuple,
    spec: DirectionSpec,
    *,
    compact: bool = False,
    show_title_block: bool = True,
) -> None:
    _, title, sub = CHART_METADATA[5]
    legend = [("Cohort A", spec.palette[0]), ("Cohort B", spec.palette[1])]
    ax = _prepare_chart_slot(
        fig,
        slot,
        title,
        sub,
        spec,
        legend_items=legend,
        as_shapes=True,
        compact_mode=compact,
        show_title_block=show_title_block,
    )
    fs = 0.72 if compact else 1.0
    _setup_axes_chrome(ax, spec, font_scale=fs, xtick_marks=True)

    ax.set_xlim(-3.0, 104)
    ax.set_ylim(0, 108)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.axhline(0, color=spec.baseline_color, linewidth=spec.baseline_lw, zorder=2.0)

    s_main = (56 if not compact else 32)
    ax.scatter(
        SCATTER_X,
        SCATTER_YA,
        s=s_main,
        color=spec.palette[0],
        edgecolors=spec.ground_bg,
        linewidths=1.35 * fs,
        alpha=0.92,
        zorder=4.0,
    )

    m2 = "D" if spec.secondary_marker == "D" else "o"
    fc2 = spec.ground_bg if spec.secondary_marker in ("hollow", "D") else spec.palette[1]
    ec2 = spec.palette[1] if spec.secondary_marker in ("hollow", "D") else spec.ground_bg
    lw2 = (1.55 if spec.secondary_marker in ("hollow", "D") else 1.35) * fs
    ax.scatter(
        SCATTER_X,
        SCATTER_YB,
        s=s_main * (0.68 if m2 == "D" else 0.90),
        marker=m2,
        color=fc2,
        edgecolors=ec2,
        linewidths=lw2,
        alpha=0.95,
        zorder=3.8,
    )


def _plot_heatmap(
    fig: plt.Figure,
    slot: tuple,
    spec: DirectionSpec,
    *,
    compact: bool = False,
    show_title_block: bool = True,
) -> None:
    _, title, sub = CHART_METADATA[6]
    ax = _prepare_chart_slot(
        fig, slot, title, sub, spec, chart_kind="heatmap", compact_mode=compact, show_title_block=show_title_block
    )
    fs = 0.72 if compact else 1.0
    _setup_axes_chrome(ax, spec, font_scale=fs, horizontal_grid=False, vertical_grid=False)

    nrows, ncols = HEAT_DATA.shape
    ax.set_xlim(-0.08, ncols + 0.08)
    ax.set_ylim(-0.66, nrows + 0.05)

    ax.xaxis.tick_top()
    ax.set_xticks(np.arange(ncols) + 0.5)
    ax.set_xticklabels(HEAT_DAYS)
    ax.set_yticks(np.arange(nrows) + 0.5)
    ax.set_yticklabels(HEAT_WEEKS[::-1])
    ax.tick_params(axis="x", length=0, pad=4 * fs)

    vmin, vmax = HEAT_DATA.min(), HEAT_DATA.max()
    stops = spec.heat_stops
    gutter = spec.heat_gutter
    cw = 1.0 - gutter
    ch = 1.0 - gutter
    r_px = spec.heat_radius_px * (0.72 if compact else 1.0)

    for r in range(nrows):
        yc = (nrows - 1 - r) + gutter / 2
        for c in range(ncols):
            val = HEAT_DATA[r, c]
            norm = (val - vmin) / max(vmax - vmin, 1e-9)
            idx = min(int(norm * len(stops)), len(stops) - 1)
            path = _rounded_rect_path(
                ax, fig, c + gutter / 2, yc, cw, ch, tl_px=r_px, tr_px=r_px, br_px=r_px, bl_px=r_px
            )
            ax.add_patch(PathPatch(path, facecolor=stops[idx], edgecolor="none", zorder=3.0))
            if spec.heatmap_cell_values:
                txt_col = "#FFFFFF" if idx >= 3 else spec.text_primary
                ax.text(
                    c + 0.5,
                    yc + ch / 2,
                    f"{int(val)}",
                    ha="center",
                    va="center",
                    fontproperties=_fp(spec.tick_font_file, 6.7 * fs),
                    color=txt_col,
                    zorder=4.0,
                )

    # Discrete 5-step horizontal Low -> High scale tucked into bottom margin
    y_leg = -0.48
    pill_w = 0.36
    pill_h = 0.22
    gap_leg = 0.07
    total_w = len(stops) * pill_w + (len(stops) - 1) * gap_leg
    start_x = (ncols - total_w) / 2.0
    ax.text(
        start_x - 0.14,
        y_leg + pill_h / 2,
        "Low",
        ha="right",
        va="center",
        fontproperties=_fp(spec.tick_font_file, 7.2 * fs),
        color=spec.text_muted,
    )
    leg_r = min(r_px, 2.5)
    for k_idx, col in enumerate(stops):
        p = _rounded_rect_path(
            ax,
            fig,
            start_x + k_idx * (pill_w + gap_leg),
            y_leg,
            pill_w,
            pill_h,
            tl_px=leg_r,
            tr_px=leg_r,
            br_px=leg_r,
            bl_px=leg_r,
        )
        ax.add_patch(PathPatch(p, facecolor=col, edgecolor="none", zorder=3.0))
    ax.text(
        start_x + total_w + 0.14,
        y_leg + pill_h / 2,
        "High",
        ha="left",
        va="center",
        fontproperties=_fp(spec.tick_font_file, 7.2 * fs),
        color=spec.text_muted,
    )


def _plot_grouped_bar(
    fig: plt.Figure,
    slot: tuple,
    spec: DirectionSpec,
    *,
    compact: bool = False,
    show_title_block: bool = True,
) -> None:
    _, title, sub = CHART_METADATA[7]
    legend = [("Pipeline", spec.palette[0]), ("Closed-Won", spec.palette[1])]
    ax = _prepare_chart_slot(
        fig, slot, title, sub, spec, legend_items=legend, compact_mode=compact, show_title_block=show_title_block
    )
    fs = 0.72 if compact else 1.0
    _setup_axes_chrome(ax, spec, font_scale=fs, xtick_marks=True)

    xs = np.arange(len(MONTHS))
    ax.set_xlim(-0.55, len(MONTHS) - 0.45)
    ax.set_ylim(0, 108)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xticks(xs)
    ax.set_xticklabels(MONTHS)
    ax.axhline(0, color=spec.baseline_color, linewidth=spec.baseline_lw, zorder=2.5)

    w = spec.bar_width_g
    gap = 0.035
    r_px = spec.bar_radius_px * (0.75 if compact else 1.0)
    for i in range(len(MONTHS)):
        _draw_rounded_bar(
            ax, fig, xs[i] - w - gap / 2, 0.0, w, VALS_A[i], tl_px=r_px, tr_px=r_px, color=spec.palette[0], gradient=spec.bar_gradient
        )
        _draw_rounded_bar(
            ax, fig, xs[i] + gap / 2, 0.0, w, VALS_B[i], tl_px=r_px, tr_px=r_px, color=spec.palette[1], gradient=spec.bar_gradient
        )


def _plot_stacked_bar(
    fig: plt.Figure,
    slot: tuple,
    spec: DirectionSpec,
    *,
    compact: bool = False,
    show_title_block: bool = True,
) -> None:
    _, title, sub = CHART_METADATA[8]
    legend = [
        ("Core", spec.palette[0]),
        ("Add-on", spec.palette[1]),
        ("Services", spec.palette[2]),
    ]
    ax = _prepare_chart_slot(
        fig, slot, title, sub, spec, legend_items=legend, compact_mode=compact, show_title_block=show_title_block
    )
    fs = 0.72 if compact else 1.0
    _setup_axes_chrome(ax, spec, font_scale=fs, xtick_marks=True)

    xs = np.arange(len(MONTHS))
    ax.set_xlim(-0.55, len(MONTHS) - 0.45)
    ax.set_ylim(0, 108)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xticks(xs)
    ax.set_xticklabels(MONTHS)
    ax.axhline(0, color=spec.baseline_color, linewidth=spec.baseline_lw, zorder=2.5)

    w = spec.bar_width_s
    sep = spec.stack_gap
    r_px = spec.bar_radius_px * (0.75 if compact else 1.0)
    for i in range(len(MONTHS)):
        h1, h2, h3 = STACK_1[i], STACK_2[i], STACK_3[i]
        _draw_rounded_bar(ax, fig, xs[i] - w / 2, 0.0, w, h1 - sep * 0.5, color=spec.palette[0], gradient=False)
        _draw_rounded_bar(ax, fig, xs[i] - w / 2, h1 + sep * 0.5, w, h2 - sep, color=spec.palette[1], gradient=False)
        _draw_rounded_bar(
            ax,
            fig,
            xs[i] - w / 2,
            h1 + h2 + sep * 0.5,
            w,
            h3 - sep * 0.5,
            tl_px=r_px,
            tr_px=r_px,
            color=spec.palette[2],
            gradient=False,
        )


CHART_RENDERERS = [
    _plot_vertical_bar,
    _plot_horizontal_bar,
    _plot_line,
    _plot_area,
    _plot_donut,
    _plot_scatter,
    _plot_heatmap,
    _plot_grouped_bar,
    _plot_stacked_bar,
]


# ---------------------------------------------------------------------------
# Gallery Builders: 5 Full Individual Galleries + Side-by-Side Comparison
# ---------------------------------------------------------------------------
def render_direction_gallery(spec: DirectionSpec) -> Path:
    fig = plt.figure(figsize=(18.5, 14.5), dpi=200, facecolor=spec.ground_bg)

    # Clean, cardless gallery header anchored on open paper
    fig.text(
        0.035,
        0.966,
        f"{spec.idx:02d}  {spec.name}",
        ha="left",
        va="top",
        fontproperties=_fp(spec.title_font_file, 19.5),
        color=spec.text_primary,
    )
    fig.text(
        0.035,
        0.938,
        f"{spec.inspiration}  —  {spec.thesis}",
        ha="left",
        va="top",
        fontproperties=_fp(spec.subtitle_font_file, 9.6),
        color=spec.text_muted,
    )

    # Minimal 4-color + heatmap token strip on top-right
    swatch_x0 = 0.875
    for idx, col in enumerate(spec.palette):
        sw = FancyBboxPatch(
            (swatch_x0 + idx * 0.023, 0.946),
            0.017,
            0.017,
            boxstyle="round,pad=0,rounding_size=0.003" if spec.bar_radius_px > 0 else "square,pad=0",
            transform=fig.transFigure,
            facecolor=col,
            edgecolor="none",
            zorder=3.0,
        )
        fig.patches.append(sw)

    # Full-width hairline separator under header banner
    fig.add_artist(
        Line2D(
            [0.035, 0.965],
            [0.916, 0.916],
            transform=fig.transFigure,
            color=spec.grid_color,
            linewidth=1.0,
            zorder=2.0,
        )
    )

    # Spacious 3x3 invisible Swiss grid (no boxes!)
    margin_x = 0.035
    margin_bottom = 0.030
    top_area = 0.892
    gap_x = 0.042
    gap_y = 0.044
    cw = (1.0 - 2 * margin_x - 2 * gap_x) / 3.0
    ch = (top_area - margin_bottom - 2 * gap_y) / 3.0

    for idx, fn in enumerate(CHART_RENDERERS):
        row, col = divmod(idx, 3)
        sx = margin_x + col * (cw + gap_x)
        sy = top_area - (row + 1) * ch - row * gap_y
        fn(fig, (sx, sy, cw, ch), spec, compact=False, show_title_block=True)

    out_path = OUT_DIR / f"{spec.slug}.png"
    fig.savefig(out_path, dpi=200, facecolor=spec.ground_bg)
    plt.close(fig)
    return out_path


def render_side_by_side_comparison() -> Path:
    """Render a high-res 9-row x 5-column side-by-side matrix across all 5 directions."""
    bg = "#FFFFFF"
    fig = plt.figure(figsize=(24.5, 31.0), dpi=160, facecolor=bg)

    # Matrix header
    fig.text(
        0.025,
        0.988,
        "SatyArt Signature V2 — Side-by-Side Direction Comparison",
        ha="left",
        va="top",
        fontproperties=_fp("Inter-700.ttf", 20.0),
        color="#0F172A",
    )
    fig.text(
        0.025,
        0.974,
        "Nine master reference charts rendered with identical underlying datasets across five distinct standalone aesthetics",
        ha="left",
        va="top",
        fontproperties=_fp("Inter-400.ttf", 10.5),
        color="#475569",
    )

    label_col_w = 0.125
    left_start = 0.155
    right_end = 0.982
    gap_x = 0.015
    col_w = (right_end - left_start - 4 * gap_x) / 5.0

    top_rows = 0.938
    bottom_end = 0.018
    gap_y = 0.012
    row_h = (top_rows - bottom_end - 8 * gap_y) / 9.0

    # Column direction banners + palette strips (flat typographic headers, zero rounded cards)
    for c_idx, spec in enumerate(DIRECTIONS):
        cx = left_start + c_idx * (col_w + gap_x)
        if spec.ground_bg != "#FFFFFF":
            hdr_patch = FancyBboxPatch(
                (cx, top_rows + 0.004),
                col_w,
                0.021,
                boxstyle="square,pad=0",
                transform=fig.transFigure,
                facecolor=spec.ground_bg,
                edgecolor="none",
                zorder=1.0,
            )
            fig.patches.append(hdr_patch)
        fig.add_artist(
            Line2D(
                [cx, cx + col_w],
                [top_rows + 0.004, top_rows + 0.004],
                transform=fig.transFigure,
                color=spec.palette[0],
                linewidth=1.5,
                zorder=2.0,
            )
        )
        fig.text(
            cx + 0.008,
            top_rows + 0.022,
            f"{spec.idx}. {spec.name}",
            ha="left",
            va="top",
            fontproperties=_fp(spec.title_font_file, 10.6),
            color=spec.text_primary,
            zorder=3.0,
        )
        for p_idx, hex_col in enumerate(spec.palette):
            sw = FancyBboxPatch(
                (cx + 0.008 + p_idx * 0.014, top_rows + 0.0075),
                0.010,
                0.0055,
                boxstyle="square,pad=0",
                transform=fig.transFigure,
                facecolor=hex_col,
                edgecolor="none",
                zorder=3.0,
            )
            fig.patches.append(sw)

    # Render each row (one chart type) across all 5 directions
    for r_idx, ((_, c_title, c_sub), renderer) in enumerate(zip(CHART_METADATA, CHART_RENDERERS)):
        ry = top_rows - (r_idx + 1) * row_h - r_idx * gap_y

        # Subtle horizontal divider between rows
        if r_idx > 0:
            div_y = ry + row_h + gap_y * 0.5
            fig.add_artist(
                Line2D(
                    [0.025, right_end],
                    [div_y, div_y],
                    transform=fig.transFigure,
                    color="#E2E8F0",
                    linewidth=0.75,
                    zorder=1.0,
                )
            )

        # Row left metadata column
        fig.text(
            0.025,
            ry + row_h * 0.62,
            f"{r_idx + 1}. {c_title}",
            ha="left",
            va="top",
            fontproperties=_fp("Inter-600.ttf", 10.8),
            color="#0F172A",
        )
        fig.text(
            0.025,
            ry + row_h * 0.44,
            c_sub,
            ha="left",
            va="top",
            fontproperties=_fp("Inter-400.ttf", 8.6),
            color="#64748B",
        )

        # Render the 5 directions cleanly side-by-side
        for c_idx, spec in enumerate(DIRECTIONS):
            cx = left_start + c_idx * (col_w + gap_x)
            # If direction uses off-white paper ground (Botanical Terracotta), give that cell its exact ground color without border box chrome
            if spec.ground_bg != "#FFFFFF":
                bg_tile = FancyBboxPatch(
                    (cx, ry),
                    col_w,
                    row_h,
                    boxstyle="square,pad=0",
                    transform=fig.transFigure,
                    facecolor=spec.ground_bg,
                    edgecolor="none",
                    zorder=0.4,
                )
                fig.patches.append(bg_tile)
            pad_in_x = 0.005
            pad_in_y = 0.004
            renderer(
                fig,
                (cx + pad_in_x, ry + pad_in_y, col_w - 2 * pad_in_x, row_h - 2 * pad_in_y),
                spec,
                compact=True,
                show_title_block=False,
            )

    out_path = OUT_DIR / "comparison_side_by_side.png"
    fig.savefig(out_path, dpi=160, facecolor=bg)
    plt.close(fig)
    return out_path


def main() -> None:
    for spec in DIRECTIONS:
        p = render_direction_gallery(spec)
        print(f"Rendered {spec.idx}. {spec.name} -> {p}")
    cmp_path = render_side_by_side_comparison()
    print(f"Rendered Side-by-Side Comparison -> {cmp_path}")


if __name__ == "__main__":
    main()
