"""Generate three visual design exploration galleries for SatyArt.

Each gallery renders the nine master reference charts using identical underlying
datasets under three distinct visual directions:
  1. Refined Signature (evolution of SatyArt's existing identity)
  2. Premium Editorial (publication-grade serif + restrained ink aesthetic)
  3. Modern Analytics  (contemporary product-analytics & LS Graphics-inspired UI)

Outputs are saved strictly under references/design-exploration/ as internal
design experiments. Production code in src/satyart/ is NOT modified.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import matplotlib
matplotlib.use("Agg")

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, PathPatch, Polygon
from matplotlib.path import Path as MplPath
import numpy as np


OUT_DIR = Path(__file__).resolve().parent


# ---------------------------------------------------------------------------
# Identical Datasets Across All Three Visual Directions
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

# Three stacked tiers summing identically to VALS_A [42, 68, 54, 89, 73, 96]
STACK_1 = np.array([14, 22, 18, 29, 24, 31], dtype=float)
STACK_2 = np.array([16, 26, 21, 34, 28, 37], dtype=float)
STACK_3 = np.array([12, 20, 15, 26, 21, 28], dtype=float)


# ---------------------------------------------------------------------------
# Direction Theme Specifications
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class DirectionSpec:
    slug: str
    name: str
    tagline: str
    canvas_bg: str
    card_bg: str
    card_border: str
    card_radius_px: float
    card_shadow: bool
    top_accent_rule: bool
    title_font: str
    title_weight: str
    title_size: float
    body_font: str
    subtitle_size: float
    subtitle_italic: bool
    tick_size: float
    text_primary: str
    text_secondary: str
    text_muted: str
    grid_color: str
    grid_style: str
    grid_lw: float
    baseline_color: str
    baseline_lw: float
    palette: tuple[str, str, str, str]
    heat_stops: tuple[str, str, str, str, str]
    bar_radius_px: float
    bar_width_v: float
    bar_width_g: float
    bar_width_s: float
    bar_height_h: float
    heat_radius_px: float
    line_lw: float
    area_alpha_top: float
    donut_ring_width: float
    legend_position: str  # "bottom" | "top_right_header" | "top_left_bar"
    show_kpi_badges: bool
    show_direct_labels: bool


DIRECTIONS: list[DirectionSpec] = [
    DirectionSpec(
        slug="direction_1_refined_signature",
        name="Direction 1 — Refined Signature",
        tagline="Evolved SatyArt identity: luminous rounded cards, top-capped bars, crisp haloed markers, dot legends",
        canvas_bg="#F3F4FA",
        card_bg="#FFFFFF",
        card_border="#E5E8F2",
        card_radius_px=14.0,
        card_shadow=False,
        top_accent_rule=False,
        title_font="Segoe UI",
        title_weight="semibold",
        title_size=12.5,
        body_font="Segoe UI",
        subtitle_size=8.7,
        subtitle_italic=False,
        tick_size=8.4,
        text_primary="#1B1F33",
        text_secondary="#555C73",
        text_muted="#798096",
        grid_color="#ECEEF5",
        grid_style="-",
        grid_lw=0.9,
        baseline_color="#CFD4E4",
        baseline_lw=1.1,
        palette=("#7959F5", "#14B8A6", "#E5A514", "#F46E61"),
        heat_stops=("#F1ECFF", "#D5C9FC", "#AF99FA", "#9072F7", "#7959F5"),
        bar_radius_px=5.5,
        bar_width_v=0.52,
        bar_width_g=0.33,
        bar_width_s=0.48,
        bar_height_h=0.54,
        heat_radius_px=4.5,
        line_lw=2.4,
        area_alpha_top=0.28,
        donut_ring_width=0.33,
        legend_position="bottom",
        show_kpi_badges=False,
        show_direct_labels=False,
    ),
    DirectionSpec(
        slug="direction_2_premium_editorial",
        name="Direction 2 — Premium Editorial",
        tagline="Publication-grade restraint: warm ivory paper, Georgia Pro serif voice, micro-radius bars, direct annotations",
        canvas_bg="#F5F3ED",
        card_bg="#FFFEFB",
        card_border="#E4DFD4",
        card_radius_px=2.0,
        card_shadow=False,
        top_accent_rule=True,
        title_font="Georgia Pro",
        title_weight="semibold",
        title_size=12.4,
        body_font="Arial Nova",
        subtitle_size=8.4,
        subtitle_italic=True,
        tick_size=8.2,
        text_primary="#181A20",
        text_secondary="#524F47",
        text_muted="#757168",
        grid_color="#EAE6DC",
        grid_style=":",
        grid_lw=0.95,
        baseline_color="#8E897C",
        baseline_lw=1.1,
        palette=("#3C3499", "#0E8B7A", "#C88919", "#CC5547"),
        heat_stops=("#F3F0E8", "#D6D1EB", "#A197D1", "#6C60B5", "#3C3499"),
        bar_radius_px=1.5,
        bar_width_v=0.46,
        bar_width_g=0.31,
        bar_width_s=0.44,
        bar_height_h=0.48,
        heat_radius_px=2.0,
        line_lw=2.1,
        area_alpha_top=0.18,
        donut_ring_width=0.27,
        legend_position="top_right_header",
        show_kpi_badges=False,
        show_direct_labels=True,
    ),
    DirectionSpec(
        slug="direction_3_modern_analytics",
        name="Direction 3 — Modern Analytics",
        tagline="Contemporary product-analytics UI: elevated slate cards, Arial Nova hierarchy, header KPI badges & layered fills",
        canvas_bg="#EEF2F7",
        card_bg="#FFFFFF",
        card_border="#DCE3EE",
        card_radius_px=12.0,
        card_shadow=True,
        top_accent_rule=False,
        title_font="Arial Nova",
        title_weight="bold",
        title_size=12.0,
        body_font="Arial Nova",
        subtitle_size=8.4,
        subtitle_italic=False,
        tick_size=8.1,
        text_primary="#0F172A",
        text_secondary="#475569",
        text_muted="#64748B",
        grid_color="#E6ECF4",
        grid_style="--",
        grid_lw=0.85,
        baseline_color="#CBD5E1",
        baseline_lw=1.1,
        palette=("#5B4EF5", "#06B6D4", "#F59E0B", "#F43F5E"),
        heat_stops=("#EEF2FF", "#C7D2FE", "#A5B4FC", "#7C74F8", "#5B4EF5"),
        bar_radius_px=4.5,
        bar_width_v=0.50,
        bar_width_g=0.32,
        bar_width_s=0.46,
        bar_height_h=0.52,
        heat_radius_px=5.0,
        line_lw=2.5,
        area_alpha_top=0.30,
        donut_ring_width=0.34,
        legend_position="top_left_bar",
        show_kpi_badges=True,
        show_direct_labels=False,
    ),
]


# ---------------------------------------------------------------------------
# Geometry Helpers (Pixel-Accurate Rounded Rectangles & Gradients)
# ---------------------------------------------------------------------------
def _px_to_data(ax: plt.Axes, fig: plt.Figure, radius_px: float) -> tuple[float, float]:
    """Convert a screen-pixel radius into distortion-free (rx_data, ry_data)."""
    pos = ax.get_position()
    fig_w_px, fig_h_px = fig.get_size_inches() * fig.dpi
    ax_w_px = max(pos.width * fig_w_px, 1.0)
    ax_h_px = max(pos.height * fig_h_px, 1.0)
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    rx = radius_px * abs(x1 - x0) / ax_w_px
    ry = radius_px * abs(y1 - y0) / ax_h_px
    return rx, ry


def _rounded_rect_patch(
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
    facecolor: str = "#7959F5",
    edgecolor: str = "none",
    linewidth: float = 0.0,
    zorder: float = 3.0,
    alpha: float = 1.0,
) -> PathPatch:
    """Draw a rectangle with independent per-corner pixel-accurate radii."""
    rx_unit, ry_unit = _px_to_data(ax, fig, 1.0)

    def _clamp(r_px: float) -> tuple[float, float]:
        rx = min(r_px * rx_unit, w * 0.48)
        ry = min(r_px * ry_unit, h * 0.48)
        return rx, ry

    tlx, tly = _clamp(tl_px)
    trx, try_ = _clamp(tr_px)
    brx, bry = _clamp(br_px)
    blx, bly = _clamp(bl_px)

    k = 0.55228475
    verts = []
    codes = []

    # Start on bottom edge after bottom-left corner
    verts.append((x + blx, y))
    codes.append(MplPath.MOVETO)

    # Bottom edge -> bottom-right corner
    verts.append((x + w - brx, y))
    codes.append(MplPath.LINETO)
    if brx > 0 or bry > 0:
        verts.extend([
            (x + w - brx * (1 - k), y),
            (x + w, y + bry * (1 - k)),
            (x + w, y + bry),
        ])
        codes.extend([MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4])

    # Right edge -> top-right corner
    verts.append((x + w, y + h - try_))
    codes.append(MplPath.LINETO)
    if trx > 0 or try_ > 0:
        verts.extend([
            (x + w, y + h - try_ * (1 - k)),
            (x + w - trx * (1 - k), y + h),
            (x + w - trx, y + h),
        ])
        codes.extend([MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4])

    # Top edge -> top-left corner
    verts.append((x + tlx, y + h))
    codes.append(MplPath.LINETO)
    if tlx > 0 or tly > 0:
        verts.extend([
            (x + tlx * (1 - k), y + h),
            (x, y + h - tly * (1 - k)),
            (x, y + h - tly),
        ])
        codes.extend([MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4])

    # Left edge -> bottom-left corner
    verts.append((x, y + bly))
    codes.append(MplPath.LINETO)
    if blx > 0 or bly > 0:
        verts.extend([
            (x, y + bly * (1 - k)),
            (x + blx * (1 - k), y),
            (x + blx, y),
        ])
        codes.extend([MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4])

    verts.append((x + blx, y))
    codes.append(MplPath.CLOSEPOLY)

    patch = PathPatch(
        MplPath(verts, codes),
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=linewidth,
        zorder=zorder,
        alpha=alpha,
    )
    ax.add_patch(patch)
    return patch


def _gradient_area_fill(
    ax: plt.Axes,
    x: Sequence[float],
    y: Sequence[float],
    color: str,
    alpha_top: float,
    zorder: float = 2.0,
) -> None:
    """Render a smooth vertical gradient fill under a curve, clipped to y>=0."""
    xs = np.asarray(x, dtype=float)
    ys = np.asarray(y, dtype=float)
    x_min, x_max = xs.min(), xs.max()
    y_max = max(float(ys.max()), 1.0)

    rgb = mcolors.to_rgb(color)
    grad = np.zeros((256, 1, 4), dtype=float)
    grad[:, 0, 0] = rgb[0]
    grad[:, 0, 1] = rgb[1]
    grad[:, 0, 2] = rgb[2]
    # origin='lower' -> row 0 is y=0, row 255 is y_max
    grad[:, 0, 3] = np.linspace(0.02, alpha_top, 256) ** 1.15

    poly_xy = np.column_stack([
        np.concatenate([[xs[0]], xs, [xs[-1]]]),
        np.concatenate([[0.0], ys, [0.0]]),
    ])
    clip_poly = Polygon(poly_xy, closed=True, facecolor="none", edgecolor="none")
    ax.add_patch(clip_poly)

    im = ax.imshow(
        grad,
        aspect="auto",
        extent=[x_min, x_max, 0.0, y_max],
        origin="lower",
        zorder=zorder,
        interpolation="bicubic",
    )
    im.set_clip_path(clip_poly)


def _draw_dot_legend(
    fig: plt.Figure,
    items: list[tuple[str, str]],
    x: float,
    y: float,
    ha: str,
    spec: DirectionSpec,
) -> None:
    """Draw crisp dot-swatch legend directly in figure coordinates."""
    # Render using a tiny dedicated invisible axes at figure coordinates so spacing is razor sharp
    handles = [
        Line2D(
            [0],
            [0],
            marker="o",
            linestyle="none",
            markersize=6.0,
            markerfacecolor=col,
            markeredgecolor=col,
            label=lbl,
        )
        for lbl, col in items
    ]
    anchor_ax = fig.add_axes([x, y, 0.001, 0.001])
    anchor_ax.set_zorder(3.0)
    anchor_ax.axis("off")
    loc = "center" if ha == "center" else ("center left" if ha == "left" else "center right")
    anchor_ax.legend(
        handles=handles,
        loc=loc,
        bbox_to_anchor=(0.0, 0.0),
        ncol=len(items),
        frameon=False,
        handletextpad=0.35,
        columnspacing=1.25,
        borderpad=0.0,
        prop={"family": spec.body_font, "size": spec.tick_size + 0.1},
        labelcolor=spec.text_secondary,
    )


def _setup_axes_chrome(
    ax: plt.Axes,
    spec: DirectionSpec,
    *,
    horizontal_grid: bool = True,
    vertical_grid: bool = False,
) -> None:
    """Apply clean spine, tick, and grid chrome to an axes."""
    ax.set_facecolor(spec.card_bg)
    for side in ("top", "right", "bottom", "left"):
        ax.spines[side].set_visible(False)

    ax.tick_params(
        axis="both",
        which="both",
        length=0,
        pad=6,
        colors=spec.text_secondary,
        labelsize=spec.tick_size,
    )
    for lbl in ax.get_xticklabels() + ax.get_yticklabels():
        lbl.set_fontfamily(spec.body_font)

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
# Card Container & Typography Header
# ---------------------------------------------------------------------------
def _draw_card(
    fig: plt.Figure,
    box: tuple[float, float, float, float],
    title: str,
    subtitle: str,
    spec: DirectionSpec,
    *,
    kpi_text: str | None = None,
    legend_items: list[tuple[str, str]] | None = None,
    chart_kind: str = "standard",
) -> plt.Axes:
    """Create a polished card container, aligned header, optional legend, and plot axes."""
    cx, cy, cw, ch = box
    fig_w_px, fig_h_px = fig.get_size_inches() * fig.dpi
    rx = spec.card_radius_px / fig_w_px
    ry = spec.card_radius_px / fig_h_px

    if spec.card_shadow:
        shadow = FancyBboxPatch(
            (cx + 1.5 / fig_w_px, cy - 2.5 / fig_h_px),
            cw,
            ch,
            boxstyle=f"round,pad=0,rounding_size={min(rx, ry)}",
            transform=fig.transFigure,
            facecolor="#0F172A",
            edgecolor="none",
            alpha=0.045,
            zorder=0.2,
        )
        fig.patches.append(shadow)

    card = FancyBboxPatch(
        (cx, cy),
        cw,
        ch,
        boxstyle=f"round,pad=0,rounding_size={min(rx, ry)}",
        transform=fig.transFigure,
        facecolor=spec.card_bg,
        edgecolor=spec.card_border,
        linewidth=1.0,
        zorder=0.4,
    )
    fig.patches.append(card)

    if spec.top_accent_rule:
        fig.add_artist(
            Line2D(
                [cx, cx + cw],
                [cy + ch, cy + ch],
                transform=fig.transFigure,
                color=spec.text_primary,
                linewidth=1.8,
                zorder=1.5,
            )
        )

    pad_x = 0.017
    pad_top = 0.022
    header_x = cx + pad_x
    title_y = cy + ch - pad_top
    sub_y = title_y - 0.022

    # Card title (strictly left-aligned to card interior across ALL 9 chart types)
    fig.text(
        header_x,
        title_y,
        title,
        ha="left",
        va="top",
        fontfamily=spec.title_font,
        fontweight=spec.title_weight,
        fontsize=spec.title_size,
        color=spec.text_primary,
        zorder=5.0,
    )
    fig.text(
        header_x,
        sub_y,
        subtitle,
        ha="left",
        va="top",
        fontfamily=spec.body_font,
        fontstyle="italic" if spec.subtitle_italic else "normal",
        fontsize=spec.subtitle_size,
        color=spec.text_muted,
        zorder=5.0,
    )

    # Optional KPI pill in Direction 3
    if spec.show_kpi_badges and kpi_text:
        fig.text(
            cx + cw - pad_x,
            title_y - 0.002,
            kpi_text,
            ha="right",
            va="top",
            fontfamily=spec.body_font,
            fontweight="bold",
            fontsize=8.3,
            color=spec.palette[0],
            bbox={
                "boxstyle": "round,pad=0.32,rounding_size=0.4",
                "facecolor": "#F1F0FE",
                "edgecolor": "#E0DEFC",
                "linewidth": 0.8,
            },
            zorder=5.0,
        )

    # Allocate axes bounds carefully depending on legend position & chart type
    has_legend = bool(legend_items)
    top_reserve = 0.064
    bottom_reserve = 0.036

    if chart_kind == "heatmap":
        top_reserve = 0.088
        bottom_reserve = 0.032
    elif chart_kind == "donut":
        top_reserve = 0.062
        bottom_reserve = 0.046 if (has_legend and spec.legend_position == "bottom") else 0.022

    if has_legend and spec.legend_position == "bottom":
        bottom_reserve = 0.056 if chart_kind != "donut" else 0.052
        _draw_dot_legend(
            fig,
            legend_items,
            cx + cw * 0.5,
            cy + 0.018,
            "center",
            spec,
        )
    elif has_legend and spec.legend_position == "top_right_header":
        _draw_dot_legend(
            fig,
            legend_items,
            cx + cw - pad_x,
            title_y - 0.007,
            "right",
            spec,
        )
        top_reserve = max(top_reserve, 0.068)
    elif has_legend and spec.legend_position == "top_left_bar":
        _draw_dot_legend(
            fig,
            legend_items,
            header_x,
            sub_y - 0.025,
            "left",
            spec,
        )
        top_reserve = max(top_reserve, 0.090)

    left_pad = 0.036 if chart_kind not in ("donut", "horizontal", "heatmap") else (
        0.058 if chart_kind == "horizontal" else (0.030 if chart_kind == "heatmap" else 0.016)
    )
    right_pad = 0.016 if chart_kind != "horizontal" else 0.022
    if spec.show_direct_labels and chart_kind in ("line", "area"):
        right_pad = 0.038

    ax = fig.add_axes([
        cx + left_pad,
        cy + bottom_reserve,
        cw - left_pad - right_pad,
        ch - top_reserve - bottom_reserve,
    ])
    ax.set_zorder(2.0)
    return ax


# ---------------------------------------------------------------------------
# Individual Reference Chart Renderers (All 9 Master Charts)
# ---------------------------------------------------------------------------
def _plot_vertical_bar(fig: plt.Figure, box: tuple, spec: DirectionSpec) -> None:
    ax = _draw_card(
        fig, box, "Vertical bar", "Monthly active users (k)", spec, kpi_text="+128% vs Jan"
    )
    _setup_axes_chrome(ax, spec)
    xs = np.arange(len(MONTHS))
    ax.set_xlim(-0.55, len(MONTHS) - 0.45)
    ax.set_ylim(0, 108)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xticks(xs)
    ax.set_xticklabels(MONTHS)
    ax.axhline(0, color=spec.baseline_color, linewidth=spec.baseline_lw, zorder=2.5)

    w = spec.bar_width_v
    peak_idx = int(np.argmax(VALS_A))
    for i, val in enumerate(VALS_A):
        col = spec.palette[0]
        if spec.slug == "direction_3_modern_analytics" and i != peak_idx:
            col = "#847BF8"
        _rounded_rect_patch(
            ax,
            fig,
            xs[i] - w / 2,
            0.0,
            w,
            val,
            tl_px=spec.bar_radius_px,
            tr_px=spec.bar_radius_px,
            facecolor=col,
            zorder=3.0,
        )
    if spec.show_direct_labels:
        ax.text(
            xs[peak_idx],
            VALS_A[peak_idx] + 3.2,
            f"{int(VALS_A[peak_idx])}",
            ha="center",
            va="bottom",
            fontfamily=spec.body_font,
            fontweight="bold",
            fontsize=8.2,
            color=spec.text_primary,
        )


def _plot_horizontal_bar(fig: plt.Figure, box: tuple, spec: DirectionSpec) -> None:
    ax = _draw_card(
        fig,
        box,
        "Horizontal bar",
        "Net retention index by segment",
        spec,
        kpi_text="94 top",
        chart_kind="horizontal",
    )
    _setup_axes_chrome(ax, spec, horizontal_grid=False, vertical_grid=True)
    y_pos = np.arange(len(H_LABELS))[::-1]
    ax.set_ylim(-0.55, len(H_LABELS) - 0.45)
    ax.set_xlim(0, 108 if not spec.show_direct_labels else 114)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_yticks(y_pos)
    ax.set_yticklabels(H_LABELS)
    ax.axvline(0, color=spec.baseline_color, linewidth=spec.baseline_lw, zorder=2.5)

    h = spec.bar_height_h
    for i, val in enumerate(H_VALS):
        col = spec.palette[0] if i == 0 or not spec.show_kpi_badges else "#847BF8"
        _rounded_rect_patch(
            ax,
            fig,
            0.0,
            y_pos[i] - h / 2,
            val,
            h,
            tr_px=spec.bar_radius_px,
            br_px=spec.bar_radius_px,
            facecolor=col,
            zorder=3.0,
        )
        if spec.show_direct_labels:
            ax.text(
                val + 2.5,
                y_pos[i],
                f"{int(val)}",
                ha="left",
                va="center",
                fontfamily=spec.body_font,
                fontsize=8.0,
                color=spec.text_secondary,
            )


def _plot_line(fig: plt.Figure, box: tuple, spec: DirectionSpec) -> None:
    legend = [("Series A", spec.palette[0]), ("Series B", spec.palette[1])]
    ax = _draw_card(
        fig,
        box,
        "Line",
        "Conversion trajectory (%)",
        spec,
        kpi_text="96% peak",
        legend_items=None if spec.show_direct_labels else legend,
        chart_kind="line",
    )
    _setup_axes_chrome(ax, spec)
    xs = np.arange(len(MONTHS))
    ax.set_xlim(-0.35, len(MONTHS) - 0.65)
    ax.set_ylim(0, 108)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xticks(xs)
    ax.set_xticklabels(MONTHS)
    ax.axhline(0, color=spec.baseline_color, linewidth=spec.baseline_lw, zorder=2.0)

    ax.plot(
        xs,
        VALS_A,
        color=spec.palette[0],
        linewidth=spec.line_lw,
        marker="o",
        markersize=5.8,
        markerfacecolor=spec.palette[0],
        markeredgecolor=spec.card_bg,
        markeredgewidth=1.6,
        zorder=4.0,
    )
    ax.plot(
        xs,
        VALS_B,
        color=spec.palette[1],
        linewidth=spec.line_lw * 0.9,
        marker="o",
        markersize=5.0,
        markerfacecolor=spec.card_bg if spec.slug != "direction_2_premium_editorial" else spec.palette[1],
        markeredgecolor=spec.palette[1] if spec.slug != "direction_2_premium_editorial" else spec.card_bg,
        markeredgewidth=1.7,
        zorder=3.5,
    )
    if spec.show_direct_labels:
        ax.text(xs[-1] + 0.16, VALS_A[-1], "Series A", va="center", ha="left", fontfamily=spec.body_font, fontweight="bold", fontsize=8.0, color=spec.palette[0])
        ax.text(xs[-1] + 0.16, VALS_B[-1], "Series B", va="center", ha="left", fontfamily=spec.body_font, fontweight="bold", fontsize=8.0, color=spec.palette[1])


def _plot_area(fig: plt.Figure, box: tuple, spec: DirectionSpec) -> None:
    legend = [("Series A", spec.palette[0]), ("Series B", spec.palette[1])]
    ax = _draw_card(
        fig,
        box,
        "Area",
        "Cumulative throughput (GB/s)",
        spec,
        kpi_text="96 GB/s",
        legend_items=None if spec.show_direct_labels else legend,
        chart_kind="area",
    )
    _setup_axes_chrome(ax, spec)
    xs = np.arange(len(MONTHS))
    ax.set_xlim(-0.25, len(MONTHS) - 0.75)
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
        linewidth=spec.line_lw,
        marker="o",
        markersize=5.6,
        markerfacecolor=spec.palette[0],
        markeredgecolor=spec.card_bg,
        markeredgewidth=1.6,
        zorder=4.0,
    )
    ax.plot(
        xs,
        VALS_B,
        color=spec.palette[1],
        linewidth=spec.line_lw * 0.9,
        zorder=3.6,
    )
    if spec.show_direct_labels:
        ax.text(xs[-1] + 0.14, VALS_A[-1], "Series A", va="center", ha="left", fontfamily=spec.body_font, fontweight="bold", fontsize=8.0, color=spec.palette[0])
        ax.text(xs[-1] + 0.14, VALS_B[-1], "Series B", va="center", ha="left", fontfamily=spec.body_font, fontweight="bold", fontsize=8.0, color=spec.palette[1])


def _plot_donut(fig: plt.Figure, box: tuple, spec: DirectionSpec) -> None:
    legend = [
        (f"{lbl} · {val}%", spec.palette[i])
        for i, (lbl, val) in enumerate(zip(DONUT_LABELS, DONUT_VALS))
    ]
    ax = _draw_card(
        fig,
        box,
        "Donut",
        "ARR composition by tier",
        spec,
        kpi_text="42% lead",
        legend_items=legend,
        chart_kind="donut",
    )
    ax.set_aspect("equal")
    ax.axis("off")

    wedges, _ = ax.pie(
        DONUT_VALS,
        colors=list(spec.palette[:3]),
        startangle=90,
        counterclock=False,
        radius=1.08,
        wedgeprops={
            "width": spec.donut_ring_width * 1.08,
            "edgecolor": spec.card_bg,
            "linewidth": 2.6,
        },
    )
    for w in wedges:
        w.set_zorder(3)

    ax.text(
        0,
        0.05,
        "100%",
        ha="center",
        va="center",
        fontfamily=spec.title_font,
        fontweight=spec.title_weight,
        fontsize=15.5,
        color=spec.text_primary,
    )
    ax.text(
        0,
        -0.17,
        "Total mix",
        ha="center",
        va="center",
        fontfamily=spec.body_font,
        fontsize=8.0,
        color=spec.text_muted,
    )


def _plot_scatter(fig: plt.Figure, box: tuple, spec: DirectionSpec) -> None:
    legend = [("Cohort A", spec.palette[0]), ("Cohort B", spec.palette[1])]
    ax = _draw_card(
        fig,
        box,
        "Scatter",
        "Engagement vs. retention score",
        spec,
        kpi_text="r = 0.94",
        legend_items=legend,
    )
    _setup_axes_chrome(ax, spec, horizontal_grid=True, vertical_grid=False)
    ax.set_xlim(0, 104)
    ax.set_ylim(0, 108)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.axhline(0, color=spec.baseline_color, linewidth=spec.baseline_lw, zorder=2.0)

    ax.scatter(
        SCATTER_X,
        SCATTER_YA,
        s=58,
        color=spec.palette[0],
        edgecolors=spec.card_bg,
        linewidths=1.4,
        alpha=0.94,
        zorder=4.0,
    )
    ax.scatter(
        SCATTER_X,
        SCATTER_YB,
        s=54,
        color=spec.palette[1],
        edgecolors=spec.card_bg,
        linewidths=1.4,
        alpha=0.94,
        zorder=3.8,
    )


def _plot_heatmap(fig: plt.Figure, box: tuple, spec: DirectionSpec) -> None:
    ax = _draw_card(
        fig,
        box,
        "Heatmap",
        "Weekly cohort intensity",
        spec,
        kpi_text="94 peak",
        chart_kind="heatmap",
    )
    _setup_axes_chrome(ax, spec, horizontal_grid=False, vertical_grid=False)

    nrows, ncols = HEAT_DATA.shape
    ax.set_xlim(-0.08, ncols + 0.08)
    ax.set_ylim(-0.62, nrows + 0.05)

    # Top day labels (Mon..Sun) cleanly positioned above top row
    ax.xaxis.tick_top()
    ax.set_xticks(np.arange(ncols) + 0.5)
    ax.set_xticklabels(HEAT_DAYS)
    ax.set_yticks(np.arange(nrows) + 0.5)
    ax.set_yticklabels(HEAT_WEEKS[::-1])
    ax.tick_params(axis="x", pad=5)

    vmin, vmax = HEAT_DATA.min(), HEAT_DATA.max()
    stops = spec.heat_stops
    gutter = 0.09
    cell_w = 1.0 - gutter
    cell_h = 1.0 - gutter

    for r in range(nrows):
        y_cell = (nrows - 1 - r) + gutter / 2
        for c in range(ncols):
            val = HEAT_DATA[r, c]
            norm = (val - vmin) / max(vmax - vmin, 1e-9)
            stop_idx = min(int(norm * len(stops)), len(stops) - 1)
            _rounded_rect_patch(
                ax,
                fig,
                c + gutter / 2,
                y_cell,
                cell_w,
                cell_h,
                tl_px=spec.heat_radius_px,
                tr_px=spec.heat_radius_px,
                br_px=spec.heat_radius_px,
                bl_px=spec.heat_radius_px,
                facecolor=stops[stop_idx],
                zorder=3.0,
            )

    # Crisp horizontal 5-pill Low -> High legend tucked inside bottom margin
    y_leg = -0.48

    pill_w = 0.36
    pill_h = 0.24
    start_x = (ncols - (len(stops) * pill_w + (len(stops) - 1) * 0.08)) / 2.0
    ax.text(
        start_x - 0.16,
        y_leg + pill_h / 2,
        "Low",
        ha="right",
        va="center",
        fontfamily=spec.body_font,
        fontsize=spec.tick_size - 0.5,
        color=spec.text_muted,
    )
    for k_idx, col in enumerate(stops):
        _rounded_rect_patch(
            ax,
            fig,
            start_x + k_idx * (pill_w + 0.08),
            y_leg,
            pill_w,
            pill_h,
            tl_px=2.5,
            tr_px=2.5,
            br_px=2.5,
            bl_px=2.5,
            facecolor=col,
            zorder=3.0,
        )
    ax.text(
        start_x + len(stops) * (pill_w + 0.08) + 0.08,
        y_leg + pill_h / 2,
        "High",
        ha="left",
        va="center",
        fontfamily=spec.body_font,
        fontsize=spec.tick_size - 0.5,
        color=spec.text_muted,
    )


def _plot_grouped_bar(fig: plt.Figure, box: tuple, spec: DirectionSpec) -> None:
    legend = [("Pipeline", spec.palette[0]), ("Closed-won", spec.palette[1])]
    ax = _draw_card(
        fig,
        box,
        "Grouped bar",
        "Pipeline vs. closed-won ($k)",
        spec,
        kpi_text="67% win",
        legend_items=legend,
    )
    _setup_axes_chrome(ax, spec)
    xs = np.arange(len(MONTHS))
    ax.set_xlim(-0.55, len(MONTHS) - 0.45)
    ax.set_ylim(0, 108)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xticks(xs)
    ax.set_xticklabels(MONTHS)
    ax.axhline(0, color=spec.baseline_color, linewidth=spec.baseline_lw, zorder=2.5)

    w = spec.bar_width_g
    gap = 0.03
    for i in range(len(MONTHS)):
        _rounded_rect_patch(
            ax,
            fig,
            xs[i] - w - gap / 2,
            0.0,
            w,
            VALS_A[i],
            tl_px=spec.bar_radius_px,
            tr_px=spec.bar_radius_px,
            facecolor=spec.palette[0],
            zorder=3.0,
        )
        _rounded_rect_patch(
            ax,
            fig,
            xs[i] + gap / 2,
            0.0,
            w,
            VALS_B[i],
            tl_px=spec.bar_radius_px,
            tr_px=spec.bar_radius_px,
            facecolor=spec.palette[1],
            zorder=3.0,
        )


def _plot_stacked_bar(fig: plt.Figure, box: tuple, spec: DirectionSpec) -> None:
    legend = [
        ("Core", spec.palette[0]),
        ("Add-on", spec.palette[1]),
        ("Services", spec.palette[2]),
    ]
    ax = _draw_card(
        fig,
        box,
        "Stacked bar",
        "Total bookings mix ($k)",
        spec,
        kpi_text="$96k Jun",
        legend_items=legend,
    )
    _setup_axes_chrome(ax, spec)
    xs = np.arange(len(MONTHS))
    ax.set_xlim(-0.55, len(MONTHS) - 0.45)
    ax.set_ylim(0, 108)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xticks(xs)
    ax.set_xticklabels(MONTHS)
    ax.axhline(0, color=spec.baseline_color, linewidth=spec.baseline_lw, zorder=2.5)

    w = spec.bar_width_s
    sep = 0.9  # Crisp inter-segment breathing gap in data units (~1.5px)
    for i in range(len(MONTHS)):
        h1, h2, h3 = STACK_1[i], STACK_2[i], STACK_3[i]
        # Bottom segment: flat bottom on y=0
        _rounded_rect_patch(
            ax,
            fig,
            xs[i] - w / 2,
            0.0,
            w,
            h1 - sep * 0.5,
            facecolor=spec.palette[0],
            zorder=3.0,
        )
        # Middle segment: square clean stack
        _rounded_rect_patch(
            ax,
            fig,
            xs[i] - w / 2,
            h1 + sep * 0.5,
            w,
            h2 - sep,
            facecolor=spec.palette[1],
            zorder=3.0,
        )
        # Top cap: rounded top corners
        _rounded_rect_patch(
            ax,
            fig,
            xs[i] - w / 2,
            h1 + h2 + sep * 0.5,
            w,
            h3 - sep * 0.5,
            tl_px=spec.bar_radius_px,
            tr_px=spec.bar_radius_px,
            facecolor=spec.palette[2],
            zorder=3.0,
        )


# ---------------------------------------------------------------------------
# Gallery Assembly
# ---------------------------------------------------------------------------
def render_direction(spec: DirectionSpec) -> Path:
    """Render all 9 master charts into a crisp 3x3 exploration gallery."""
    fig = plt.figure(figsize=(17.5, 13.8), dpi=200, facecolor=spec.canvas_bg)

    # Top gallery header strip
    fig.text(
        0.028,
        0.968,
        spec.name,
        ha="left",
        va="top",
        fontfamily=spec.title_font,
        fontweight=spec.title_weight,
        fontsize=18.0,
        color=spec.text_primary,
    )
    fig.text(
        0.028,
        0.941,
        spec.tagline,
        ha="left",
        va="top",
        fontfamily=spec.body_font,
        fontstyle="italic" if spec.subtitle_italic else "normal",
        fontsize=10.0,
        color=spec.text_secondary,
    )

    # Color swatches indicator in top-right of banner
    swatch_x0 = 0.875
    for idx, hex_col in enumerate(spec.palette):
        swatch = FancyBboxPatch(
            (swatch_x0 + idx * 0.024, 0.946),
            0.017,
            0.019,
            boxstyle="round,pad=0,rounding_size=0.004",
            transform=fig.transFigure,
            facecolor=hex_col,
            edgecolor=spec.card_border,
            linewidth=0.6,
            zorder=3.0,
        )
        fig.patches.append(swatch)

    # Compute uniform 3x3 card coordinates
    margin_x = 0.028
    margin_bottom = 0.028
    top_area = 0.916
    gap_x = 0.018
    gap_y = 0.024
    cw = (1.0 - 2 * margin_x - 2 * gap_x) / 3.0
    ch = (top_area - margin_bottom - 2 * gap_y) / 3.0

    def _box(row: int, col: int) -> tuple[float, float, float, float]:
        cx = margin_x + col * (cw + gap_x)
        cy = top_area - (row + 1) * ch - row * gap_y
        return (cx, cy, cw, ch)

    _plot_vertical_bar(fig, _box(0, 0), spec)
    _plot_horizontal_bar(fig, _box(0, 1), spec)
    _plot_line(fig, _box(0, 2), spec)

    _plot_area(fig, _box(1, 0), spec)
    _plot_donut(fig, _box(1, 1), spec)
    _plot_scatter(fig, _box(1, 2), spec)

    _plot_heatmap(fig, _box(2, 0), spec)
    _plot_grouped_bar(fig, _box(2, 1), spec)
    _plot_stacked_bar(fig, _box(2, 2), spec)

    out_path = OUT_DIR / f"{spec.slug}.png"
    fig.savefig(out_path, dpi=200, facecolor=spec.canvas_bg)
    plt.close(fig)
    return out_path


def main() -> None:
    for spec in DIRECTIONS:
        path = render_direction(spec)
        print(f"Rendered {spec.name} -> {path}")


if __name__ == "__main__":
    main()
