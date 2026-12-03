"""Matplotlib ecosystem adapter (Matplotlib, Seaborn, Pandas, NetworkX, GeoPandas, Yellowbrick, Missingno)."""

from __future__ import annotations

import math
import sys
import weakref
from pathlib import Path
from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.design.palette import (
    hex_to_rgba,
    is_default_library_color,
    remap_default_library_color,
    resolve_area_fill_spec,
    rgba_to_hex,
    series_color,
)
from satyart.design.tokens import SatyArtTokens, StyleName, resolve_style_tokens
from satyart.design.typography import resolve_installed_matplotlib_font
from satyart.exceptions import (
    EmptyChartError,
    ExportError,
    MissingExportDependencyError,
    NoActiveChartError,
    UnsupportedFormatError,
)
from satyart.styling import has_mro_prefix

_DEFAULT_CMAPS = frozenset(
    {
        "viridis",
        "plasma",
        "inferno",
        "magma",
        "cividis",
        "rocket",
        "mako",
        "Blues",
        "Purples",
        "Greens",
        "Oranges",
        "Reds",
        "Greys",
        "YlGnBu",
        "YlOrRd",
        "OrRd",
        "PuBu",
        "BuPu",
        "GnBu",
        "crest",
        "flare",
        "turbo",
        "jet",
        "hot",
        "satyart_normal",
        "satyart_premium",
        "satyart_purple",
    }
)

_DIVERGING_CMAPS = frozenset(
    {
        "coolwarm",
        "RdBu",
        "RdBu_r",
        "bwr",
        "seismic",
        "vlag",
        "icefire",
        "PiYG",
        "PRGn",
        "BrBG",
        "PuOr",
        "RdGy",
        "RdYlBu",
        "RdYlGn",
        "Spectral",
        "satyart_normal_diverging",
        "satyart_premium_diverging",
        "satyart_diverging",
    }
)

# NetworkX default node color is '#1f78b4'
_EXTRA_DEFAULT_HEX = frozenset({"#1F78B4"})


def _is_sequence_of_axes(target: Any) -> bool:
    """Return True if ``target`` is a list/tuple/ndarray containing Matplotlib Axes."""
    if isinstance(target, (list, tuple)):
        return bool(target) and all(
            has_mro_prefix(item, "matplotlib.axes") or _is_sequence_of_axes(item)
            for item in target
        )
    if has_mro_prefix(target, "numpy"):
        try:
            flat = list(target.flat)
        except Exception:
            return False
        return bool(flat) and all(has_mro_prefix(item, "matplotlib.axes") for item in flat)
    return False


def _flatten_axes(target: Any) -> list[Any]:
    """Flatten nested sequences/ndarrays of Matplotlib Axes."""
    if has_mro_prefix(target, "matplotlib.axes"):
        return [target]
    if isinstance(target, (list, tuple)):
        out: list[Any] = []
        for item in target:
            out.extend(_flatten_axes(item))
        return out
    if has_mro_prefix(target, "numpy"):
        return list(target.flat)
    return []


def _color_to_hex(color: Any) -> str | None:
    """Safely convert any Matplotlib color spec to uppercase ``#RRGGBB``."""
    try:
        import matplotlib.colors as mcolors

        rgba = mcolors.to_rgba(color)
        return rgba_to_hex(rgba)
    except Exception:
        return None


def _legend_handles(legend: Any) -> list[Any]:
    """Return legend proxy handles across Matplotlib versions."""
    handles = getattr(legend, "legend_handles", None)
    if handles is None:
        handles = getattr(legend, "legendHandles", [])
    return list(handles or [])


def _active_mpl_cycle_hexes() -> list[str]:
    """Return normalized hex colors from Matplotlib's active ``axes.prop_cycle``."""
    try:
        import matplotlib as mpl

        cycle = mpl.rcParams.get("axes.prop_cycle")
        if cycle is not None:
            cols = cycle.by_key().get("color", [])
            out: list[str] = []
            for c in cols:
                hx = _color_to_hex(c)
                if hx:
                    out.append(hx)
            return out
    except Exception:
        pass
    return []


def _is_default_or_unassigned(color: Any) -> bool:
    """Return True if ``color`` is a known default cycle / SatyArt style color."""
    if color is None:
        return True
    hx = _color_to_hex(color)
    if hx is None:
        return True
    return (
        is_default_library_color(hx)
        or hx in _EXTRA_DEFAULT_HEX
        or hx in _active_mpl_cycle_hexes()
    )


def _remap_color(
    color: Any,
    offset: int = 0,
    fallback_idx: int = 0,
    style: str = "normal",
) -> str:
    """Remap a default library cycle or previous SatyArt style color to ``style``."""
    hx = _color_to_hex(color)
    if hx is not None:
        mapped = remap_default_library_color(hx, offset=offset, style=style)
        if mapped is not None:
            return mapped
        active = _active_mpl_cycle_hexes()
        if hx in active:
            return series_color(active.index(hx) + offset, style=style)
    return series_color(offset + fallback_idx, style=style)


_CLIP_CLASS_CACHE: type[Any] | None = None


def _get_directional_rounded_clip_cls() -> type[Any]:
    """Lazily construct and cache one Patch subclass using weak references."""
    global _CLIP_CLASS_CACHE
    if _CLIP_CLASS_CACHE is not None:
        return _CLIP_CLASS_CACHE

    import matplotlib.patches as mpatches
    from matplotlib.path import Path
    from matplotlib.transforms import IdentityTransform

    class _DirectionalRoundedClip(mpatches.Patch):
        def __init__(self, rect: Any, ax: Any, radius_pt: float, orientation: str) -> None:
            super().__init__()
            self._rect_ref = weakref.ref(rect)
            self._ax_ref = weakref.ref(ax)
            self._radius_pt = radius_pt
            self._orientation = orientation
            self.set_transform(IdentityTransform())

        def get_path(self) -> Path:
            rect = self._rect_ref()
            ax = self._ax_ref()
            if rect is None or ax is None:
                return Path([[0.0, 0.0], [0.0, 0.0]], closed=True)
            bbox = rect.get_bbox()
            pts = ax.transData.transform([[bbox.x0, bbox.y0], [bbox.x1, bbox.y1]])
            x0, y0 = float(pts[0][0]), float(pts[0][1])
            x1, y1 = float(pts[1][0]), float(pts[1][1])
            if not (
                math.isfinite(x0)
                and math.isfinite(y0)
                and math.isfinite(x1)
                and math.isfinite(y1)
            ):
                return Path([[0.0, 0.0], [0.0, 0.0]], closed=True)
            if x1 < x0:
                x0, x1 = x1, x0
            if y1 < y0:
                y0, y1 = y1, y0

            ax_bb = ax.bbox
            if ax.get_yscale() == "log" and y0 < ax_bb.y0:
                y0 = float(ax_bb.y0)
            if ax.get_xscale() == "log" and x0 < ax_bb.x0:
                x0 = float(ax_bb.x0)

            dpi = ax.figure.dpi if ax.figure else 72.0
            r_raw = self._radius_pt * dpi / 72.0
            r = min(r_raw, (x1 - x0) * 0.48, (y1 - y0) * 0.48)
            if r <= 0.4:
                return Path(
                    [[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]],
                    closed=True,
                )

            if self._orientation == "horizontal":
                neg = rect.get_width() < 0
                r_tl = r if neg else 0.0
                r_bl = r if neg else 0.0
                r_tr = 0.0 if neg else r
                r_br = 0.0 if neg else r
            else:
                neg = rect.get_height() < 0
                r_tl = 0.0 if neg else r
                r_tr = 0.0 if neg else r
                r_bl = r if neg else 0.0
                r_br = r if neg else 0.0

            k = 0.5522847498
            verts: list[tuple[float, float]] = [(x0 + r_bl, y0)]
            codes: list[int] = [Path.MOVETO]

            verts.append((x1 - r_br, y0))
            codes.append(Path.LINETO)
            if r_br > 0:
                verts.extend([(x1 - r_br * (1 - k), y0), (x1, y0 + r_br * (1 - k)), (x1, y0 + r_br)])
                codes.extend([Path.CURVE4, Path.CURVE4, Path.CURVE4])

            verts.append((x1, y1 - r_tr))
            codes.append(Path.LINETO)
            if r_tr > 0:
                verts.extend([(x1, y1 - r_tr * (1 - k)), (x1 - r_tr * (1 - k), y1), (x1 - r_tr, y1)])
                codes.extend([Path.CURVE4, Path.CURVE4, Path.CURVE4])

            verts.append((x0 + r_tl, y1))
            codes.append(Path.LINETO)
            if r_tl > 0:
                verts.extend([(x0 + r_tl * (1 - k), y1), (x0, y1 - r_tl * (1 - k)), (x0, y1 - r_tl)])
                codes.extend([Path.CURVE4, Path.CURVE4, Path.CURVE4])

            verts.append((x0, y0 + r_bl))
            codes.append(Path.LINETO)
            if r_bl > 0:
                verts.extend([(x0, y0 + r_bl * (1 - k)), (x0 + r_bl * (1 - k), y0), (x0 + r_bl, y0)])
                codes.extend([Path.CURVE4, Path.CURVE4, Path.CURVE4])

            verts.append((x0 + r_bl, y0))
            codes.append(Path.CLOSEPOLY)
            return Path(verts, codes)

    _CLIP_CLASS_CACHE = _DirectionalRoundedClip
    return _CLIP_CLASS_CACHE


def _build_rounded_clip(
    rect: Any,
    ax: Any,
    radius_pt: float,
    orientation: str = "vertical",
) -> Any:
    """Create a dynamic display-space clip Patch rounding only outer bar ends."""
    cls = _get_directional_rounded_clip_cls()
    return cls(rect=rect, ax=ax, radius_pt=radius_pt, orientation=orientation)


def _detect_bounded_scale(ax: Any, rects: list[Any]) -> float | None:
    """Return upper scale bound (100.0 or 1.0) only when data clearly represents a bounded scale.

    Never assumes arbitrary bar values belong to a 0-100 range.
    """
    if not rects or ax.get_xscale() == "log":
        return None
    if any(abs(r.get_x()) > 1e-9 or r.get_width() < 0 for r in rects):
        return None

    widths = [float(r.get_width()) for r in rects]
    max_w = max(widths)
    x0, x1 = ax.get_xlim()
    if x0 < -1e-6:
        return None

    context = " ".join(
        [ax.get_title() or "", ax.xaxis.label.get_text() or ""]
    ).lower()
    bounded_keywords = ("%", "percent", "0–100", "0-100", "index", "score", "rate", "share", "retention")

    if max_w <= 100.0 and 99.5 <= x1 <= 115.0:
        ticks = [float(t) for t in ax.get_xticks() if 0 <= t <= 105]
        if (ticks and max(ticks) == 100.0 and min(ticks) == 0.0) or any(k in context for k in bounded_keywords):
            return 100.0

    if max_w <= 1.0 and 0.99 <= x1 <= 1.15:
        if any(k in context for k in ("%", "proportion", "ratio", "share", "rate", "score", "0-1", "0–1")):
            return 1.0

    return None


def _is_closed_pyplot_figure(fig: Any) -> bool:
    """Return True if ``fig`` was registered with pyplot and subsequently closed."""
    pyplot = sys.modules.get("matplotlib.pyplot")
    if pyplot is None:
        return False
    if hasattr(fig, "number"):
        try:
            num = fig.number
        except Exception:
            return False
        if isinstance(num, int):
            return not bool(pyplot.fignum_exists(num))
    return False


class MatplotlibAdapter(BackendAdapter):
    """Adapter for Matplotlib and Matplotlib-backed visualization ecosystems."""

    name = "matplotlib"
    export_formats = ("png", "jpg", "jpeg", "svg", "pdf", "webp")

    def can_handle(self, target: Any) -> bool:
        if has_mro_prefix(target, "matplotlib.figure"):
            return True
        if has_mro_prefix(target, "matplotlib.axes"):
            return True
        if has_mro_prefix(target, "seaborn.axisgrid"):
            return True
        if has_mro_prefix(target, "yellowbrick"):
            return hasattr(target, "fig") or hasattr(target, "ax")
        if _is_sequence_of_axes(target):
            return True
        return False

    def _resolve_figure(self, target: Any, *, action: str = "beautify") -> tuple[Any, list[Any]]:
        fig = None
        axes: list[Any] = []

        if has_mro_prefix(target, "matplotlib.figure"):
            fig = target
            axes = list(fig.get_axes())
            if not axes:
                raise EmptyChartError(
                    f"Cannot {action} an empty Matplotlib figure with no axes."
                )
        elif has_mro_prefix(target, "matplotlib.axes"):
            axes = [target]
            fig = target.figure
        elif has_mro_prefix(target, "seaborn.axisgrid"):
            fig = getattr(target, "figure", None) or getattr(target, "fig", None)
            if fig is None:
                raise EmptyChartError("Seaborn grid has no underlying Matplotlib figure.")
            axes = list(fig.get_axes())
        elif has_mro_prefix(target, "yellowbrick"):
            fig = getattr(target, "fig", None)
            ax = getattr(target, "ax", None)
            if fig is None and ax is not None:
                fig = ax.figure
            if fig is None:
                raise EmptyChartError("Yellowbrick visualizer has no Matplotlib figure.")
            axes = list(fig.get_axes())
        elif _is_sequence_of_axes(target):
            axes = _flatten_axes(target)
            if not axes:
                raise EmptyChartError("Provided axes collection is empty.")
            fig = axes[0].figure

        if fig is None:
            raise EmptyChartError(f"No Matplotlib figure resolved for {action}.")
        return fig, axes

    def export(
        self,
        target: Any,
        stage_path: Path,
        fmt: str,
        *,
        dpi: int = 300,
        transparent: bool = False,
        _allow_closed: bool = False,
    ) -> None:
        fig, _axes = self._resolve_figure(target, action="export")
        if not _allow_closed and _is_closed_pyplot_figure(fig):
            raise NoActiveChartError(
                "The Matplotlib figure has already been closed and cannot be exported."
            )

        if fmt in ("jpg", "jpeg", "webp"):
            try:
                from PIL import Image  # noqa: F401
            except ImportError as exc:
                raise MissingExportDependencyError(
                    f"Exporting to '.{fmt}' requires optional `pillow`. "
                    "Install via: pip install pillow"
                ) from exc

        supported = {k.lower() for k in fig.canvas.get_supported_filetypes()}
        if fmt not in supported:
            raise UnsupportedFormatError(
                f"Active Matplotlib canvas backend does not support exporting '.{fmt}'."
            )

        import matplotlib as mpl

        fc = fig.get_facecolor()
        if transparent:
            facecolor: Any = "none"
        elif fmt in ("jpg", "jpeg"):
            try:
                r, g, b, _ = mpl.colors.to_rgba(fc)
                facecolor = (r, g, b, 1.0)
            except Exception:
                facecolor = "#FFFFFF"
        else:
            facecolor = fc

        try:
            ctx = (
                mpl.rc_context({"svg.fonttype": "path", "pdf.fonttype": 42})
                if fmt in ("svg", "pdf")
                else None
            )
            if ctx is not None:
                with ctx:
                    fig.savefig(
                        stage_path,
                        format=fmt,
                        dpi=dpi,
                        transparent=transparent,
                        facecolor=facecolor,
                        edgecolor="none",
                        bbox_inches="tight",
                        pad_inches=0.14,
                    )
            else:
                fig.savefig(
                    stage_path,
                    format=fmt,
                    dpi=dpi,
                    transparent=transparent,
                    facecolor=facecolor,
                    edgecolor="none",
                    bbox_inches="tight",
                    pad_inches=0.14,
                )
        except Exception as exc:
            raise ExportError(f"Matplotlib export to '.{fmt}' failed: {exc}") from exc

    def beautify(self, target: Any, style: StyleName = "normal") -> Any:
        tokens = resolve_style_tokens(style)
        fig, axes = self._resolve_figure(target, action="beautify")

        # Idempotency check: skip axes already formatted in this exact style
        axes_to_style = [
            ax for ax in axes if getattr(ax, "_satyart_style", None) != tokens.name
        ]
        if not axes_to_style and getattr(fig, "_satyart_style", None) == tokens.name:
            return target

        title_fonts = resolve_installed_matplotlib_font(style=tokens.name, role="title")
        body_fonts = resolve_installed_matplotlib_font(style=tokens.name, role="body")

        self._style_figure(fig, tokens, title_fonts, body_fonts)

        bbox_series_counter: dict[tuple[float, float, float, float], int] = {}
        colorbar_axes = self._find_colorbar_axes(axes)

        for ax in axes_to_style:
            if getattr(ax, "_satyart_style", None) is not None:
                self._cleanup_added_artists(ax)

            if ax in colorbar_axes:
                self._style_colorbar_axis(ax, tokens, body_fonts)
                setattr(ax, "_satyart_style", tokens.name)
                setattr(ax, "_satyart_beautified", True)
                continue

            slot_key = tuple(round(v, 4) for v in ax.get_position().bounds)
            series_offset = bbox_series_counter.get(slot_key, 0)
            used = self._style_axes(
                ax,
                tokens=tokens,
                title_fonts=title_fonts,
                body_fonts=body_fonts,
                series_offset=series_offset,
                colorbar_axes=colorbar_axes,
            )
            bbox_series_counter[slot_key] = series_offset + max(used, 1)
            setattr(ax, "_satyart_style", tokens.name)
            setattr(ax, "_satyart_beautified", True)

        all_axes = list(fig.get_axes())
        if getattr(fig, "_satyart_style", None) != tokens.name:
            self._finalize_layout(fig, all_axes, colorbar_axes=colorbar_axes)
        setattr(fig, "_satyart_style", tokens.name)
        setattr(fig, "_satyart_beautified", True)
        return target

    def _cleanup_added_artists(self, ax: Any) -> None:
        """Remove helper annotations/lines/tracks added by an earlier SatyArt pass."""
        for coll in (ax.texts, ax.lines, ax.patches):
            for artist in list(coll):
                if getattr(artist, "_satyart_added", False):
                    try:
                        artist.remove()
                    except Exception:
                        pass

    def _find_colorbar_axes(self, axes: list[Any]) -> set[Any]:
        """Identify auxiliary axes belonging to colorbars."""
        cb_axes: set[Any] = set()
        for ax in axes:
            for mappable in list(ax.collections) + list(ax.images):
                cb = getattr(mappable, "colorbar", None)
                if cb is not None and getattr(cb, "ax", None) is not None:
                    cb_axes.add(cb.ax)
            if ax.get_label() == "<colorbar>":
                cb_axes.add(ax)
        return cb_axes

    def _style_figure(
        self,
        fig: Any,
        tokens: SatyArtTokens,
        title_fonts: list[str],
        body_fonts: list[str],
    ) -> None:
        if getattr(fig, "_satyart_style", None) == tokens.name:
            return
        fig.patch.set_facecolor(tokens.figure_bg)
        fig.patch.set_edgecolor("none")

        suptitle = getattr(fig, "_suptitle", None)
        if suptitle is not None and suptitle.get_text():
            suptitle.set_color(tokens.text_primary)
            suptitle.set_fontfamily(title_fonts)
            suptitle.set_fontweight(tokens.title_weight)

        for legend in getattr(fig, "legends", []):
            self._style_legend(legend, tokens=tokens, body_fonts=body_fonts)

    def _style_colorbar_axis(
        self,
        ax: Any,
        tokens: SatyArtTokens,
        body_fonts: list[str],
        colorbar: Any | None = None,
    ) -> None:
        ax.set_facecolor(tokens.surface)
        if colorbar is not None and getattr(colorbar, "outline", None) is not None:
            colorbar.outline.set_visible(False)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(
            axis="both",
            which="both",
            length=0,
            colors=tokens.text_secondary,
            labelsize=max(tokens.tick_size_pt - 0.3, 7.6),
            pad=5,
        )
        for lbl in ax.get_xticklabels() + ax.get_yticklabels():
            lbl.set_fontfamily(body_fonts)
            lbl.set_color(tokens.text_secondary)
        for label_obj in (ax.xaxis.label, ax.yaxis.label):
            if label_obj.get_text():
                label_obj.set_fontfamily(body_fonts)
                label_obj.set_color(tokens.text_secondary)
                label_obj.set_fontsize(tokens.axis_label_size_pt)

    def _style_axes(
        self,
        ax: Any,
        *,
        tokens: SatyArtTokens,
        title_fonts: list[str],
        body_fonts: list[str],
        series_offset: int = 0,
        colorbar_axes: set[Any] | None = None,
    ) -> int:
        ax.set_facecolor(tokens.surface)

        ax_name = getattr(ax, "name", "rectilinear")
        is_polar = ax_name == "polar"
        is_3d = ax_name == "3d"
        is_twin = series_offset > 0

        chart_info = self._inspect_axes_charts(ax)

        # Spines & Editorial Top Rule
        if is_3d:
            self._style_3d_axes(ax, tokens)
        elif is_polar:
            self._style_polar_axes(ax, tokens)
        else:
            for side, spine in ax.spines.items():
                if (
                    side == "top"
                    and tokens.top_accent_rule
                    and ax.axison
                    and not is_twin
                    and not chart_info["has_pie"]
                    and not chart_info["has_donut"]
                    and not chart_info["has_network"]
                ):
                    spine.set_visible(True)
                    spine.set_color(tokens.top_accent_color)
                    spine.set_linewidth(tokens.top_accent_width_pt)
                else:
                    spine.set_visible(False)

        self._style_axes_text(ax, tokens, title_fonts, body_fonts)

        if not is_3d and ax.axison:
            ax.tick_params(
                axis="both",
                which="both",
                length=0,
                colors=tokens.text_secondary,
                labelsize=tokens.tick_size_pt,
                pad=6,
            )
            for lbl in ax.get_xticklabels() + ax.get_yticklabels():
                lbl.set_fontfamily(body_fonts)
                lbl.set_color(tokens.text_secondary)

        if not is_3d and not is_polar:
            self._apply_gridlines_and_baseline(ax, chart_info, tokens=tokens, is_twin=is_twin)

        series_used = 0
        if chart_info["has_donut"] or chart_info["has_pie"]:
            series_used += self._style_pies_and_donuts(ax, tokens, title_fonts, body_fonts)

        if chart_info["has_bars"]:
            series_used += self._style_bars(
                ax, chart_info, tokens, series_offset + series_used, body_fonts
            )

        if chart_info["has_heatmap"] or chart_info["colormapped_polys"] or chart_info["contour_sets"]:
            series_used += self._style_heatmaps(
                ax,
                tokens,
                body_fonts,
                colorbar_axes=colorbar_axes,
            )

        if chart_info["has_network"]:
            series_used += self._style_network(ax, tokens, title_fonts)

        if chart_info["has_lines"]:
            series_used += self._style_lines(
                ax, chart_info, tokens, series_offset + series_used, body_fonts
            )

        if chart_info["errorbar_containers"] or chart_info["stem_containers"]:
            self._style_stems_and_errorbars(ax, chart_info, tokens, series_offset)

        if chart_info["line_colls"] and not chart_info["has_network"]:
            self._style_line_collections(ax, chart_info, tokens, series_offset)

        if chart_info["has_areas"]:
            self._style_area_collections(ax, tokens, series_offset)

        if chart_info["polygons"]:
            self._style_polygons(ax, tokens, series_offset)

        if chart_info["has_violins"]:
            series_used += self._style_violins(ax, tokens, series_offset + series_used)

        if chart_info["has_scatter"]:
            series_used += self._style_scatter(ax, tokens, series_offset + series_used)

        if chart_info["has_boxes"]:
            self._style_boxplots(ax, tokens, series_offset)

        if chart_info["has_patches_geo"]:
            self._style_geo_collections(ax, tokens, body_fonts=body_fonts)

        legend = ax.get_legend()
        if legend is not None:
            self._style_legend(
                legend,
                ax=ax,
                tokens=tokens,
                body_fonts=body_fonts,
                series_offset=series_offset,
                is_donut=bool(chart_info["has_donut"]),
            )

        return max(series_used, 1)

    def _inspect_axes_charts(self, ax: Any) -> dict[str, Any]:
        import matplotlib.collections as mcoll
        import matplotlib.container as mcont
        import matplotlib.patches as mpatches

        bar_containers = [c for c in ax.containers if isinstance(c, mcont.BarContainer)]
        errorbar_containers = [c for c in ax.containers if isinstance(c, mcont.ErrorbarContainer)]
        stem_containers = [c for c in ax.containers if isinstance(c, mcont.StemContainer)]
        wedges = [p for p in ax.patches if isinstance(p, mpatches.Wedge)]
        polygons = [p for p in ax.patches if isinstance(p, mpatches.Polygon)]
        path_patches = [p for p in ax.patches if isinstance(p, mpatches.PathPatch)]
        fancy_arrows = [p for p in ax.patches if isinstance(p, mpatches.FancyArrowPatch)]

        quad_meshes = [c for c in ax.collections if isinstance(c, mcoll.QuadMesh)]
        path_colls = [c for c in ax.collections if isinstance(c, mcoll.PathCollection)]
        line_colls = [c for c in ax.collections if isinstance(c, mcoll.LineCollection)]
        all_poly_colls = [c for c in ax.collections if isinstance(c, mcoll.PolyCollection)]
        colormapped_polys = [pc for pc in all_poly_colls if pc.get_array() is not None]
        poly_colls = [pc for pc in all_poly_colls if pc.get_array() is None]
        contour_sets = [c for c in ax.collections if has_mro_prefix(c, "matplotlib.contour")]
        patch_colls = [c for c in ax.collections if isinstance(c, mcoll.PatchCollection)]
        images = list(ax.images)

        is_horizontal_bar = False
        is_stacked_bar = False
        is_grouped_bar = False
        is_histogram = False

        if bar_containers:
            orientations = {getattr(c, "orientation", "vertical") for c in bar_containers}
            is_horizontal_bar = orientations == {"horizontal"}
            if len(bar_containers) > 1:
                has_offset_base = False
                for c in bar_containers:
                    for p in c.patches:
                        base = p.get_x() if is_horizontal_bar else p.get_y()
                        if abs(base) > 1e-9:
                            has_offset_base = True
                            break
                    if has_offset_base:
                        break
                is_stacked_bar = has_offset_base
                is_grouped_bar = not has_offset_base
            elif len(bar_containers) == 1 and not is_horizontal_bar:
                rects = list(bar_containers[0].patches)
                if len(rects) >= 4:
                    touching = sum(
                        1
                        for a, b in zip(rects, rects[1:])
                        if abs((a.get_x() + a.get_width()) - b.get_x()) <= max(1e-6, abs(a.get_width()) * 0.03)
                    )
                    if touching >= len(rects) - 2:
                        is_histogram = True

        has_donut = any(w.width is not None and w.width < w.r * 0.98 for w in wedges)
        has_pie = bool(wedges) and not has_donut
        has_heatmap = bool(quad_meshes) or (bool(images) and not bar_containers and not ax.lines)
        has_network = not ax.axison and bool(path_colls) and (bool(line_colls) or bool(fancy_arrows))

        has_violins = False
        has_areas = False
        if poly_colls:
            is_broken_barh = all(
                paths and all(len(p.vertices) == 5 for p in paths)
                for pc in poly_colls
                for paths in [pc.get_paths()]
            )
            if is_broken_barh and not ax.lines:
                has_areas = True
            elif ax.lines or len(poly_colls) <= 3:
                if len(poly_colls) >= 2 and not ax.lines:
                    extents = []
                    for pc in poly_colls:
                        paths = pc.get_paths()
                        if paths:
                            v = paths[0].vertices
                            extents.append((float(v[:, 0].min()), float(v[:, 0].max())))
                    if len(extents) >= 2:
                        sorted_ext = sorted(extents, key=lambda e: e[0])
                        disjoint = all(
                            a[1] <= b[0] + (a[1] - a[0]) * 0.15
                            for a, b in zip(sorted_ext, sorted_ext[1:])
                        )
                        has_violins = disjoint
                        has_areas = not disjoint
                    else:
                        has_areas = True
                else:
                    has_areas = True
            else:
                has_violins = True

        has_boxes = bool(path_patches) or (
            len(ax.lines) >= 6
            and any(len(l.get_xdata()) == 5 for l in ax.lines)
            and any(len(l.get_xdata()) == 2 for l in ax.lines)
        )

        return {
            "bar_containers": bar_containers,
            "errorbar_containers": errorbar_containers,
            "stem_containers": stem_containers,
            "wedges": wedges,
            "polygons": polygons,
            "quad_meshes": quad_meshes,
            "images": images,
            "path_colls": path_colls,
            "line_colls": line_colls,
            "poly_colls": poly_colls,
            "colormapped_polys": colormapped_polys,
            "contour_sets": contour_sets,
            "patch_colls": patch_colls,
            "path_patches": path_patches,
            "fancy_arrows": fancy_arrows,
            "has_bars": bool(bar_containers),
            "is_horizontal_bar": is_horizontal_bar,
            "is_stacked_bar": is_stacked_bar,
            "is_grouped_bar": is_grouped_bar,
            "is_histogram": is_histogram,
            "has_donut": has_donut,
            "has_pie": has_pie,
            "has_heatmap": has_heatmap,
            "has_network": has_network,
            "has_lines": bool(ax.lines) and not has_boxes,
            "has_areas": has_areas,
            "has_violins": has_violins,
            "has_scatter": bool(path_colls) and not has_network,
            "has_boxes": has_boxes,
            "has_patches_geo": bool(patch_colls),
        }

    def _style_axes_text(
        self,
        ax: Any,
        tokens: SatyArtTokens,
        title_fonts: list[str],
        body_fonts: list[str],
    ) -> None:
        title_y = 1.038 if tokens.top_accent_rule else 1.028
        title_txt = ax.get_title()
        if title_txt:
            ax.title.set_color(tokens.text_primary)
            ax.title.set_fontfamily(title_fonts)
            ax.title.set_fontsize(tokens.title_size_pt)
            ax.title.set_fontweight(tokens.title_weight)
            ax.title.set_ha("left")
            ax.title.set_x(0.0)
            ax.title.set_y(title_y)

        for t_attr in ("_left_title", "_right_title"):
            t_obj = getattr(ax, t_attr, None)
            if t_obj is not None and t_obj.get_text():
                t_obj.set_color(tokens.text_primary if t_attr == "_left_title" else tokens.text_muted)
                t_obj.set_fontfamily(title_fonts if t_attr == "_left_title" else body_fonts)
                t_obj.set_fontsize(tokens.title_size_pt if t_attr == "_left_title" else tokens.subtitle_size_pt)
                t_obj.set_fontweight(tokens.title_weight if t_attr == "_left_title" else "normal")
                if t_attr == "_right_title" and tokens.subtitle_italic:
                    t_obj.set_fontstyle("italic")

        for label_obj in (ax.xaxis.label, ax.yaxis.label):
            if label_obj.get_text():
                label_obj.set_color(tokens.text_secondary)
                label_obj.set_fontfamily(body_fonts)
                label_obj.set_fontsize(tokens.axis_label_size_pt)

        for txt in ax.texts:
            txt.set_fontfamily(body_fonts)
            if _is_default_or_unassigned(txt.get_color()) or _color_to_hex(txt.get_color()) == "#000000":
                txt.set_color(tokens.text_secondary)

    def _apply_gridlines_and_baseline(
        self,
        ax: Any,
        info: dict[str, Any],
        *,
        tokens: SatyArtTokens,
        is_twin: bool = False,
    ) -> None:
        if (
            info["has_pie"]
            or info["has_donut"]
            or info["has_heatmap"]
            or info["has_network"]
            or not ax.axison
        ):
            ax.grid(False)
            return

        if is_twin:
            ax.grid(False)
            return

        ax.set_axisbelow(True)
        if info["is_horizontal_bar"]:
            ax.yaxis.grid(False)
            ax.xaxis.grid(
                True,
                color=tokens.gridline,
                linewidth=tokens.gridline_width_pt,
                linestyle=tokens.gridline_style,
            )
            x0, x1 = ax.get_xlim()
            if ax.get_xscale() != "log" and x0 <= 0 <= x1:
                base = ax.axvline(
                    0,
                    color=tokens.baseline_color,
                    linewidth=tokens.baseline_width_pt,
                    zorder=2.2,
                )
                setattr(base, "_satyart_added", True)
        else:
            ax.xaxis.grid(False)
            ax.yaxis.grid(
                True,
                color=tokens.gridline,
                linewidth=tokens.gridline_width_pt,
                linestyle=tokens.gridline_style,
            )
            wants_zero_baseline = (
                info["has_bars"]
                or bool(info["stem_containers"])
                or (
                    (info["has_lines"] or info["has_areas"])
                    and not info["has_scatter"]
                    and not info["has_boxes"]
                    and not info["contour_sets"]
                    and not info["line_colls"]
                )
            )
            y0, y1 = ax.get_ylim()
            if wants_zero_baseline and ax.get_yscale() != "log" and y0 <= 0 <= y1:
                base = ax.axhline(
                    0,
                    color=tokens.baseline_color,
                    linewidth=tokens.baseline_width_pt,
                    zorder=2.2,
                )
                setattr(base, "_satyart_added", True)

    def _style_3d_axes(self, ax: Any, tokens: SatyArtTokens) -> None:
        pane_rgba = hex_to_rgba(tokens.surface, 1.0)
        edge_rgba = hex_to_rgba(tokens.gridline, 1.0)
        for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
            try:
                axis.pane.set_facecolor(pane_rgba)
                axis.pane.set_edgecolor(edge_rgba)
                axis._axinfo["grid"]["color"] = edge_rgba
                axis._axinfo["grid"]["linewidth"] = 0.8
            except Exception:
                pass
        ax.tick_params(colors=tokens.text_secondary, labelsize=tokens.tick_size_pt)

    def _style_polar_axes(self, ax: Any, tokens: SatyArtTokens) -> None:
        ax.set_facecolor(tokens.surface)
        for spine in ax.spines.values():
            spine.set_edgecolor(tokens.gridline)
            spine.set_linewidth(1.0)
        ax.grid(True, color=tokens.gridline, linewidth=0.9, linestyle=tokens.gridline_style)
        ax.tick_params(colors=tokens.text_secondary, labelsize=tokens.tick_size_pt)

    def _style_bars(
        self,
        ax: Any,
        info: dict[str, Any],
        tokens: SatyArtTokens,
        series_offset: int,
        body_fonts: list[str],
    ) -> int:
        containers = info["bar_containers"]
        is_horiz = info["is_horizontal_bar"]
        is_stacked = info["is_stacked_bar"]
        is_hist = info["is_histogram"]
        orientation = "horizontal" if is_horiz else "vertical"

        for idx, container in enumerate(containers):
            rects = list(container.patches)
            if not rects:
                continue

            hexes = [_color_to_hex(r.get_facecolor()) for r in rects]
            distinct = {h for h in hexes if h is not None}
            all_default = all(_is_default_or_unassigned(r.get_facecolor()) for r in rects)

            if len(distinct) == 1 and all_default:
                color = _remap_color(hexes[0], offset=series_offset, fallback_idx=idx, style=tokens.name)
                if len(containers) > 1 or series_offset > 0:
                    # Distinct container series always steps deterministically cleanly by idx
                    color = series_color(series_offset + idx, style=tokens.name)
                for r in rects:
                    r.set_facecolor(color)
                    if is_hist or is_stacked:
                        r.set_edgecolor(tokens.surface)
                        r.set_linewidth(1.2 if is_hist else tokens.stacked_bar_gap_lw)
                    else:
                        r.set_edgecolor("none")
                        r.set_linewidth(0.0)
            elif len(distinct) > 1 and all_default:
                ordered_distinct = list(dict.fromkeys(h for h in hexes if h))
                mapping = {
                    h: _remap_color(h, offset=series_offset, fallback_idx=i, style=tokens.name)
                    for i, h in enumerate(ordered_distinct)
                }
                for r, h in zip(rects, hexes):
                    if h and h in mapping:
                        r.set_facecolor(mapping[h])
                    r.set_edgecolor(tokens.surface if (is_hist or is_stacked) else "none")
                    r.set_linewidth((1.2 if is_hist else tokens.stacked_bar_gap_lw) if (is_hist or is_stacked) else 0.0)
            else:
                for r in rects:
                    if is_hist or is_stacked:
                        r.set_edgecolor(tokens.surface)
                        r.set_linewidth(1.2 if is_hist else tokens.stacked_bar_gap_lw)
                    elif _is_default_or_unassigned(r.get_edgecolor()):
                        r.set_edgecolor("none")

            if not is_stacked and not is_hist:
                for r in rects:
                    r.set_clip_path(
                        _build_rounded_clip(
                            r,
                            ax,
                            radius_pt=tokens.bar_corner_radius_px,
                            orientation=orientation,
                        )
                    )
            else:
                for r in rects:
                    r.set_clip_path(ax.patch)

        # Botanical Terracotta bounded 0-100 / 0-1 gauge tracks (strictly guarded)
        if is_horiz and len(containers) == 1 and not is_stacked and tokens.bar_track_bg:
            import matplotlib.patches as mpatches

            rects = list(containers[0].patches)
            bound_max = _detect_bounded_scale(ax, rects)
            if bound_max is not None:
                for r in rects:
                    r.set_zorder(max(float(r.get_zorder()), 2.0))
                    track = mpatches.Rectangle(
                        (0.0, r.get_y()),
                        bound_max,
                        r.get_height(),
                        facecolor=tokens.bar_track_bg,
                        edgecolor="none",
                        zorder=0.8,
                    )
                    ax.add_patch(track)
                    track.set_clip_path(
                        _build_rounded_clip(
                            track,
                            ax,
                            radius_pt=tokens.bar_corner_radius_px,
                            orientation="horizontal",
                        )
                    )
                    setattr(track, "_satyart_added", True)

        # Direct value labels on horizontal bars (Premium style) when concise & non-cluttered
        if (
            tokens.show_horizontal_value_labels
            and is_horiz
            and len(containers) == 1
            and not is_stacked
            and 1 <= len(containers[0].patches) <= 15
            and not ax.texts
        ):
            rects = list(containers[0].patches)
            widths = [abs(r.get_width()) for r in rects]
            max_w = max(widths) if widths else 1.0
            if max_w > 0:
                offset = max_w * 0.025
                for r in rects:
                    val = r.get_x() + r.get_width()
                    yc = r.get_y() + r.get_height() / 2.0
                    label = (
                        f"{int(round(val))}"
                        if abs(val - round(val)) < 1e-6
                        else f"{val:.1f}"
                    )
                    txt = ax.text(
                        val + offset if r.get_width() >= 0 else val - offset,
                        yc,
                        label,
                        va="center",
                        ha="left" if r.get_width() >= 0 else "right",
                        fontsize=tokens.tick_size_pt,
                        color=tokens.text_secondary,
                        fontfamily=body_fonts,
                    )
                    setattr(txt, "_satyart_added", True)

                xlim = ax.get_xlim()
                min_tip = min(r.get_x() + r.get_width() for r in rects)
                max_tip = max(r.get_x() + r.get_width() for r in rects)
                new_lo = min(xlim[0], min_tip - max_w * 0.14) if min_tip < 0 else xlim[0]
                new_hi = max(xlim[1], max_tip + max_w * 0.14) if max_tip > xlim[1] * 0.88 else xlim[1]
                if new_lo != xlim[0] or new_hi != xlim[1]:
                    ax.set_xlim(new_lo, new_hi)

        # Subtle peak bar callout on vertical bars in Premium style (uncluttered single series)
        if (
            tokens.show_vertical_peak_label
            and not is_horiz
            and not is_stacked
            and not is_hist
            and len(containers) == 1
            and 2 <= len(containers[0].patches) <= 10
            and not ax.texts
        ):
            rects = list(containers[0].patches)
            if all(r.get_height() >= 0 for r in rects):
                peak_rect = max(rects, key=lambda r: r.get_height())
                val = peak_rect.get_height()
                if val > 0:
                    y_lo, y_hi = ax.get_ylim()
                    if val > y_hi * 0.90:
                        ax.set_ylim(y_lo, val * 1.13)
                    y_span = max(abs(ax.get_ylim()[1] - ax.get_ylim()[0]), 1.0)
                    label = (
                        f"{int(round(val))}"
                        if abs(val - round(val)) < 1e-6
                        else f"{val:.1f}"
                    )
                    txt = ax.text(
                        peak_rect.get_x() + peak_rect.get_width() / 2.0,
                        val + y_span * 0.025,
                        label,
                        va="bottom",
                        ha="center",
                        fontsize=tokens.tick_size_pt,
                        fontweight="bold",
                        color=tokens.text_primary,
                        fontfamily=body_fonts,
                    )
                    setattr(txt, "_satyart_added", True)

        return len(containers)

    def _style_lines(
        self,
        ax: Any,
        info: dict[str, Any],
        tokens: SatyArtTokens,
        series_offset: int,
        body_fonts: list[str],
    ) -> int:
        lines = list(ax.lines)
        if not lines:
            return 0

        eb_data_lines = {
            c.lines[0] for c in info["errorbar_containers"] if c.lines and c.lines[0]
        }

        styled_count = 0
        labeled_series: list[Any] = []
        for line in lines:
            if getattr(line, "_satyart_added", False):
                continue
            cur_color = line.get_color()
            if _is_default_or_unassigned(cur_color):
                target_color = _remap_color(
                    cur_color, offset=series_offset, fallback_idx=styled_count, style=tokens.name
                )
                line.set_color(target_color)
            else:
                target_color = _color_to_hex(cur_color) or tokens.primary

            xdata = line.get_xdata()
            n_pts = len(xdata) if xdata is not None else 0

            if line.get_linewidth() <= 2.4:
                line.set_linewidth(tokens.line_width_pt)
            line.set_solid_capstyle("round")
            line.set_solid_joinstyle("round")
            if info["has_areas"]:
                line.set_zorder(max(float(line.get_zorder()), 2.6))

            marker = line.get_marker()
            has_marker = marker not in ("None", "none", "", None)
            drawstyle = line.get_drawstyle() or "default"
            if has_marker:
                line.set_markerfacecolor(target_color)
                line.set_markeredgecolor(tokens.surface)
                line.set_markeredgewidth(tokens.line_marker_edge_pt)
                if line.get_markersize() <= 6.5:
                    line.set_markersize(tokens.line_marker_size_pt)
            elif (
                line not in eb_data_lines
                and drawstyle == "default"
                and 3 <= n_pts <= 20
                and styled_count <= 1
                and len(lines) <= 2
            ):
                line.set_marker("o")
                line.set_markersize(tokens.line_marker_size_pt)
                line.set_markerfacecolor(target_color)
                line.set_markeredgecolor(tokens.surface)
                line.set_markeredgewidth(tokens.line_marker_edge_pt)

            lbl = line.get_label()
            if lbl and not str(lbl).startswith("_") and n_pts >= 2 and drawstyle == "default":
                labeled_series.append(line)

            styled_count += 1

        # Clean direct series end-labels only when no explicit legend exists and endpoints don't overlap
        if (
            tokens.show_direct_line_labels
            and ax.get_legend() is None
            and 2 <= len(labeled_series) <= 3
            and not ax.texts
            and not info["errorbar_containers"]
            and not info["stem_containers"]
        ):
            try:
                endpoints = []
                for ln in labeled_series:
                    xd = ln.get_xdata()
                    yd = ln.get_ydata()
                    last_y = float(yd[-1])
                    if math.isfinite(last_y):
                        endpoints.append((xd[-1], last_y, str(ln.get_label()), ln.get_color()))
                if len(endpoints) == len(labeled_series):
                    ys_sorted = sorted(e[1] for e in endpoints)
                    y_span = max(abs(ax.get_ylim()[1] - ax.get_ylim()[0]), 1e-6)
                    min_gap = min(b - a for a, b in zip(ys_sorted, ys_sorted[1:]))
                    if min_gap >= 0.08 * y_span:
                        import matplotlib.dates as mdates

                        x_lo, x_hi = ax.get_xlim()
                        x_span = max(abs(x_hi - x_lo), 1.0)
                        for x_last, y_last, lbl_text, col in endpoints:
                            x_num = float(mdates.date2num(x_last)) if hasattr(x_last, "year") else float(x_last)
                            txt = ax.text(
                                x_num + x_span * 0.03,
                                y_last,
                                lbl_text,
                                va="center",
                                ha="left",
                                fontsize=tokens.tick_size_pt,
                                fontweight="bold",
                                color=col,
                                fontfamily=body_fonts,
                            )
                            setattr(txt, "_satyart_added", True)
                        ax.set_xlim(x_lo, max(x_hi, x_hi + x_span * 0.14))
            except Exception:
                pass

        return styled_count

    def _style_stems_and_errorbars(
        self,
        ax: Any,
        info: dict[str, Any],
        tokens: SatyArtTokens,
        series_offset: int,
    ) -> None:
        for idx, eb in enumerate(info["errorbar_containers"]):
            data_line, caplines, barlinecols = eb.lines
            col = (
                _color_to_hex(data_line.get_color())
                if data_line is not None
                else series_color(series_offset + idx, style=tokens.name)
            ) or series_color(series_offset + idx, style=tokens.name)
            for cap in caplines:
                if _is_default_or_unassigned(cap.get_color()):
                    cap.set_color(col)
            for lc in barlinecols:
                fcs = lc.get_colors()
                if len(fcs) == 0 or all(_is_default_or_unassigned(c) for c in fcs):
                    lc.set_color(col)
                lc.set_linewidth(1.6)

        for idx, st in enumerate(info["stem_containers"]):
            col = series_color(series_offset + idx, style=tokens.name)
            if st.markerline is not None and _is_default_or_unassigned(st.markerline.get_color()):
                st.markerline.set_color(col)
                st.markerline.set_markerfacecolor(col)
                st.markerline.set_markeredgecolor(tokens.surface)
                st.markerline.set_markeredgewidth(tokens.line_marker_edge_pt)
                st.markerline.set_markersize(7.2)
            if st.stemlines is not None:
                fcs = st.stemlines.get_colors()
                if len(fcs) == 0 or all(_is_default_or_unassigned(c) for c in fcs):
                    st.stemlines.set_color(col)
                st.stemlines.set_linewidth(2.0)
            if st.baseline is not None and _is_default_or_unassigned(st.baseline.get_color()):
                st.baseline.set_color(tokens.baseline_color)
                st.baseline.set_linewidth(tokens.baseline_width_pt)

    def _style_polygons(
        self,
        ax: Any,
        tokens: SatyArtTokens,
        series_offset: int,
    ) -> None:
        import matplotlib.patches as mpatches

        poly_idx = 0
        for p in ax.patches:
            if not isinstance(p, mpatches.Polygon) or isinstance(p, mpatches.Wedge):
                continue
            if _is_default_or_unassigned(p.get_facecolor()):
                col = series_color(series_offset + poly_idx, style=tokens.name)
                p.set_facecolor(hex_to_rgba(col, tokens.area_fill_alpha))
                if _is_default_or_unassigned(p.get_edgecolor()):
                    p.set_edgecolor(col)
                poly_idx += 1

    def _style_line_collections(
        self,
        ax: Any,
        info: dict[str, Any],
        tokens: SatyArtTokens,
        series_offset: int,
    ) -> None:
        import matplotlib.collections as mcoll
        import matplotlib.patches as mpatches

        owned_lcs = set()
        for eb in info["errorbar_containers"]:
            owned_lcs.update(eb.lines[2])
        for st in info["stem_containers"]:
            if st.stemlines is not None:
                owned_lcs.add(st.stemlines)

        idx = 0
        for lc in ax.collections:
            if not isinstance(lc, mcoll.LineCollection) or lc in owned_lcs:
                continue
            if lc.get_array() is not None:
                continue
            cols = lc.get_colors()
            if len(cols) == 0 or all(_is_default_or_unassigned(c) for c in cols):
                target_idx = series_offset if info["has_violins"] else series_offset + idx
                lc.set_color(series_color(target_idx, style=tokens.name))
                if not info["has_violins"]:
                    idx += 1
            lc.set_linewidth(1.8)
            lc.set_capstyle("round")

        for arrow in info["fancy_arrows"]:
            if isinstance(arrow, mpatches.FancyArrowPatch):
                if _is_default_or_unassigned(arrow.get_facecolor()) or _is_default_or_unassigned(
                    arrow.get_edgecolor()
                ):
                    col = series_color(series_offset, style=tokens.name)
                    arrow.set_facecolor(col)
                    arrow.set_edgecolor(col)

    def _is_stacked_area_polys(self, poly_colls: list[Any]) -> bool:
        """Return True if multi-series PolyCollections form non-overlapping stacked bands."""
        if len(poly_colls) < 2:
            return False
        import numpy as np

        for pc in poly_colls[1:]:
            paths = pc.get_paths()
            if not paths:
                continue
            verts = paths[0].vertices
            if len(verts) < 6:
                continue
            ys = np.asarray(verts[:-1, 1], dtype=float)
            zero_frac = float((np.abs(ys) <= 1e-6).mean())
            if float(ys.min()) > 1e-6 or zero_frac < 0.25:
                return True
        return False

    def _style_area_collections(
        self,
        ax: Any,
        tokens: SatyArtTokens,
        series_offset: int,
    ) -> None:
        import matplotlib.collections as mcoll

        poly_colls = [
            c
            for c in ax.collections
            if isinstance(c, mcoll.PolyCollection) and c.get_array() is None
        ]
        if not poly_colls:
            return

        lines = [ln for ln in ax.lines if not getattr(ln, "_satyart_added", False)]
        is_stacked = self._is_stacked_area_polys(poly_colls)
        non_rect_count = sum(
            0
            if (pc.get_paths() and all(len(p.vertices) == 5 for p in pc.get_paths()))
            else 1
            for pc in poly_colls
        )
        is_overlapping_area = non_rect_count >= 2 and not is_stacked

        for idx, pc in enumerate(poly_colls):
            fcs = pc.get_facecolor()
            was_auto = getattr(pc, "_satyart_auto_fill", False)
            default_fc = len(fcs) == 0 or all(_is_default_or_unassigned(fc) for fc in fcs)
            is_rect_block = (
                all(len(p.vertices) == 5 for p in pc.get_paths())
                if pc.get_paths()
                else False
            )

            if was_auto or default_fc:
                if was_auto:
                    logical_idx = getattr(pc, "_satyart_series_idx", idx)
                    base_hex = series_color(series_offset + logical_idx, style=tokens.name)
                elif fcs is not None and len(fcs):
                    base_hex = _remap_color(
                        fcs[0], offset=series_offset, fallback_idx=idx, style=tokens.name
                    )
                    setattr(pc, "_satyart_series_idx", idx)
                elif idx < len(lines):
                    base_hex = _color_to_hex(lines[idx].get_color()) or series_color(
                        series_offset + idx, style=tokens.name
                    )
                    setattr(pc, "_satyart_series_idx", idx)
                else:
                    base_hex = series_color(series_offset + idx, style=tokens.name)
                    setattr(pc, "_satyart_series_idx", idx)
                setattr(pc, "_satyart_auto_fill", True)
            else:
                base_hex = getattr(pc, "_satyart_base_color", None) or (
                    _color_to_hex(fcs[0]) if fcs is not None and len(fcs) else None
                )

            if base_hex is not None:
                setattr(pc, "_satyart_base_color", base_hex)
                setattr(pc, "_satyart_series_color", base_hex)

            is_kde_fill = (
                not lines
                and not is_rect_block
                and not is_stacked
                and len(poly_colls) <= 6
                and pc.get_edgecolor() is not None
                and len(pc.get_edgecolor()) > 0
            )
            if is_kde_fill and base_hex is not None:
                kde_alpha = 0.13 if tokens.name == "normal" else 0.12
                pc.set_alpha(None)
                pc.set_facecolor(hex_to_rgba(base_hex, kde_alpha))
                pc.set_edgecolor(base_hex)
                pc.set_linewidth(2.0)
            elif is_rect_block and base_hex is not None:
                pc.set_alpha(None)
                pc.set_facecolor(hex_to_rgba(base_hex, 0.90))
                pc.set_edgecolor(tokens.surface)
            elif is_stacked and base_hex is not None:
                pc.set_alpha(None)
                pc.set_facecolor(hex_to_rgba(base_hex, 0.84))
                pc.set_edgecolor(tokens.surface)
                pc.set_linewidth(1.1)
            elif base_hex is not None:
                fill_hex, fill_alpha = resolve_area_fill_spec(
                    base_hex,
                    tokens.surface,
                    series_index=idx,
                    overlapping=is_overlapping_area,
                    base_alpha=tokens.area_fill_alpha,
                )
                pc.set_alpha(None)
                pc.set_facecolor(hex_to_rgba(fill_hex, fill_alpha))
                pc.set_edgecolor("none")
                pc.set_zorder(max(float(pc.get_zorder()), 1.4) + idx * 0.05)
            elif lines:
                pc.set_alpha(tokens.area_fill_alpha)

    def _style_pies_and_donuts(
        self,
        ax: Any,
        tokens: SatyArtTokens,
        title_fonts: list[str],
        body_fonts: list[str],
    ) -> int:
        import matplotlib.patches as mpatches

        wedges = [p for p in ax.patches if isinstance(p, mpatches.Wedge)]
        if not wedges:
            return 0

        for idx, wedge in enumerate(wedges):
            if _is_default_or_unassigned(wedge.get_facecolor()):
                wedge.set_facecolor(series_color(idx, style=tokens.name))
            wedge.set_edgecolor(tokens.surface)
            wedge.set_linewidth(tokens.donut_edge_width_pt)
            if wedge.width is not None and 0.48 * wedge.r < wedge.width < wedge.r * 0.98:
                wedge.set_width(tokens.donut_ring_width_ratio * wedge.r)

        ax.set_aspect("equal")

        for txt in ax.texts:
            x, y = txt.get_position()
            if abs(x) < 0.25 and abs(y) < 0.25:
                txt.set_fontfamily(title_fonts)
                txt.set_color(tokens.text_primary)
                txt.set_fontweight(tokens.title_weight)
                if txt.get_fontsize() < 14:
                    txt.set_fontsize(tokens.donut_center_size_pt)
            else:
                txt.set_fontfamily(body_fonts)
                txt.set_color(tokens.text_secondary)
                txt.set_fontsize(tokens.tick_size_pt)

        return len(wedges)

    def _style_scatter(
        self,
        ax: Any,
        tokens: SatyArtTokens,
        series_offset: int,
    ) -> int:
        import matplotlib.collections as mcoll

        path_colls = [c for c in ax.collections if isinstance(c, mcoll.PathCollection)]
        styled = 0
        for pc in path_colls:
            if pc.get_array() is not None:
                pc.set_edgecolor(tokens.surface)
                pc.set_linewidths(0.8)
                styled += 1
                continue

            fcs = pc.get_facecolor()
            all_default = len(fcs) == 0 or all(_is_default_or_unassigned(fc) for fc in fcs)
            if all_default:
                cur_fc = fcs[0] if len(fcs) else None
                color = _remap_color(
                    cur_fc, offset=series_offset, fallback_idx=styled, style=tokens.name
                )
                pc.set_facecolor(hex_to_rgba(color, 0.92))
            pc.set_edgecolor(tokens.surface)
            pc.set_linewidths(tokens.scatter_marker_edge_pt)

            sizes = pc.get_sizes()
            if len(sizes) == 1 and sizes[0] <= 46:
                pc.set_sizes([tokens.scatter_marker_area_pt2])

            styled += 1
        return styled

    def _is_2d_numeric_scalar_array(self, arr: Any) -> bool:
        """Return True if ``arr`` is a 2D numeric scalar grid (not RGB/RGBA or binary mask)."""
        if arr is None:
            return False
        import numpy as np

        np_arr = np.asarray(arr)
        if np_arr.ndim != 2 or np_arr.size < 4:
            return False
        if np.issubdtype(np_arr.dtype, np.bool_):
            return False
        return bool(np.issubdtype(np_arr.dtype, np.number))

    def _has_existing_colorbar(
        self,
        ax: Any,
        colorbar_axes: set[Any] | None = None,
    ) -> bool:
        """Return True if ``ax`` or any of its mappables already owns a colorbar."""
        if getattr(ax, "_satyart_added_colorbar", None) is not None:
            return True
        for item in list(ax.collections) + list(ax.images):
            if getattr(item, "colorbar", None) is not None:
                return True
        if colorbar_axes:
            for cb_ax in colorbar_axes:
                for mappable in list(ax.collections) + list(ax.images):
                    cb = getattr(mappable, "colorbar", None)
                    if cb is not None and getattr(cb, "ax", None) is cb_ax:
                        return True
        return False

    def _style_heatmaps(
        self,
        ax: Any,
        tokens: SatyArtTokens,
        body_fonts: list[str],
        colorbar_axes: set[Any] | None = None,
    ) -> int:
        import matplotlib as mpl
        import matplotlib.collections as mcoll
        import matplotlib.colors as mcolors

        satyart_seq = mcolors.LinearSegmentedColormap.from_list(
            f"satyart_{tokens.name}", list(tokens.heatmap_stops)
        )
        satyart_div = mcolors.LinearSegmentedColormap.from_list(
            f"satyart_{tokens.name}_diverging", list(tokens.diverging_stops)
        )

        quad_meshes = [c for c in ax.collections if isinstance(c, mcoll.QuadMesh)]
        poly_arrays = [
            c for c in ax.collections if isinstance(c, mcoll.PolyCollection) and c.get_array() is not None
        ]
        contours = [
            c
            for c in ax.collections
            if has_mro_prefix(c, "matplotlib.contour") and getattr(c, "filled", True)
        ]
        images = list(ax.images)
        mappables = quad_meshes + poly_arrays + contours + images

        active_default_cmap = mpl.rcParams.get("image.cmap")
        primary_scalar_mappable = None
        for m in mappables:
            cmap = m.get_cmap()
            cmap_name = getattr(cmap, "name", "")
            is_div = cmap_name in _DIVERGING_CMAPS
            centered_zero = False
            if not is_div and cmap_name == "unnamed":
                # Seaborn center=0 wraps diverging colormaps into an 'unnamed' ListedColormap
                vmin, vmax = m.get_clim()
                if vmin is not None and vmax is not None and vmin < 0 < vmax:
                    zero_frac = max(0.0, min(1.0, -vmin / (vmax - vmin)))
                    c_lo, c_zero, c_hi = cmap(0.0), cmap(zero_frac), cmap(1.0)
                    mid_neutral = (
                        abs(c_zero[0] - c_zero[2]) < 0.16
                        and sum(c_zero[:3]) / 3.0 > 0.72
                    )
                    bipolar = (
                        (c_lo[2] - c_lo[0] > 0.02 and c_hi[0] - c_hi[2] > 0.12)
                        or (c_lo[0] - c_lo[2] > 0.02 and c_hi[2] - c_hi[0] > 0.12)
                        or (c_lo[2] - c_lo[0] > 0.12 and c_hi[0] - c_hi[2] > 0.02)
                        or (c_lo[0] - c_lo[2] > 0.12 and c_hi[2] - c_hi[0] > 0.02)
                    )
                    if mid_neutral and bipolar:
                        is_div = True
                        centered_zero = True
            if is_div:
                if centered_zero:
                    vmin, vmax = m.get_clim()
                    m.set_norm(mcolors.TwoSlopeNorm(vmin=vmin, vcenter=0.0, vmax=vmax))
                m.set_cmap(satyart_div)
            elif cmap_name in _DEFAULT_CMAPS or cmap_name == active_default_cmap:
                arr = m.get_array()
                vmin, vmax = m.get_clim()
                if (
                    arr is not None
                    and vmin is not None
                    and vmax is not None
                    and vmin < 0 < vmax
                    and abs(vmin + vmax) < max(abs(vmin), abs(vmax)) * 0.4
                ):
                    m.set_cmap(satyart_div)
                else:
                    m.set_cmap(satyart_seq)

            if isinstance(m, mcoll.QuadMesh):
                try:
                    shape = m.get_coordinates().shape
                    rows, cols = shape[0] - 1, shape[1] - 1
                    if 1 <= rows <= 25 and 1 <= cols <= 25:
                        m.set_edgecolor(tokens.surface)
                        m.set_linewidth(2.0)
                except Exception:
                    pass

            if ax.texts and m.get_array() is not None:
                norm = m.norm
                active_cmap = m.get_cmap()
                for txt in ax.texts:
                    txt.set_fontfamily(body_fonts)
                    try:
                        x, y = txt.get_position()
                        arr = m.get_array()
                        if hasattr(arr, "shape") and len(arr.shape) == 2:
                            ri = int(math.floor(y))
                            ci = int(math.floor(x))
                            if 0 <= ri < arr.shape[0] and 0 <= ci < arr.shape[1]:
                                val = float(arr[ri, ci])
                                r, g, b, _ = active_cmap(norm(val))
                                lum = 0.299 * r + 0.587 * g + 0.114 * b
                                txt.set_color("#FFFFFF" if lum < 0.62 else tokens.text_primary)
                    except Exception:
                        pass

            existing_cb = getattr(m, "colorbar", None)
            if existing_cb is not None:
                try:
                    existing_cb.update_normal(m)
                except Exception:
                    pass
                cb_ax = getattr(existing_cb, "ax", None)
                if cb_ax is not None:
                    self._style_colorbar_axis(cb_ax, tokens, body_fonts, colorbar=existing_cb)
                    setattr(cb_ax, "_satyart_style", tokens.name)
                    setattr(cb_ax, "_satyart_beautified", True)
            elif primary_scalar_mappable is None:
                is_scalar_heatmap = (
                    isinstance(m, mcoll.QuadMesh)
                    or m in poly_arrays
                    or m in contours
                    or (m in images and self._is_2d_numeric_scalar_array(m.get_array()))
                )
                if is_scalar_heatmap and m.get_array() is not None:
                    primary_scalar_mappable = m

        if (
            primary_scalar_mappable is not None
            and ax.figure is not None
            and not self._has_existing_colorbar(ax, colorbar_axes)
        ):
            try:
                cb = ax.figure.colorbar(
                    primary_scalar_mappable,
                    ax=ax,
                    fraction=0.044,
                    pad=0.03,
                    aspect=22,
                )
                setattr(cb, "_satyart_added", True)
                setattr(ax, "_satyart_added_colorbar", cb)
                if getattr(cb, "ax", None) is not None:
                    setattr(cb.ax, "_satyart_added", True)
                    setattr(cb.ax, "_satyart_style", tokens.name)
                    setattr(cb.ax, "_satyart_beautified", True)
                    if colorbar_axes is not None:
                        colorbar_axes.add(cb.ax)
                    self._style_colorbar_axis(cb.ax, tokens, body_fonts, colorbar=cb)
            except Exception:
                pass

        return len(mappables)

    def _style_violins(
        self,
        ax: Any,
        tokens: SatyArtTokens,
        series_offset: int,
    ) -> int:
        import matplotlib.collections as mcoll

        poly_colls = [
            c
            for c in ax.collections
            if isinstance(c, mcoll.PolyCollection) and c.get_array() is None
        ]
        for idx, pc in enumerate(poly_colls):
            fcs = pc.get_facecolor()
            if len(fcs) == 0 or all(_is_default_or_unassigned(fc) for fc in fcs):
                c = _remap_color(
                    fcs[0] if len(fcs) else None,
                    offset=series_offset,
                    fallback_idx=idx,
                    style=tokens.name,
                )
                pc.set_facecolor(hex_to_rgba(c, 0.25))
                pc.set_edgecolor(c)
                pc.set_linewidth(1.8)
        return len(poly_colls)

    def _style_boxplots(
        self,
        ax: Any,
        tokens: SatyArtTokens,
        series_offset: int,
    ) -> None:
        import matplotlib.patches as mpatches

        for idx, patch in enumerate(ax.patches):
            if isinstance(patch, mpatches.PathPatch):
                c = series_color(series_offset + idx, style=tokens.name)
                if _is_default_or_unassigned(patch.get_facecolor()):
                    patch.set_facecolor(hex_to_rgba(c, 0.22))
                    patch.set_edgecolor(c)
                patch.set_linewidth(1.8)

        for line in ax.lines:
            if _is_default_or_unassigned(line.get_color()):
                line.set_color(series_color(series_offset, style=tokens.name))
            line.set_linewidth(1.6)

    def _style_network(
        self,
        ax: Any,
        tokens: SatyArtTokens,
        title_fonts: list[str],
    ) -> int:
        import matplotlib.collections as mcoll
        import matplotlib.patches as mpatches

        for lc in ax.collections:
            if isinstance(lc, mcoll.LineCollection):
                if _is_default_or_unassigned(
                    lc.get_colors()[0] if len(lc.get_colors()) else None
                ):
                    lc.set_color(tokens.gridline)
                lc.set_linewidth(1.4)
                lc.set_alpha(0.90)

        for arrow in ax.patches:
            if isinstance(arrow, mpatches.FancyArrowPatch):
                if _is_default_or_unassigned(arrow.get_edgecolor()):
                    arrow.set_color(tokens.baseline_color)

        for pc in ax.collections:
            if isinstance(pc, mcoll.PathCollection):
                fcs = pc.get_facecolor()
                if pc.get_array() is None and (
                    len(fcs) == 0 or all(_is_default_or_unassigned(fc) for fc in fcs)
                ):
                    pc.set_facecolor(tokens.primary)
                pc.set_edgecolor(tokens.surface)
                pc.set_linewidth(1.8)

        for txt in ax.texts:
            txt.set_fontfamily(title_fonts)
            txt.set_color(tokens.text_primary)
            txt.set_fontweight(tokens.title_weight)

        return 1

    def _style_geo_collections(
        self,
        ax: Any,
        tokens: SatyArtTokens,
        *,
        body_fonts: list[str] | None = None,
    ) -> None:
        import matplotlib as mpl
        import matplotlib.collections as mcoll
        import matplotlib.colors as mcolors

        satyart_seq = mcolors.LinearSegmentedColormap.from_list(
            f"satyart_{tokens.name}", list(tokens.heatmap_stops)
        )
        active_default_cmap = mpl.rcParams.get("image.cmap")
        remapped_colorbar = False
        for pc in ax.collections:
            if isinstance(pc, mcoll.PatchCollection):
                if pc.get_array() is not None:
                    cname = getattr(pc.get_cmap(), "name", "")
                    if cname in _DEFAULT_CMAPS or cname == active_default_cmap:
                        pc.set_cmap(satyart_seq)
                        remapped_colorbar = True
                    pc.set_edgecolor(tokens.surface)
                    pc.set_linewidth(0.75)
                else:
                    fcs = pc.get_facecolor()
                    if len(fcs) == 0 or all(_is_default_or_unassigned(fc) for fc in fcs):
                        pc.set_facecolor(tokens.area_fill_primary)
                        pc.set_edgecolor(tokens.primary)
                        pc.set_linewidth(0.95)

        if remapped_colorbar and ax.figure is not None:
            fonts = body_fonts or resolve_installed_matplotlib_font(style=tokens.name, role="body")
            for sib in ax.figure.get_axes():
                if sib is not ax and sib.get_label() == "<colorbar>":
                    for item in list(sib.collections) + list(sib.images):
                        icmap = getattr(getattr(item, "get_cmap", lambda: None)(), "name", "")
                        if icmap in _DEFAULT_CMAPS or icmap == active_default_cmap:
                            item.set_cmap(satyart_seq)
                    self._style_colorbar_axis(sib, tokens, fonts)
                    setattr(sib, "_satyart_style", tokens.name)
                    setattr(sib, "_satyart_beautified", True)

    def _convert_donut_handle_to_circle(
        self,
        legend: Any,
        handle_idx: int,
        old_handle: Any,
        *,
        color: Any,
        dot_radius_pt: float,
    ) -> Any:
        """Replace a flat rectangular legend patch with a circular dot in-place."""
        import matplotlib.patches as mpatches
        from matplotlib.offsetbox import DrawingArea

        box_side = max(dot_radius_pt * 2.4, 9.6)

        def _walk_and_replace(node: Any) -> Any:
            if isinstance(node, DrawingArea):
                for child in list(node.get_children()):
                    if child is old_handle:
                        child.set_visible(False)
                        node.width = box_side
                        node.height = box_side
                        circle = mpatches.Circle(
                            (box_side * 0.5, box_side * 0.5),
                            radius=dot_radius_pt,
                            facecolor=color,
                            edgecolor="none",
                        )
                        setattr(circle, "_satyart_donut_dot", True)
                        node.add_artist(circle)
                        return circle
            elif hasattr(node, "get_children"):
                for sub in node.get_children():
                    found = _walk_and_replace(sub)
                    if found is not None:
                        return found
            return None

        if getattr(old_handle, "_satyart_donut_dot", False):
            old_handle.set_radius(dot_radius_pt)
            old_handle.set_facecolor(color)
            old_handle.set_edgecolor("none")
            return old_handle

        legend_box = getattr(legend, "_legend_box", None)
        if legend_box is None:
            return old_handle
        new_circle = _walk_and_replace(legend_box)
        if new_circle is None:
            return old_handle
        if hasattr(legend, "legend_handles") and handle_idx < len(legend.legend_handles):
            legend.legend_handles[handle_idx] = new_circle
        if hasattr(legend, "legendHandles") and handle_idx < len(legend.legendHandles):
            legend.legendHandles[handle_idx] = new_circle
        return new_circle

    def _refine_legend_box(
        self,
        legend: Any,
        *,
        font_pt: float,
        is_compact: bool,
        is_donut: bool,
        dot_radius_pt: float,
    ) -> None:
        """Adjust internal Matplotlib legend packer spacing without changing legend identity."""
        legend_box = getattr(legend, "_legend_box", None)
        if legend_box is None:
            return

        import matplotlib.lines as mlines
        import matplotlib.patches as mpatches
        import numpy as np
        from matplotlib.offsetbox import DrawingArea, HPacker, VPacker

        row_sep = font_pt * (0.52 if is_compact else 0.62)
        col_sep = font_pt * (0.85 if is_compact else 1.22)
        handle_text_sep = font_pt * (
            0.44 if (is_donut or is_compact) else 0.52
        )
        dot_box = max(dot_radius_pt * 2.4, 9.6)

        def _walk(node: Any) -> None:
            if isinstance(node, VPacker):
                node.sep = row_sep
            elif isinstance(node, HPacker):
                children = node.get_children()
                if children and isinstance(children[0], DrawingArea):
                    da = children[0]
                    node.sep = handle_text_sep
                    artists = list(da.get_children())
                    if is_donut or any(getattr(a, "_satyart_donut_dot", False) for a in artists):
                        da.width = dot_box
                        da.height = dot_box
                        for a in artists:
                            if getattr(a, "_satyart_donut_dot", False) and hasattr(a, "center"):
                                a.center = (dot_box * 0.5, dot_box * 0.5)
                    elif any(isinstance(a, mlines.Line2D) for a in artists):
                        old_w = float(da.width or 1.0)
                        new_w = font_pt * (1.30 if is_compact else 1.48)
                        scale = new_w / old_w if old_w > 0 else 1.0
                        da.width = new_w
                        for a in artists:
                            if isinstance(a, mlines.Line2D):
                                xs = np.asarray(a.get_xdata(), dtype=float)
                                a.set_xdata(xs * scale)
                    elif any(isinstance(a, mpatches.Rectangle) and a.get_visible() for a in artists):
                        new_w = font_pt * (1.05 if is_compact else 1.20)
                        new_h = font_pt * 0.72
                        da.width = new_w
                        da.height = max(float(da.height or new_h), new_h)
                        for a in artists:
                            if isinstance(a, mpatches.Rectangle) and a.get_visible():
                                a.set_width(new_w)
                                a.set_height(new_h)
                else:
                    node.sep = col_sep
            if hasattr(node, "get_children"):
                for sub in node.get_children():
                    _walk(sub)

        _walk(legend_box)

    def _style_legend(
        self,
        legend: Any,
        *,
        tokens: SatyArtTokens,
        body_fonts: list[str],
        ax: Any | None = None,
        series_offset: int = 0,
        is_donut: bool = False,
    ) -> None:
        import matplotlib.collections as mcoll
        import matplotlib.lines as mlines
        import matplotlib.patches as mpatches

        legend.set_frame_on(False)
        frame = legend.get_frame()
        if frame is not None:
            frame.set_facecolor("none")
            frame.set_edgecolor("none")

        is_compact = False
        fig = getattr(ax, "figure", None) if ax is not None else getattr(legend, "figure", None)
        if fig is not None:
            try:
                fig_w, fig_h = fig.get_size_inches()
                if ax is not None:
                    pos = ax.get_position()
                    ax_w = float(pos.width) * float(fig_w)
                    ax_h = float(pos.height) * float(fig_h)
                else:
                    ax_w, ax_h = float(fig_w), float(fig_h)
                is_compact = fig_w < 5.6 or fig_h < 3.9 or ax_w < 3.8 or ax_h < 2.9
            except Exception:
                is_compact = False

        legend_font_pt = (
            max(tokens.legend_size_pt - 0.4, 7.9)
            if is_compact
            else max(tokens.legend_size_pt, 9.0)
        )
        dot_radius_pt = max(
            tokens.legend_dot_radius_px * (0.86 if is_compact else 0.94),
            3.4,
        )

        label_colors: dict[str, Any] = {}
        if ax is not None:
            for line in ax.lines:
                if getattr(line, "_satyart_added", False):
                    continue
                lbl = line.get_label()
                if lbl and not lbl.startswith("_"):
                    label_colors[lbl] = line.get_color()
            for cont in ax.containers:
                lbl = cont.get_label()
                if lbl and not lbl.startswith("_") and getattr(cont, "patches", None):
                    label_colors[lbl] = cont.patches[0].get_facecolor()
            for pc in ax.collections:
                lbl = pc.get_label()
                if lbl and not lbl.startswith("_"):
                    logical_col = getattr(pc, "_satyart_series_color", None)
                    if logical_col is not None:
                        label_colors[lbl] = logical_col
                    else:
                        fcs = pc.get_facecolor()
                        if len(fcs):
                            label_colors[lbl] = fcs[0]
            for p in ax.patches:
                if getattr(p, "_satyart_added", False):
                    continue
                lbl = p.get_label()
                if lbl and not lbl.startswith("_"):
                    label_colors[lbl] = p.get_facecolor()

        handles = _legend_handles(legend)
        texts = legend.get_texts()
        for idx, text in enumerate(texts):
            text.set_color(tokens.text_secondary)
            text.set_fontfamily(body_fonts)
            text.set_fontsize(legend_font_pt)

            if idx < len(handles) and handles[idx] is not None:
                h = handles[idx]
                lbl = text.get_text()
                target_col = label_colors.get(lbl)
                if target_col is None and is_donut and ax is not None:
                    wedges = [p for p in ax.patches if isinstance(p, mpatches.Wedge)]
                    if idx < len(wedges):
                        target_col = wedges[idx].get_facecolor()
                if target_col is None:
                    if isinstance(h, mlines.Line2D) and _is_default_or_unassigned(h.get_color()):
                        target_col = _remap_color(
                            h.get_color(), offset=series_offset, fallback_idx=idx, style=tokens.name
                        )
                    elif isinstance(h, mpatches.Patch) and _is_default_or_unassigned(h.get_facecolor()):
                        target_col = _remap_color(
                            h.get_facecolor(), offset=series_offset, fallback_idx=idx, style=tokens.name
                        )
                    elif isinstance(h, mcoll.PathCollection):
                        fcs = h.get_facecolor()
                        if len(fcs) == 0 or all(_is_default_or_unassigned(fc) for fc in fcs):
                            target_col = _remap_color(
                                fcs[0] if len(fcs) else None,
                                offset=series_offset,
                                fallback_idx=idx,
                                style=tokens.name,
                            )

                if target_col is not None:
                    if isinstance(h, mlines.Line2D):
                        h.set_color(target_col)
                        if h.get_marker() not in ("None", "none", "", None):
                            h.set_markerfacecolor(target_col)
                            h.set_markeredgecolor(tokens.surface)
                    elif isinstance(h, mpatches.Patch):
                        if is_donut:
                            self._convert_donut_handle_to_circle(
                                legend,
                                idx,
                                h,
                                color=target_col,
                                dot_radius_pt=dot_radius_pt,
                            )
                        else:
                            h.set_facecolor(target_col)
                            h.set_edgecolor("none")
                    elif isinstance(h, mcoll.PathCollection):
                        h.set_facecolor(target_col)
                        h.set_edgecolor("none")
                elif is_donut and isinstance(h, mpatches.Patch):
                    self._convert_donut_handle_to_circle(
                        legend,
                        idx,
                        h,
                        color=h.get_facecolor(),
                        dot_radius_pt=dot_radius_pt,
                    )

        title = legend.get_title()
        if title is not None and title.get_text():
            title.set_color(tokens.text_primary)
            title.set_fontfamily(body_fonts)
            title.set_fontsize(legend_font_pt)
            title.set_fontweight("bold")

        self._refine_legend_box(
            legend,
            font_pt=legend_font_pt,
            is_compact=is_compact,
            is_donut=is_donut,
            dot_radius_pt=dot_radius_pt,
        )

    def _finalize_layout(
        self,
        fig: Any,
        axes: list[Any],
        colorbar_axes: set[Any] | None = None,
    ) -> None:
        if fig.get_constrained_layout():
            return
        cb_set = colorbar_axes or set()
        non_cb_axes = [ax for ax in axes if ax not in cb_set]
        all_gridspec = all(
            getattr(ax, "get_subplotspec", lambda: None)() is not None
            and getattr(ax, "get_axes_locator", lambda: None)() is None
            for ax in non_cb_axes
        )
        if (
            all_gridspec
            and len(non_cb_axes) <= 4
            and not any(getattr(ax, "name", "") == "3d" for ax in non_cb_axes)
        ):
            import warnings

            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", UserWarning)
                    fig_w, fig_h = fig.get_size_inches()
                    pad = 1.5 if (fig_w < 5.6 or fig_h < 3.9) else 1.4
                    fig.tight_layout(pad=pad)
            except Exception:
                pass
