"""Matplotlib ecosystem adapter (Matplotlib, Seaborn, Pandas, NetworkX, GeoPandas, Yellowbrick, Missingno)."""

from __future__ import annotations

import math
from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.design.palette import (
    DIVERGING_PALETTE,
    HEATMAP_PALETTE,
    SIGNATURE_PALETTE,
    hex_to_rgba,
    is_default_library_color,
    remap_default_library_color,
    rgba_to_hex,
    series_color,
)
from satyart.design.tokens import TOKENS
from satyart.design.typography import resolve_installed_matplotlib_font
from satyart.exceptions import EmptyChartError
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
        "jet",
        "hot",
    }
)

_DIVERGING_CMAPS = frozenset(
    {"coolwarm", "RdBu", "RdBu_r", "bwr", "seismic", "vlag", "icefire", "PiYG", "PRGn"}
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


def _resolve_installed_mpl_font() -> list[str]:
    """Return installed font families from the SatyArt font stack to avoid findfont warnings."""
    return resolve_installed_matplotlib_font()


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
    """Return True if ``color`` is a known default cycle color rather than a semantic user color."""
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


def _remap_color(color: Any, offset: int = 0, fallback_idx: int = 0) -> str:
    """Remap a default library cycle color while preserving its cycle index."""
    hx = _color_to_hex(color)
    if hx is not None:
        active = _active_mpl_cycle_hexes()
        if hx in active:
            return series_color(active.index(hx) + offset)
        mapped = remap_default_library_color(hx, offset=offset)
        if mapped is not None:
            return mapped
    return series_color(offset + fallback_idx)


def _build_rounded_clip(rect: Any, ax: Any, radius_pt: float) -> Any:
    """Create a dynamic display-space rounded-rectangle Patch for ``set_clip_path``."""
    import matplotlib.patches as mpatches
    from matplotlib.path import Path
    from matplotlib.transforms import IdentityTransform

    class _RoundedRectClip(mpatches.Patch):
        def __init__(self) -> None:
            super().__init__()
            self.set_transform(IdentityTransform())

        def get_path(self) -> Path:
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
            # Clamp extreme offscreen bases (e.g. y=0 on log-scale bar charts) to axes bbox
            ax_bb = ax.bbox
            if ax.get_yscale() == "log" and y0 < ax_bb.y0:
                y0 = float(ax_bb.y0)
            if ax.get_xscale() == "log" and x0 < ax_bb.x0:
                x0 = float(ax_bb.x0)
            dpi = ax.figure.dpi if ax.figure else 72.0
            r = min(radius_pt * dpi / 72.0, (x1 - x0) / 2.0, (y1 - y0) / 2.0)
            if r <= 0.5:
                return Path(
                    [[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]],
                    closed=True,
                )
            k = 0.5522847498 * r
            verts = [
                (x0 + r, y0),
                (x1 - r, y0),
                (x1 - r + k, y0),
                (x1, y0 + r - k),
                (x1, y0 + r),
                (x1, y1 - r),
                (x1, y1 - r + k),
                (x1 - r + k, y1),
                (x1 - r, y1),
                (x0 + r, y1),
                (x0 + r - k, y1),
                (x0, y1 - r + k),
                (x0, y1 - r),
                (x0, y0 + r),
                (x0, y0 + r - k),
                (x0 + r - k, y0),
                (x0 + r, y0),
            ]
            codes = [
                Path.MOVETO,
                Path.LINETO,
                Path.CURVE4,
                Path.CURVE4,
                Path.CURVE4,
                Path.LINETO,
                Path.CURVE4,
                Path.CURVE4,
                Path.CURVE4,
                Path.LINETO,
                Path.CURVE4,
                Path.CURVE4,
                Path.CURVE4,
                Path.LINETO,
                Path.CURVE4,
                Path.CURVE4,
                Path.CURVE4,
            ]
            return Path(verts, codes)

    return _RoundedRectClip()


class MatplotlibAdapter(BackendAdapter):
    """Adapter for Matplotlib and Matplotlib-backed libraries."""

    name = "matplotlib"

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

    def beautify(self, target: Any) -> Any:
        # Resolve target -> (fig, axes_to_style, return_obj)
        fig = None
        axes: list[Any] = []

        if has_mro_prefix(target, "matplotlib.figure"):
            fig = target
            axes = list(fig.get_axes())
            if not axes:
                raise EmptyChartError(
                    "Cannot beautify an empty Matplotlib figure with no axes."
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
            raise EmptyChartError("No Matplotlib figure resolved for beautification.")

        # Idempotency guard: skip axes already styled by SatyArt
        unbeautified_axes = [
            ax for ax in axes if not getattr(ax, "_satyart_beautified", False)
        ]
        if not unbeautified_axes and getattr(fig, "_satyart_beautified", False):
            return target

        self._style_figure(fig)

        # Group twin axes sharing the same bounding box slot so twin series get distinct colors
        bbox_series_counter: dict[tuple[float, float, float, float], int] = {}
        colorbar_axes = self._find_colorbar_axes(axes)

        for ax in unbeautified_axes:
            if ax in colorbar_axes:
                self._style_colorbar_axis(ax)
                setattr(ax, "_satyart_beautified", True)
                continue

            slot_key = tuple(round(v, 4) for v in ax.get_position().bounds)
            series_offset = bbox_series_counter.get(slot_key, 0)
            used = self._style_axes(ax, series_offset=series_offset)
            bbox_series_counter[slot_key] = series_offset + max(used, 1)
            setattr(ax, "_satyart_beautified", True)

        self._finalize_layout(fig, axes)
        setattr(fig, "_satyart_beautified", True)
        return target

    def _find_colorbar_axes(self, axes: list[Any]) -> set[Any]:
        """Identify auxiliary axes belonging to colorbars."""
        cb_axes: set[Any] = set()
        for ax in axes:
            for mappable in list(ax.collections) + list(ax.images):
                cb = getattr(mappable, "colorbar", None)
                if cb is not None and getattr(cb, "ax", None) is not None:
                    cb_axes.add(cb.ax)
            # Also detect Matplotlib/Seaborn colorbar label signature
            if ax.get_label() == "<colorbar>":
                cb_axes.add(ax)
        return cb_axes

    def _style_figure(self, fig: Any) -> None:
        if getattr(fig, "_satyart_figure_styled", False):
            return
        fig.patch.set_facecolor(TOKENS.surface)
        fig.patch.set_edgecolor("none")

        fonts = _resolve_installed_mpl_font()
        suptitle = getattr(fig, "_suptitle", None)
        if suptitle is not None and suptitle.get_text():
            suptitle.set_color(TOKENS.text_primary)
            suptitle.set_fontfamily(fonts)
            suptitle.set_fontweight("bold")

        for legend in getattr(fig, "legends", []):
            self._style_legend(legend)

        setattr(fig, "_satyart_figure_styled", True)

    def _style_colorbar_axis(self, ax: Any) -> None:
        fonts = _resolve_installed_mpl_font()
        ax.set_facecolor(TOKENS.surface)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(
            axis="both",
            which="both",
            length=0,
            colors=TOKENS.text_secondary,
            labelsize=TOKENS.tick_size_pt,
            pad=5,
        )
        for lbl in ax.get_xticklabels() + ax.get_yticklabels():
            lbl.set_fontfamily(fonts)
            lbl.set_color(TOKENS.text_secondary)
        for label_obj in (ax.xaxis.label, ax.yaxis.label):
            if label_obj.get_text():
                label_obj.set_fontfamily(fonts)
                label_obj.set_color(TOKENS.text_secondary)
                label_obj.set_fontsize(TOKENS.axis_label_size_pt)

    def _style_axes(self, ax: Any, series_offset: int = 0) -> int:
        fonts = _resolve_installed_mpl_font()
        ax.set_facecolor(TOKENS.surface)

        ax_name = getattr(ax, "name", "rectilinear")
        is_polar = ax_name == "polar"
        is_3d = ax_name == "3d"
        is_twin = series_offset > 0

        # Detect chart families present on this axes
        chart_info = self._inspect_axes_charts(ax)

        # Spines & Chrome
        if is_3d:
            self._style_3d_axes(ax)
        elif is_polar:
            self._style_polar_axes(ax)
        else:
            for spine in ax.spines.values():
                spine.set_visible(False)

        # Typography on title & axis labels
        self._style_axes_text(ax, fonts, is_donut=chart_info["has_donut"])

        # Ticks
        if not is_3d and ax.axison:
            ax.tick_params(
                axis="both",
                which="both",
                length=0,
                colors=TOKENS.text_secondary,
                labelsize=TOKENS.tick_size_pt,
                pad=6,
            )
            for lbl in ax.get_xticklabels() + ax.get_yticklabels():
                lbl.set_fontfamily(fonts)
                lbl.set_color(TOKENS.text_secondary)

        # Gridlines (after detecting chart types)
        if not is_3d and not is_polar:
            self._apply_gridlines(ax, chart_info, is_twin=is_twin)

        # Chart-specific element styling
        series_used = 0
        if chart_info["has_donut"] or chart_info["has_pie"]:
            series_used += self._style_pies_and_donuts(ax, fonts)

        if chart_info["has_bars"]:
            series_used += self._style_bars(ax, chart_info, series_offset + series_used, fonts)

        if chart_info["has_heatmap"] or chart_info["colormapped_polys"] or chart_info["contour_sets"]:
            series_used += self._style_heatmaps(ax, fonts)

        if chart_info["has_network"]:
            series_used += self._style_network(ax, fonts)

        if chart_info["has_lines"]:
            series_used += self._style_lines(ax, chart_info, series_offset + series_used)

        if chart_info["errorbar_containers"] or chart_info["stem_containers"]:
            self._style_stems_and_errorbars(ax, chart_info, series_offset)

        if chart_info["line_colls"] and not chart_info["has_network"]:
            self._style_line_collections(ax, chart_info, series_offset)

        if chart_info["has_areas"]:
            self._style_area_collections(ax, series_offset)

        if chart_info["polygons"]:
            self._style_polygons(ax, series_offset)

        if chart_info["has_violins"]:
            series_used += self._style_violins(ax, series_offset + series_used)

        if chart_info["has_scatter"]:
            series_used += self._style_scatter(ax, series_offset + series_used)

        if chart_info["has_boxes"]:
            self._style_boxplots(ax, series_offset)

        if chart_info["has_patches_geo"]:
            self._style_geo_collections(ax)

        # Style legend cleanly and sync handle colors with recolored artists
        legend = ax.get_legend()
        if legend is not None:
            self._style_legend(legend, ax=ax, series_offset=series_offset)

        return max(series_used, 1)

    def _inspect_axes_charts(self, ax: Any) -> dict[str, Any]:
        import matplotlib.collections as mcoll
        import matplotlib.container as mcont
        import matplotlib.patches as mpatches

        bar_containers = [c for c in ax.containers if isinstance(c, mcont.BarContainer)]
        errorbar_containers = [
            c for c in ax.containers if isinstance(c, mcont.ErrorbarContainer)
        ]
        stem_containers = [
            c for c in ax.containers if isinstance(c, mcont.StemContainer)
        ]
        wedges = [p for p in ax.patches if isinstance(p, mpatches.Wedge)]
        polygons = [p for p in ax.patches if isinstance(p, mpatches.Polygon)]
        loose_rects = [
            p
            for p in ax.patches
            if isinstance(p, mpatches.Rectangle)
            and p is not ax.patch
            and not any(p in c.patches for c in bar_containers)
        ]
        # Boxplot PathPatches (matplotlib >= 3.x with patch_artist=True)
        path_patches = [p for p in ax.patches if isinstance(p, mpatches.PathPatch)]
        fancy_arrows = [p for p in ax.patches if isinstance(p, mpatches.FancyArrowPatch)]

        quad_meshes = [c for c in ax.collections if isinstance(c, mcoll.QuadMesh)]
        path_colls = [c for c in ax.collections if isinstance(c, mcoll.PathCollection)]
        line_colls = [c for c in ax.collections if isinstance(c, mcoll.LineCollection)]
        all_poly_colls = [c for c in ax.collections if isinstance(c, mcoll.PolyCollection)]
        colormapped_polys = [pc for pc in all_poly_colls if pc.get_array() is not None]
        poly_colls = [pc for pc in all_poly_colls if pc.get_array() is None]
        contour_sets = [
            c for c in ax.collections if has_mro_prefix(c, "matplotlib.contour")
        ]
        patch_colls = [c for c in ax.collections if isinstance(c, mcoll.PatchCollection)]
        images = list(ax.images)

        # Distinguish bar orientation, stacked, grouped, histogram
        is_horizontal_bar = False
        is_stacked_bar = False
        is_grouped_bar = False
        is_histogram = False

        if bar_containers:
            orientations = {getattr(c, "orientation", "vertical") for c in bar_containers}
            is_horizontal_bar = orientations == {"horizontal"}
            if len(bar_containers) > 1:
                # Check if stacked (non-zero bottom/left on any container) or grouped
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

        has_donut = any(
            w.width is not None and w.width < w.r * 0.98 for w in wedges
        )
        has_pie = bool(wedges) and not has_donut
        has_heatmap = bool(quad_meshes) or (
            bool(images) and not bar_containers and not ax.lines
        )

        # NetworkX typically produces PathCollection + (LineCollection or FancyArrowPatch) with axison=False
        has_network = (
            not ax.axison
            and bool(path_colls)
            and (bool(line_colls) or bool(fancy_arrows))
        )

        # Distinguish PolyCollection: violinplot vs fill_between / area / broken_barh
        has_violins = False
        has_areas = False
        if poly_colls:
            # Check for rectangular broken_barh / Gantt blocks (5-vertex rectangles)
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
                    # Violins occupy disjoint x-slots; KDE / stacked areas share overlapping x-domains
                    if len(extents) >= 2:
                        sorted_ext = sorted(extents, key=lambda e: e[0])
                        disjoint = all(
                            a[1] <= b[0] + (a[1] - a[0]) * 0.15
                            for a, b in zip(sorted_ext, sorted_ext[1:])
                        )
                        if disjoint:
                            has_violins = True
                        else:
                            has_areas = True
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

    def _style_axes_text(self, ax: Any, fonts: list[str], is_donut: bool = False) -> None:
        title_txt = ax.get_title()
        if title_txt:
            ax.title.set_color(TOKENS.text_primary)
            ax.title.set_fontfamily(fonts)
            ax.title.set_fontsize(TOKENS.title_size_pt)
            ax.title.set_fontweight("bold")
            ax.title.set_ha("left")
            ax.title.set_x(0.0)
            ax.title.set_y(1.02)

        for t_attr in ("_left_title", "_right_title"):
            t_obj = getattr(ax, t_attr, None)
            if t_obj is not None and t_obj.get_text():
                t_obj.set_color(TOKENS.text_primary)
                t_obj.set_fontfamily(fonts)
                t_obj.set_fontsize(TOKENS.title_size_pt)
                t_obj.set_fontweight("bold")

        for label_obj in (ax.xaxis.label, ax.yaxis.label):
            if label_obj.get_text():
                label_obj.set_color(TOKENS.text_secondary)
                label_obj.set_fontfamily(fonts)
                label_obj.set_fontsize(TOKENS.axis_label_size_pt)

        for txt in ax.texts:
            txt.set_fontfamily(fonts)
            if _is_default_or_unassigned(txt.get_color()) or _color_to_hex(txt.get_color()) == "#000000":
                txt.set_color(TOKENS.text_secondary)

    def _apply_gridlines(
        self, ax: Any, info: dict[str, Any], is_twin: bool = False
    ) -> None:
        if (
            info["has_pie"]
            or info["has_donut"]
            or info["has_heatmap"]
            or info["has_network"]
            or info["is_horizontal_bar"]
            or not ax.axison
        ):
            ax.grid(False)
            return

        if is_twin:
            # Twin axis avoids overlapping duplicate gridlines
            ax.grid(False)
            return

        ax.set_axisbelow(True)
        ax.xaxis.grid(False)
        ax.yaxis.grid(
            True,
            color=TOKENS.gridline,
            linewidth=TOKENS.gridline_width_px,
            linestyle="-",
        )

    def _style_3d_axes(self, ax: Any) -> None:
        pane_rgba = hex_to_rgba(TOKENS.surface, 1.0)
        edge_rgba = hex_to_rgba(TOKENS.gridline, 1.0)
        for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
            try:
                axis.pane.set_facecolor(pane_rgba)
                axis.pane.set_edgecolor(edge_rgba)
                axis._axinfo["grid"]["color"] = edge_rgba
                axis._axinfo["grid"]["linewidth"] = 0.8
            except Exception:
                pass
        ax.tick_params(colors=TOKENS.text_secondary, labelsize=TOKENS.tick_size_pt)

    def _style_polar_axes(self, ax: Any) -> None:
        ax.set_facecolor(TOKENS.surface)
        for spine in ax.spines.values():
            spine.set_edgecolor(TOKENS.gridline)
            spine.set_linewidth(1.0)
        ax.grid(True, color=TOKENS.gridline, linewidth=0.9)
        ax.tick_params(colors=TOKENS.text_secondary, labelsize=TOKENS.tick_size_pt)

    def _style_bars(
        self,
        ax: Any,
        info: dict[str, Any],
        series_offset: int,
        fonts: list[str],
    ) -> int:
        containers = info["bar_containers"]
        is_horiz = info["is_horizontal_bar"]
        is_stacked = info["is_stacked_bar"]
        is_hist = info["is_histogram"]

        for idx, container in enumerate(containers):
            rects = list(container.patches)
            if not rects:
                continue

            # Inspect existing colors to preserve semantic encoding (e.g. pos/neg or custom)
            hexes = [_color_to_hex(r.get_facecolor()) for r in rects]
            distinct = {h for h in hexes if h is not None}
            all_default = all(_is_default_or_unassigned(r.get_facecolor()) for r in rects)

            if len(distinct) == 1 and all_default:
                color = series_color(series_offset + idx)
                for r in rects:
                    r.set_facecolor(color)
                    if is_hist:
                        r.set_edgecolor(TOKENS.surface)
                        r.set_linewidth(1.2)
                    else:
                        r.set_edgecolor("none")
                        r.set_linewidth(0.0)
            elif len(distinct) > 1 and all_default:
                # Re-map default categorical palette (e.g. Seaborn barplot)
                mapping = {
                    h: series_color(series_offset + i)
                    for i, h in enumerate(dict.fromkeys(h for h in hexes if h))
                }
                for r, h in zip(rects, hexes):
                    if h and h in mapping:
                        r.set_facecolor(mapping[h])
                    r.set_edgecolor(TOKENS.surface if is_hist else "none")
                    r.set_linewidth(1.2 if is_hist else 0.0)
            else:
                # User specified custom/semantic colors — preserve facecolor!
                for r in rects:
                    if is_hist:
                        r.set_edgecolor(TOKENS.surface)
                        r.set_linewidth(1.2)
                    elif _is_default_or_unassigned(r.get_edgecolor()):
                        r.set_edgecolor("none")

            # Apply rounded corner clip on non-stacked, non-histogram bars (reference spec rx=3)
            if not is_stacked and not is_hist:
                for r in rects:
                    r.set_clip_path(_build_rounded_clip(r, ax, radius_pt=3.0))

        # Horizontal single-series bar: add clean value labels if none exist & bar count is readable
        if (
            is_horiz
            and len(containers) == 1
            and not is_stacked
            and 1 <= len(containers[0].patches) <= 15
            and not ax.texts
        ):
            rects = list(containers[0].patches)
            widths = [abs(r.get_width()) for r in rects]
            max_w = max(widths) if widths else 1.0
            if max_w > 0:
                offset = max_w * 0.02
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
                        fontsize=TOKENS.tick_size_pt,
                        color=TOKENS.text_secondary,
                        fontfamily=fonts,
                    )
                    setattr(txt, "_satyart_added", True)
                # Ensure limits accommodate the value labels cleanly
                xlim = ax.get_xlim()
                min_tip = min(r.get_x() + r.get_width() for r in rects)
                max_tip = max(r.get_x() + r.get_width() for r in rects)
                new_lo = min(xlim[0], min_tip - max_w * 0.14) if min_tip < 0 else xlim[0]
                new_hi = max(xlim[1], max_tip + max_w * 0.14) if max_tip > xlim[1] * 0.88 else xlim[1]
                if new_lo != xlim[0] or new_hi != xlim[1]:
                    ax.set_xlim(new_lo, new_hi)

        return len(containers)

    def _style_lines(
        self, ax: Any, info: dict[str, Any], series_offset: int
    ) -> int:
        lines = list(ax.lines)
        if not lines:
            return 0

        # Avoid overriding lines inside errorbar containers improperly
        eb_data_lines = {
            c.lines[0] for c in info["errorbar_containers"] if c.lines and c.lines[0]
        }

        styled_count = 0
        for idx, line in enumerate(lines):
            cur_color = line.get_color()
            if _is_default_or_unassigned(cur_color):
                target_color = _remap_color(cur_color, offset=series_offset, fallback_idx=styled_count)
                line.set_color(target_color)
            else:
                target_color = _color_to_hex(cur_color) or TOKENS.purple

            # Skip ultra-thin reference / axhline / axvline / grid helpers unless primary
            xdata = line.get_xdata()
            n_pts = len(xdata) if xdata is not None else 0

            if line.get_linewidth() <= 2.2:
                line.set_linewidth(TOKENS.line_width_pt)
            line.set_solid_capstyle("round")
            line.set_solid_joinstyle("round")

            # Marker styling
            marker = line.get_marker()
            has_marker = marker not in ("None", "none", "", None)
            drawstyle = line.get_drawstyle() or "default"
            if has_marker:
                line.set_markerfacecolor(target_color)
                line.set_markeredgecolor(target_color)
                line.set_markeredgewidth(0.0)
                if line.get_markersize() <= 6.5:
                    line.set_markersize(TOKENS.line_marker_size_pt)
            elif (
                line not in eb_data_lines
                and drawstyle == "default"
                and 3 <= n_pts <= 20
                and styled_count == 0
                and len(lines) <= 2
            ):
                # Discrete short series primary line matches reference Line/Area dots
                line.set_marker("o")
                line.set_markersize(TOKENS.line_marker_size_pt)
                line.set_markerfacecolor(target_color)
                line.set_markeredgecolor(target_color)
                line.set_markeredgewidth(0.0)

            styled_count += 1

        return styled_count

    def _style_stems_and_errorbars(
        self, ax: Any, info: dict[str, Any], series_offset: int
    ) -> None:
        for idx, eb in enumerate(info["errorbar_containers"]):
            data_line, caplines, barlinecols = eb.lines
            col = (
                _color_to_hex(data_line.get_color())
                if data_line is not None
                else series_color(series_offset + idx)
            ) or series_color(series_offset + idx)
            for cap in caplines:
                if _is_default_or_unassigned(cap.get_color()):
                    cap.set_color(col)
            for lc in barlinecols:
                fcs = lc.get_colors()
                if len(fcs) == 0 or all(_is_default_or_unassigned(c) for c in fcs):
                    lc.set_color(col)
                lc.set_linewidth(1.6)

        for idx, st in enumerate(info["stem_containers"]):
            col = series_color(series_offset + idx)
            if st.markerline is not None and _is_default_or_unassigned(st.markerline.get_color()):
                st.markerline.set_color(col)
                st.markerline.set_markerfacecolor(col)
                st.markerline.set_markeredgecolor(col)
                st.markerline.set_markersize(7.0)
            if st.stemlines is not None:
                fcs = st.stemlines.get_colors()
                if len(fcs) == 0 or all(_is_default_or_unassigned(c) for c in fcs):
                    st.stemlines.set_color(col)
                st.stemlines.set_linewidth(2.0)
            if st.baseline is not None and _is_default_or_unassigned(st.baseline.get_color()):
                st.baseline.set_color(TOKENS.gridline)
                st.baseline.set_linewidth(1.0)

    def _style_polygons(self, ax: Any, series_offset: int) -> None:
        import matplotlib.patches as mpatches

        poly_idx = 0
        for p in ax.patches:
            if not isinstance(p, mpatches.Polygon) or isinstance(p, mpatches.Wedge):
                continue
            if _is_default_or_unassigned(p.get_facecolor()):
                col = series_color(series_offset + poly_idx)
                p.set_facecolor(hex_to_rgba(col, TOKENS.area_fill_alpha))
                if _is_default_or_unassigned(p.get_edgecolor()):
                    p.set_edgecolor(col)
                poly_idx += 1

    def _style_line_collections(
        self, ax: Any, info: dict[str, Any], series_offset: int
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
                # Violin summary bars (cbars/cmins/cmaxes) share the violin's primary color
                target_idx = series_offset if info["has_violins"] else series_offset + idx
                lc.set_color(series_color(target_idx))
                if not info["has_violins"]:
                    idx += 1
            lc.set_linewidth(1.8)
            lc.set_capstyle("round")

        # Style streamplot / vector arrowheads on Cartesian axes
        for arrow in info["fancy_arrows"]:
            if isinstance(arrow, mpatches.FancyArrowPatch):
                if _is_default_or_unassigned(arrow.get_facecolor()) or _is_default_or_unassigned(
                    arrow.get_edgecolor()
                ):
                    col = series_color(series_offset)
                    arrow.set_facecolor(col)
                    arrow.set_edgecolor(col)

    def _style_area_collections(self, ax: Any, series_offset: int) -> None:
        import matplotlib.collections as mcoll

        poly_colls = [
            c
            for c in ax.collections
            if isinstance(c, mcoll.PolyCollection) and c.get_array() is None
        ]
        lines = list(ax.lines)
        for idx, pc in enumerate(poly_colls):
            fcs = pc.get_facecolor()
            default_fc = len(fcs) == 0 or all(_is_default_or_unassigned(fc) for fc in fcs)
            is_rect_block = all(len(p.vertices) == 5 for p in pc.get_paths()) if pc.get_paths() else False
            if default_fc:
                if fcs is not None and len(fcs):
                    base_hex = _remap_color(fcs[0], offset=series_offset, fallback_idx=idx)
                elif idx < len(lines):
                    base_hex = _color_to_hex(lines[idx].get_color()) or series_color(
                        series_offset + idx
                    )
                else:
                    base_hex = series_color(series_offset + idx)
                # Detect smooth filled density curve (e.g. sns.kdeplot(fill=True) without lines) vs stackplot
                is_kde_fill = (
                    not lines
                    and not is_rect_block
                    and len(poly_colls) <= 6
                    and pc.get_edgecolor() is not None
                    and len(pc.get_edgecolor()) > 0
                )
                if is_kde_fill:
                    pc.set_facecolor(hex_to_rgba(base_hex, 0.22))
                    pc.set_edgecolor(base_hex)
                    pc.set_linewidth(2.0)
                else:
                    alpha = TOKENS.area_fill_alpha if lines else (0.90 if is_rect_block else 0.78)
                    pc.set_facecolor(hex_to_rgba(base_hex, alpha))
                    pc.set_edgecolor(TOKENS.surface if is_rect_block else "none")
            elif pc.get_alpha() is None and lines:
                pc.set_alpha(TOKENS.area_fill_alpha)

    def _style_pies_and_donuts(self, ax: Any, fonts: list[str]) -> int:
        import matplotlib.patches as mpatches

        wedges = [p for p in ax.patches if isinstance(p, mpatches.Wedge)]
        if not wedges:
            return 0

        for idx, wedge in enumerate(wedges):
            if _is_default_or_unassigned(wedge.get_facecolor()):
                wedge.set_facecolor(series_color(idx))
            wedge.set_edgecolor(TOKENS.surface)
            wedge.set_linewidth(2.5)
            # Refine thick donut ring width toward reference ratio (~0.34 * r)
            if wedge.width is not None and 0.48 * wedge.r < wedge.width < wedge.r * 0.98:
                wedge.set_width(0.34 * wedge.r)

        ax.set_aspect("equal")

        # Style donut center text or slice labels cleanly
        for txt in ax.texts:
            txt.set_fontfamily(fonts)
            x, y = txt.get_position()
            if abs(x) < 0.25 and abs(y) < 0.25:
                txt.set_color(TOKENS.text_primary)
                txt.set_fontweight("bold")
                if txt.get_fontsize() < 14:
                    txt.set_fontsize(TOKENS.donut_center_size_pt)
            else:
                txt.set_color(TOKENS.text_secondary)
                txt.set_fontsize(TOKENS.tick_size_pt)

        return len(wedges)

    def _style_scatter(self, ax: Any, series_offset: int) -> int:
        import matplotlib.collections as mcoll

        path_colls = [c for c in ax.collections if isinstance(c, mcoll.PathCollection)]
        styled = 0
        for pc in path_colls:
            # Preserve colormapped numeric encodings
            if pc.get_array() is not None:
                pc.set_edgecolor("none")
                styled += 1
                continue

            fcs = pc.get_facecolor()
            all_default = len(fcs) == 0 or all(_is_default_or_unassigned(fc) for fc in fcs)
            if all_default:
                cur_fc = fcs[0] if len(fcs) else None
                color = _remap_color(cur_fc, offset=series_offset, fallback_idx=styled)
                pc.set_facecolor(hex_to_rgba(color, 0.92))
            pc.set_edgecolor("none")

            sizes = pc.get_sizes()
            if len(sizes) == 1 and sizes[0] <= 42:
                pc.set_sizes([TOKENS.scatter_marker_area_pt2])

            styled += 1
        return styled

    def _style_heatmaps(self, ax: Any, fonts: list[str]) -> int:
        import matplotlib as mpl
        import matplotlib.collections as mcoll
        import matplotlib.colors as mcolors

        satyart_seq = mcolors.LinearSegmentedColormap.from_list(
            "satyart_purple", list(HEATMAP_PALETTE)
        )
        satyart_div = mcolors.LinearSegmentedColormap.from_list(
            "satyart_diverging", list(DIVERGING_PALETTE)
        )

        mappables = (
            [c for c in ax.collections if isinstance(c, mcoll.QuadMesh)]
            + [c for c in ax.collections if isinstance(c, mcoll.PolyCollection) and c.get_array() is not None]
            + [c for c in ax.collections if has_mro_prefix(c, "matplotlib.contour") and getattr(c, "filled", True)]
            + list(ax.images)
        )

        active_default_cmap = mpl.rcParams.get("image.cmap")
        for m in mappables:
            cmap = m.get_cmap()
            cmap_name = getattr(cmap, "name", "")
            is_div = cmap_name in _DIVERGING_CMAPS
            if cmap_name in _DEFAULT_CMAPS or cmap_name == active_default_cmap:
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
            elif is_div:
                m.set_cmap(satyart_div)

            # Cell gaps for discrete categorical heatmaps
            if isinstance(m, mcoll.QuadMesh):
                try:
                    shape = m.get_coordinates().shape
                    rows, cols = shape[0] - 1, shape[1] - 1
                    if 1 <= rows <= 25 and 1 <= cols <= 25:
                        m.set_edgecolor(TOKENS.surface)
                        m.set_linewidth(2.0)
                except Exception:
                    pass

            # Ensure heatmap text annotations have high contrast against new fill luminance
            if ax.texts and m.get_array() is not None:
                norm = m.norm
                active_cmap = m.get_cmap()
                for txt in ax.texts:
                    txt.set_fontfamily(fonts)
                    try:
                        # If text parses as numeric or sits inside a cell, check cell background
                        x, y = txt.get_position()
                        arr = m.get_array()
                        if hasattr(arr, "shape") and len(arr.shape) == 2:
                            ri = int(math.floor(y))
                            ci = int(math.floor(x))
                            if 0 <= ri < arr.shape[0] and 0 <= ci < arr.shape[1]:
                                val = float(arr[ri, ci])
                                r, g, b, _ = active_cmap(norm(val))
                                lum = 0.299 * r + 0.587 * g + 0.114 * b
                                txt.set_color("#FFFFFF" if lum < 0.62 else TOKENS.text_primary)
                    except Exception:
                        pass

        return len(mappables)

    def _style_violins(self, ax: Any, series_offset: int) -> int:
        import matplotlib.collections as mcoll

        poly_colls = [
            c
            for c in ax.collections
            if isinstance(c, mcoll.PolyCollection) and c.get_array() is None
        ]
        for idx, pc in enumerate(poly_colls):
            fcs = pc.get_facecolor()
            if len(fcs) == 0 or all(_is_default_or_unassigned(fc) for fc in fcs):
                c = _remap_color(fcs[0] if len(fcs) else None, offset=series_offset, fallback_idx=idx)
                pc.set_facecolor(hex_to_rgba(c, 0.25))
                pc.set_edgecolor(c)
                pc.set_linewidth(1.8)
        return len(poly_colls)

    def _style_boxplots(self, ax: Any, series_offset: int) -> None:
        import matplotlib.patches as mpatches

        for idx, patch in enumerate(ax.patches):
            if isinstance(patch, mpatches.PathPatch):
                c = series_color(series_offset + idx)
                if _is_default_or_unassigned(patch.get_facecolor()):
                    patch.set_facecolor(hex_to_rgba(c, 0.22))
                    patch.set_edgecolor(c)
                patch.set_linewidth(1.8)

        for line in ax.lines:
            if _is_default_or_unassigned(line.get_color()):
                line.set_color(series_color(series_offset))
            line.set_linewidth(1.6)

    def _style_network(self, ax: Any, fonts: list[str]) -> int:
        import matplotlib.collections as mcoll
        import matplotlib.patches as mpatches

        for lc in ax.collections:
            if isinstance(lc, mcoll.LineCollection):
                if _is_default_or_unassigned(
                    lc.get_colors()[0] if len(lc.get_colors()) else None
                ):
                    lc.set_color("#CBD5E1")
                lc.set_linewidth(1.4)
                lc.set_alpha(0.85)

        for arrow in ax.patches:
            if isinstance(arrow, mpatches.FancyArrowPatch):
                if _is_default_or_unassigned(arrow.get_edgecolor()):
                    arrow.set_color("#94A3B8")

        for pc in ax.collections:
            if isinstance(pc, mcoll.PathCollection):
                fcs = pc.get_facecolor()
                if pc.get_array() is None and (
                    len(fcs) == 0 or all(_is_default_or_unassigned(fc) for fc in fcs)
                ):
                    pc.set_facecolor(TOKENS.purple)
                pc.set_edgecolor(TOKENS.surface)
                pc.set_linewidth(1.8)

        for txt in ax.texts:
            txt.set_fontfamily(fonts)
            txt.set_color(TOKENS.text_primary)
            txt.set_fontweight("bold")

        return 1

    def _style_geo_collections(self, ax: Any) -> None:
        import matplotlib as mpl
        import matplotlib.collections as mcoll
        import matplotlib.colors as mcolors

        satyart_seq = mcolors.LinearSegmentedColormap.from_list(
            "satyart_purple", list(HEATMAP_PALETTE)
        )
        active_default_cmap = mpl.rcParams.get("image.cmap")
        for pc in ax.collections:
            if isinstance(pc, mcoll.PatchCollection):
                if pc.get_array() is not None:
                    cname = getattr(pc.get_cmap(), "name", "")
                    if cname in _DEFAULT_CMAPS or cname == active_default_cmap:
                        pc.set_cmap(satyart_seq)
                    pc.set_edgecolor(TOKENS.surface)
                    pc.set_linewidth(0.7)
                else:
                    fcs = pc.get_facecolor()
                    if len(fcs) == 0 or all(_is_default_or_unassigned(fc) for fc in fcs):
                        pc.set_facecolor(TOKENS.area_fill_primary)
                        pc.set_edgecolor(TOKENS.purple)
                        pc.set_linewidth(0.9)

    def _style_legend(
        self, legend: Any, ax: Any | None = None, series_offset: int = 0
    ) -> None:
        import matplotlib.collections as mcoll
        import matplotlib.lines as mlines
        import matplotlib.patches as mpatches

        fonts = _resolve_installed_mpl_font()
        legend.set_frame_on(False)
        frame = legend.get_frame()
        if frame is not None:
            frame.set_facecolor("none")
            frame.set_edgecolor("none")

        # Build label -> updated artist color lookup from ax
        label_colors: dict[str, Any] = {}
        if ax is not None:
            for line in ax.lines:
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
                    fcs = pc.get_facecolor()
                    if len(fcs):
                        label_colors[lbl] = fcs[0]
            for idx, p in enumerate(ax.patches):
                lbl = p.get_label()
                if lbl and not lbl.startswith("_"):
                    label_colors[lbl] = p.get_facecolor()

        handles = _legend_handles(legend)
        texts = legend.get_texts()
        for idx, text in enumerate(texts):
            text.set_color(TOKENS.text_secondary)
            text.set_fontfamily(fonts)
            text.set_fontsize(TOKENS.legend_size_pt)

            if idx < len(handles) and handles[idx] is not None:
                h = handles[idx]
                lbl = text.get_text()
                target_col = label_colors.get(lbl)
                if target_col is None:
                    # Fallback: remap handle's existing default library color cleanly to preserve legend correspondence
                    if isinstance(h, mlines.Line2D) and _is_default_or_unassigned(h.get_color()):
                        target_col = _remap_color(h.get_color(), offset=series_offset, fallback_idx=idx)
                    elif isinstance(h, mpatches.Patch) and _is_default_or_unassigned(h.get_facecolor()):
                        target_col = _remap_color(h.get_facecolor(), offset=series_offset, fallback_idx=idx)
                    elif isinstance(h, mcoll.PathCollection):
                        fcs = h.get_facecolor()
                        if len(fcs) == 0 or all(_is_default_or_unassigned(fc) for fc in fcs):
                            target_col = _remap_color(fcs[0] if len(fcs) else None, offset=series_offset, fallback_idx=idx)

                if target_col is not None:
                    if isinstance(h, mlines.Line2D):
                        h.set_color(target_col)
                        if h.get_marker() not in ("None", "none", "", None):
                            h.set_markerfacecolor(target_col)
                            h.set_markeredgecolor(target_col)
                    elif isinstance(h, mpatches.Patch):
                        h.set_facecolor(target_col)
                        h.set_edgecolor("none")
                    elif isinstance(h, mcoll.PathCollection):
                        h.set_facecolor(target_col)
                        h.set_edgecolor("none")

        title = legend.get_title()
        if title is not None and title.get_text():
            title.set_color(TOKENS.text_primary)
            title.set_fontfamily(fonts)
            title.set_fontsize(TOKENS.legend_size_pt)
            title.set_fontweight("bold")

    def _finalize_layout(self, fig: Any, axes: list[Any]) -> None:
        # Skip tight_layout if constrained_layout is active, or non-GridSpec manual axes exist (e.g. Missingno, colorbars)
        if fig.get_constrained_layout():
            return
        all_gridspec = all(
            getattr(ax, "get_subplotspec", lambda: None)() is not None
            and getattr(ax, "get_axes_locator", lambda: None)() is None
            for ax in axes
        )
        if (
            all_gridspec
            and len(axes) <= 4
            and not any(getattr(ax, "name", "") == "3d" for ax in axes)
        ):
            import warnings

            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", UserWarning)
                    fig.tight_layout(pad=1.4)
            except Exception:
                pass
