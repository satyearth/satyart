"""Bokeh backend adapter."""

from __future__ import annotations

from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.design.palette import (
    is_default_library_color,
    remap_default_library_color,
    series_color,
)
from satyart.design.tokens import STYLE_TOKENS, StyleName, resolve_style_tokens
from satyart.design.typography import web_font_family
from satyart.styling import BeautifiedRegistry, has_mro_prefix

_BEAUTIFIED_PLOTS = BeautifiedRegistry()

_SATYART_HEATMAP_LISTS = {
    tuple(col.upper() for col in tok.heatmap_stops) for tok in STYLE_TOKENS.values()
}


def _is_default_bokeh_color(color: Any) -> bool:
    if color is None:
        return True
    if isinstance(color, str):
        c = color.strip()
        if c.lower() in ("navy", "blue", "#1f77b4", "black"):
            return True
        if c.startswith("#") and len(c) == 7:
            return is_default_library_color(c)
    return False


def _remap_bokeh_color(color: Any, idx: int, style: str) -> str:
    if isinstance(color, str):
        c = color.strip()
        if c.startswith("#") and len(c) == 7:
            mapped = remap_default_library_color(c, style=style)
            if mapped is not None:
                return mapped
    return series_color(idx, style=style)


class BokehAdapter(BackendAdapter):
    """Adapter for Bokeh ``Plot`` / ``Figure`` and ``LayoutDOM`` objects."""

    name = "bokeh"

    def can_handle(self, target: Any) -> bool:
        return has_mro_prefix(target, "bokeh.models.plots") or has_mro_prefix(
            target, "bokeh.models.layouts"
        )

    def beautify(self, target: Any, style: StyleName = "normal") -> Any:
        tokens = resolve_style_tokens(style)
        plots = self._collect_plots(target)
        for plot in plots:
            if not _BEAUTIFIED_PLOTS.contains(plot, style=tokens.name):
                self._style_plot(plot, style=tokens.name)
                _BEAUTIFIED_PLOTS.add(plot, style=tokens.name)
        return target

    def _collect_plots(self, obj: Any) -> list[Any]:
        if has_mro_prefix(obj, "bokeh.models.plots"):
            return [obj]
        plots: list[Any] = []
        children = getattr(obj, "children", None)
        if isinstance(children, list):
            for child in children:
                if isinstance(child, (tuple, list)):
                    for item in child:
                        plots.extend(self._collect_plots(item))
                else:
                    plots.extend(self._collect_plots(child))
        tabs = getattr(obj, "tabs", None)
        if isinstance(tabs, list):
            for tab in tabs:
                child = getattr(tab, "child", None)
                if child is not None:
                    plots.extend(self._collect_plots(child))
        return plots

    def _style_plot(self, plot: Any, style: StyleName = "normal") -> None:
        tokens = resolve_style_tokens(style)
        title_font = web_font_family(style=tokens.name, role="title")
        body_font = web_font_family(style=tokens.name, role="body")

        plot.background_fill_color = tokens.surface
        plot.border_fill_color = tokens.figure_bg
        plot.outline_line_color = None

        if getattr(plot, "title", None) is not None:
            plot.title.text_color = tokens.text_primary
            plot.title.text_font = title_font
            plot.title.text_font_size = f"{tokens.title_size_px}px"
            plot.title.text_font_style = "bold"

        renderers = list(getattr(plot, "renderers", []))
        is_horiz_bar = False
        is_pie_or_donut = False
        is_heatmap = False

        for r in renderers:
            glyph = getattr(r, "glyph", None)
            if glyph is None:
                continue
            gtype = type(glyph).__name__
            if gtype == "HBar":
                is_horiz_bar = True
            elif gtype in ("Wedge", "AnnularWedge"):
                is_pie_or_donut = True
            elif gtype == "Rect" and not is_horiz_bar:
                is_heatmap = True

        for axis in list(getattr(plot, "xaxis", [])) + list(getattr(plot, "yaxis", [])):
            axis.axis_line_color = None
            axis.major_tick_line_color = None
            axis.minor_tick_line_color = None
            axis.major_label_text_color = tokens.text_secondary
            axis.major_label_text_font = body_font
            axis.major_label_text_font_size = f"{tokens.tick_size_px}px"
            axis.axis_label_text_color = tokens.text_secondary
            axis.axis_label_text_font = body_font
            axis.axis_label_text_font_size = "12px"
            axis.axis_label_text_font_style = "normal"

        for grid in getattr(plot, "xgrid", []):
            if is_horiz_bar:
                grid.grid_line_color = tokens.gridline
                grid.grid_line_width = 1
                grid.grid_line_dash = "dotted"
            else:
                grid.grid_line_color = None
        for grid in getattr(plot, "ygrid", []):
            if is_horiz_bar or is_pie_or_donut or is_heatmap:
                grid.grid_line_color = None
            else:
                grid.grid_line_color = tokens.gridline
                grid.grid_line_width = 1
                grid.grid_line_dash = "dotted"

        for legend in getattr(plot, "legend", []):
            legend.border_line_color = None
            legend.background_fill_alpha = 0.0
            legend.label_text_color = tokens.text_secondary
            legend.label_text_font = body_font
            legend.label_text_font_size = f"{tokens.legend_size_px}px"

        bar_r = max(1, round(tokens.bar_corner_radius_px))
        rect_r = max(1, round(tokens.heatmap_cell_radius_px))
        series_idx = 0
        for r in renderers:
            glyph = getattr(r, "glyph", None)
            if glyph is None:
                continue
            gtype = type(glyph).__name__

            if gtype in ("VBar", "HBar"):
                if hasattr(glyph, "fill_color") and _is_default_bokeh_color(glyph.fill_color):
                    glyph.fill_color = _remap_bokeh_color(glyph.fill_color, series_idx, tokens.name)
                if hasattr(glyph, "line_color"):
                    glyph.line_color = None
                if hasattr(glyph, "border_radius"):
                    glyph.border_radius = (
                        (bar_r, bar_r, 0, 0) if gtype == "VBar" else (0, bar_r, bar_r, 0)
                    )
                series_idx += 1

            elif gtype == "Line":
                if hasattr(glyph, "line_color") and _is_default_bokeh_color(glyph.line_color):
                    glyph.line_color = _remap_bokeh_color(glyph.line_color, series_idx, tokens.name)
                if hasattr(glyph, "line_width") and glyph.line_width <= 3.0:
                    glyph.line_width = tokens.line_width_px
                if hasattr(glyph, "line_cap"):
                    glyph.line_cap = "round"
                if hasattr(glyph, "line_join"):
                    glyph.line_join = "round"
                series_idx += 1

            elif gtype in ("Scatter", "Circle"):
                if hasattr(glyph, "fill_color") and _is_default_bokeh_color(glyph.fill_color):
                    glyph.fill_color = _remap_bokeh_color(glyph.fill_color, series_idx, tokens.name)
                if hasattr(glyph, "line_color"):
                    glyph.line_color = tokens.surface
                if hasattr(glyph, "fill_alpha"):
                    glyph.fill_alpha = 0.92
                series_idx += 1

            elif gtype in ("VArea", "Patch"):
                chosen_col = _remap_bokeh_color(
                    getattr(glyph, "fill_color", None), series_idx, tokens.name
                )
                if hasattr(glyph, "fill_color") and _is_default_bokeh_color(glyph.fill_color):
                    glyph.fill_color = chosen_col
                if hasattr(glyph, "fill_alpha"):
                    glyph.fill_alpha = tokens.area_fill_alpha
                if hasattr(glyph, "line_color") and gtype == "VArea":
                    glyph.line_color = chosen_col
                series_idx += 1

            elif gtype in ("Wedge", "AnnularWedge"):
                if hasattr(glyph, "line_color"):
                    glyph.line_color = tokens.surface
                if hasattr(glyph, "line_width"):
                    glyph.line_width = 2.4

            elif gtype == "Rect":
                if hasattr(glyph, "border_radius"):
                    glyph.border_radius = rect_r
                if hasattr(glyph, "line_color"):
                    glyph.line_color = tokens.surface
                    glyph.line_width = 2

        for item in list(getattr(plot, "right", [])) + list(getattr(plot, "below", [])):
            if type(item).__name__ == "ColorBar":
                item.background_fill_alpha = 0.0
                item.major_tick_line_color = None
                item.major_label_text_color = tokens.text_secondary
                cm = getattr(item, "color_mapper", None)
                if cm is not None and hasattr(cm, "palette"):
                    pal = list(getattr(cm, "palette", []))
                    pal_upper = tuple(str(c).upper() for c in pal)
                    if pal and (
                        pal[0].lower() in ("#440154", "#440256")
                        or pal_upper in _SATYART_HEATMAP_LISTS
                    ):
                        cm.palette = list(tokens.heatmap_stops)
