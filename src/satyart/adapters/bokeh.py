"""Bokeh backend adapter."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.design.palette import (
    is_default_library_color,
    remap_default_library_color,
    resolve_area_fill_spec,
    series_color,
)
from satyart.design.tokens import STYLE_TOKENS, StyleName, resolve_style_tokens
from satyart.design.typography import web_font_family
from satyart.exceptions import (
    EmptyChartError,
    ExportError,
    MissingExportDependencyError,
)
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
    export_formats = ("png", "jpg", "jpeg", "svg", "webp", "html")

    def can_handle(self, target: Any) -> bool:
        return has_mro_prefix(target, "bokeh.models.plots") or has_mro_prefix(
            target, "bokeh.models.layouts"
        )

    def export(
        self,
        target: Any,
        stage_path: Path,
        fmt: str,
        *,
        dpi: int = 300,
        transparent: bool = False,
    ) -> None:
        plots = self._collect_plots(target)
        if not plots:
            raise EmptyChartError("Cannot export an empty Bokeh layout with no plots.")

        if fmt == "html":
            from bokeh.embed import file_html
            from bokeh.resources import INLINE

            title_text = "SatyArt Chart"
            first_title = getattr(plots[0], "title", None)
            if first_title is not None and getattr(first_title, "text", None):
                title_text = str(first_title.text)
            try:
                html_str = file_html(target, INLINE, title_text)
                stage_path.write_text(html_str, encoding="utf-8")
            except Exception as exc:
                raise ExportError(f"Bokeh HTML export failed: {exc}") from exc
            return

        try:
            import selenium  # noqa: F401
        except ImportError as exc:
            raise MissingExportDependencyError(
                f"Exporting Bokeh figures to '.{fmt}' requires optional `selenium` "
                "and a browser webdriver, or use '.html' for native offline interactive export. "
                "Install selenium via: pip install selenium"
            ) from exc

        from bokeh.io import export_png, export_svg

        saved_bgs: list[tuple[Any, Any, Any]] = []
        fallback_bg = "#FFFFFF"
        try:
            first_bg = getattr(plots[0], "border_fill_color", None) or getattr(
                plots[0], "background_fill_color", None
            )
            if isinstance(first_bg, str) and first_bg.startswith("#"):
                fallback_bg = first_bg

            if transparent:
                for p in plots:
                    saved_bgs.append((p, p.background_fill_color, p.border_fill_color))
                    p.background_fill_color = None
                    p.border_fill_color = None

            if fmt == "svg":
                svgs = export_svg(target, filename=str(stage_path))
                if not stage_path.exists() and svgs:
                    stage_path.write_text(svgs[0], encoding="utf-8")
            elif fmt == "png":
                export_png(target, filename=str(stage_path))
            elif fmt in ("jpg", "jpeg", "webp"):
                import tempfile
                from satyart.export import convert_png_bytes_to_raster

                with tempfile.NamedTemporaryFile(
                    dir=stage_path.parent,
                    prefix=".satyart_bk_",
                    suffix=".png",
                    delete=False,
                ) as tmp_h:
                    tmp_png = Path(tmp_h.name)
                try:
                    export_png(target, filename=str(tmp_png))
                    png_bytes = tmp_png.read_bytes()
                finally:
                    tmp_png.unlink(missing_ok=True)
                convert_png_bytes_to_raster(
                    png_bytes,
                    stage_path,
                    fmt,
                    dpi=dpi,
                    transparent=transparent,
                    fallback_bg=fallback_bg,
                )
        except MissingExportDependencyError:
            raise
        except Exception as exc:
            msg = str(exc)
            if any(k in msg.lower() for k in ("webdriver", "geckodriver", "chromedriver", "selenium", "browser")):
                raise MissingExportDependencyError(
                    f"Bokeh static export to '.{fmt}' requires an available webdriver for Selenium: {msg}"
                ) from exc
            raise ExportError(f"Bokeh export to '.{fmt}' failed: {exc}") from exc
        finally:
            for p, bg, border_bg in saved_bgs:
                p.background_fill_color = bg
                p.border_fill_color = border_bg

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

        plot_w = getattr(plot, "width", None) or getattr(plot, "frame_width", None)
        plot_h = getattr(plot, "height", None) or getattr(plot, "frame_height", None)
        is_compact = (
            (isinstance(plot_w, (int, float)) and plot_w <= 450)
            or (isinstance(plot_h, (int, float)) and plot_h <= 350)
        )
        legend_px = max(tokens.legend_size_px - 1, 10) if is_compact else tokens.legend_size_px

        for legend in getattr(plot, "legend", []):
            legend.border_line_color = None
            legend.background_fill_alpha = 0.0
            legend.label_text_color = tokens.text_secondary
            legend.label_text_font = body_font
            legend.label_text_font_size = f"{legend_px}px"
            legend.label_standoff = 5 if is_compact else 6
            legend.spacing = 4 if is_compact else 6
            legend.padding = 4 if is_compact else 6
            legend.margin = 6 if is_compact else 8
            legend.glyph_width = 14 if is_compact else 16
            legend.glyph_height = 14 if is_compact else 16

        bar_r = max(1, round(tokens.bar_corner_radius_px))
        rect_r = max(1, round(tokens.heatmap_cell_radius_px))
        area_count = sum(
            1
            for r in renderers
            if getattr(r, "glyph", None) is not None
            and type(r.glyph).__name__ in ("VArea", "Patch")
        )
        area_idx = 0
        series_idx = 0
        detected_color_mapper = None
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
                was_auto = "satyart_area_auto" in getattr(r, "tags", [])
                cur_fc = getattr(glyph, "fill_color", None)
                if was_auto:
                    logical_col = series_color(area_idx, style=tokens.name)
                elif _is_default_bokeh_color(cur_fc):
                    logical_col = _remap_bokeh_color(cur_fc, series_idx, tokens.name)
                    if hasattr(r, "tags") and "satyart_area_auto" not in r.tags:
                        r.tags = list(r.tags) + ["satyart_area_auto"]
                else:
                    logical_col = cur_fc if isinstance(cur_fc, str) and cur_fc.startswith("#") else None

                if logical_col is not None:
                    fill_hex, fill_alpha = resolve_area_fill_spec(
                        logical_col,
                        tokens.surface,
                        series_index=area_idx,
                        overlapping=area_count >= 2,
                        base_alpha=tokens.area_fill_alpha,
                    )
                    if hasattr(glyph, "fill_color"):
                        glyph.fill_color = fill_hex
                    if hasattr(glyph, "fill_alpha"):
                        glyph.fill_alpha = fill_alpha
                    if hasattr(glyph, "line_color") and gtype == "VArea":
                        glyph.line_color = logical_col
                area_idx += 1
                series_idx += 1

            elif gtype in ("Wedge", "AnnularWedge"):
                if hasattr(glyph, "line_color"):
                    glyph.line_color = tokens.surface
                if hasattr(glyph, "line_width"):
                    glyph.line_width = 2.4

            elif gtype in ("Rect", "Image"):
                if gtype == "Rect":
                    if hasattr(glyph, "border_radius"):
                        glyph.border_radius = rect_r
                    if hasattr(glyph, "line_color"):
                        glyph.line_color = tokens.surface
                        glyph.line_width = 2
                cm = None
                fc = getattr(glyph, "fill_color", None)
                if isinstance(fc, dict) and fc.get("transform") is not None:
                    cm = fc["transform"]
                elif getattr(fc, "transform", None) is not None:
                    cm = getattr(fc, "transform", None)
                elif hasattr(glyph, "color_mapper"):
                    cm = getattr(glyph, "color_mapper", None)
                if cm is not None and hasattr(cm, "palette"):
                    detected_color_mapper = cm
                    pal = list(getattr(cm, "palette", []))
                    pal_upper = tuple(str(c).upper() for c in pal)
                    if pal and (
                        pal[0].lower() in ("#440154", "#440256")
                        or pal_upper in _SATYART_HEATMAP_LISTS
                    ):
                        cm.palette = list(tokens.heatmap_stops)

        existing_colorbars = [
            item
            for panel in ("right", "left", "below", "above")
            for item in getattr(plot, panel, [])
            if type(item).__name__ == "ColorBar"
        ]
        for item in existing_colorbars:
            item.background_fill_alpha = 0.0
            item.major_tick_line_color = None
            item.major_label_text_color = tokens.text_secondary
            item.major_label_text_font = body_font
            item.major_label_text_font_size = f"{max(tokens.tick_size_px - 1, 10)}px"
            cm = getattr(item, "color_mapper", None)
            if cm is not None and hasattr(cm, "palette"):
                pal = list(getattr(cm, "palette", []))
                pal_upper = tuple(str(c).upper() for c in pal)
                if pal and (
                    pal[0].lower() in ("#440154", "#440256")
                    or pal_upper in _SATYART_HEATMAP_LISTS
                ):
                    cm.palette = list(tokens.heatmap_stops)

        if detected_color_mapper is not None and not existing_colorbars and hasattr(plot, "add_layout"):
            try:
                from bokeh.models import ColorBar

                cb = ColorBar(
                    color_mapper=detected_color_mapper,
                    width=10,
                    padding=6,
                    background_fill_alpha=0.0,
                    major_tick_line_color=None,
                    bar_line_color=None,
                    major_label_text_color=tokens.text_secondary,
                    major_label_text_font=body_font,
                    major_label_text_font_size=f"{max(tokens.tick_size_px - 1, 10)}px",
                )
                plot.add_layout(cb, "right")
            except Exception:
                pass
