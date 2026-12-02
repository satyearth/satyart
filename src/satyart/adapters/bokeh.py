"""Bokeh backend adapter."""

from __future__ import annotations

from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.design.palette import (
    HEATMAP_PALETTE,
    SIGNATURE_PALETTE,
    is_default_library_color,
    series_color,
)
from satyart.design.tokens import TOKENS
from satyart.design.typography import web_font_family
from satyart.styling import BeautifiedRegistry, has_mro_prefix

_BEAUTIFIED_PLOTS = BeautifiedRegistry()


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


class BokehAdapter(BackendAdapter):
    """Adapter for Bokeh ``Plot`` / ``Figure`` and ``LayoutDOM`` objects."""

    name = "bokeh"

    def can_handle(self, target: Any) -> bool:
        return has_mro_prefix(target, "bokeh.models.plots") or has_mro_prefix(
            target, "bokeh.models.layouts"
        )

    def beautify(self, target: Any) -> Any:
        plots = self._collect_plots(target)
        for plot in plots:
            if not _BEAUTIFIED_PLOTS.contains(plot):
                self._style_plot(plot)
                _BEAUTIFIED_PLOTS.add(plot)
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

    def _style_plot(self, plot: Any) -> None:
        plot.background_fill_color = TOKENS.surface
        plot.border_fill_color = TOKENS.surface
        plot.outline_line_color = None

        if getattr(plot, "title", None) is not None:
            plot.title.text_color = TOKENS.text_primary
            plot.title.text_font = web_font_family()
            plot.title.text_font_size = "18px"
            plot.title.text_font_style = "bold"

        # Inspect glyph renderers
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

        # Axes styling
        for axis in list(getattr(plot, "xaxis", [])) + list(getattr(plot, "yaxis", [])):
            axis.axis_line_color = None
            axis.major_tick_line_color = None
            axis.minor_tick_line_color = None
            axis.major_label_text_color = TOKENS.text_secondary
            axis.major_label_text_font = web_font_family()
            axis.major_label_text_font_size = f"{TOKENS.tick_size_px}px"
            axis.axis_label_text_color = TOKENS.text_secondary
            axis.axis_label_text_font = web_font_family()
            axis.axis_label_text_font_size = "12px"
            axis.axis_label_text_font_style = "normal"

        # Grid styling
        for grid in getattr(plot, "xgrid", []):
            grid.grid_line_color = None
        for grid in getattr(plot, "ygrid", []):
            if is_horiz_bar or is_pie_or_donut or is_heatmap:
                grid.grid_line_color = None
            else:
                grid.grid_line_color = TOKENS.gridline
                grid.grid_line_width = 1

        # Legend styling
        for legend in getattr(plot, "legend", []):
            legend.border_line_color = None
            legend.background_fill_alpha = 0.0
            legend.label_text_color = TOKENS.text_secondary
            legend.label_text_font = web_font_family()
            legend.label_text_font_size = f"{TOKENS.legend_size_px}px"

        # Glyph styling
        series_idx = 0
        for r in renderers:
            glyph = getattr(r, "glyph", None)
            if glyph is None:
                continue
            gtype = type(glyph).__name__
            col = series_color(series_idx)

            if gtype in ("VBar", "HBar"):
                if hasattr(glyph, "fill_color") and _is_default_bokeh_color(glyph.fill_color):
                    glyph.fill_color = col
                if hasattr(glyph, "line_color"):
                    glyph.line_color = None
                if hasattr(glyph, "border_radius"):
                    glyph.border_radius = TOKENS.bar_corner_radius_px
                series_idx += 1

            elif gtype == "Line":
                if hasattr(glyph, "line_color") and _is_default_bokeh_color(glyph.line_color):
                    glyph.line_color = col
                if hasattr(glyph, "line_width") and glyph.line_width <= 2.5:
                    glyph.line_width = TOKENS.line_width_px
                if hasattr(glyph, "line_cap"):
                    glyph.line_cap = "round"
                if hasattr(glyph, "line_join"):
                    glyph.line_join = "round"
                series_idx += 1

            elif gtype in ("Scatter", "Circle"):
                if hasattr(glyph, "fill_color") and _is_default_bokeh_color(glyph.fill_color):
                    glyph.fill_color = col
                if hasattr(glyph, "line_color") and _is_default_bokeh_color(glyph.line_color):
                    glyph.line_color = None
                if hasattr(glyph, "fill_alpha"):
                    glyph.fill_alpha = 0.92
                series_idx += 1

            elif gtype in ("VArea", "Patch"):
                if hasattr(glyph, "fill_color") and _is_default_bokeh_color(glyph.fill_color):
                    glyph.fill_color = col
                if hasattr(glyph, "fill_alpha"):
                    glyph.fill_alpha = TOKENS.area_fill_alpha
                if hasattr(glyph, "line_color") and gtype == "VArea":
                    glyph.line_color = col
                series_idx += 1

            elif gtype in ("Wedge", "AnnularWedge"):
                if hasattr(glyph, "line_color"):
                    glyph.line_color = TOKENS.surface
                if hasattr(glyph, "line_width"):
                    glyph.line_width = 2.5

            elif gtype == "Rect":
                if hasattr(glyph, "border_radius"):
                    glyph.border_radius = TOKENS.heatmap_cell_radius_px
                if hasattr(glyph, "line_color"):
                    glyph.line_color = TOKENS.surface
                    glyph.line_width = 2

        # ColorBar styling if present
        for item in list(getattr(plot, "right", [])) + list(getattr(plot, "below", [])):
            if type(item).__name__ == "ColorBar":
                item.background_fill_alpha = 0.0
                item.major_tick_line_color = None
                item.major_label_text_color = TOKENS.text_secondary
                cm = getattr(item, "color_mapper", None)
                if cm is not None and hasattr(cm, "palette"):
                    # Only replace known default Viridis palette
                    pal = list(getattr(cm, "palette", []))
                    if pal and pal[0].lower() in ("#440154", "#440256"):
                        cm.palette = list(HEATMAP_PALETTE)
