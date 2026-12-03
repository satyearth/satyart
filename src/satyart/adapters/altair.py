"""Altair / Vega-Lite backend adapter (also supports Polars Altair plots)."""

from __future__ import annotations

import copy
from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.design.tokens import StyleName, resolve_style_tokens
from satyart.design.typography import web_font_family
from satyart.styling import BeautifiedRegistry, has_mro_prefix

_BEAUTIFIED_CHARTS = BeautifiedRegistry()


class AltairAdapter(BackendAdapter):
    """Adapter for Altair / Vega-Lite charts."""

    name = "altair"

    def can_handle(self, target: Any) -> bool:
        return has_mro_prefix(target, "altair.vegalite") or (
            has_mro_prefix(target, "altair") and hasattr(target, "to_dict")
        )

    def beautify(self, target: Any, style: StyleName = "normal") -> Any:
        tokens = resolve_style_tokens(style)
        if _BEAUTIFIED_CHARTS.contains(target, style=tokens.name):
            return target

        chart = copy.copy(target)
        title_font = web_font_family(style=tokens.name, role="title")
        body_font = web_font_family(style=tokens.name, role="body")

        mark_val = getattr(chart, "mark", None)
        mark_type = (
            mark_val.get("type")
            if isinstance(mark_val, dict)
            else (mark_val if isinstance(mark_val, str) else getattr(mark_val, "type", None))
        )

        is_horiz_bar = False
        if mark_type == "bar":
            enc = getattr(chart, "encoding", None)
            if enc is not None:
                ex = getattr(enc, "x", None)
                ey = getattr(enc, "y", None)
                x_sh = str(getattr(ex, "shorthand", "") or "")
                y_sh = str(getattr(ey, "shorthand", "") or "")
                x_type = getattr(ex, "type", None)
                y_type = getattr(ey, "type", None)
                x_is_q = x_type == "quantitative" or x_sh.endswith(":Q")
                y_is_cat = y_type in ("nominal", "ordinal") or y_sh.endswith((":N", ":O"))
                if x_is_q and y_is_cat:
                    is_horiz_bar = True

        show_y_grid = (mark_type not in ("arc", "rect")) and not is_horiz_bar
        chart_w = getattr(chart, "width", None)
        chart_h = getattr(chart, "height", None)
        is_compact = (
            (isinstance(chart_w, (int, float)) and chart_w <= 360)
            or (isinstance(chart_h, (int, float)) and chart_h <= 260)
        )
        legend_size = max(tokens.legend_size_px - 1, 10) if is_compact else tokens.legend_size_px
        legend_orient = (
            "bottom"
            if (is_compact or mark_type == "arc")
            else ("top" if tokens.name == "normal" else "top-right")
        )
        area_opacity = min(tokens.area_fill_alpha, 0.16) if mark_type == "area" else tokens.area_fill_alpha

        chart = (
            chart.configure(
                background=tokens.figure_bg,
                font=body_font,
            )
            .configure_view(
                strokeWidth=0,
                fill=tokens.surface,
            )
            .configure_title(
                font=title_font,
                fontSize=tokens.title_size_px,
                fontWeight=600 if tokens.name == "premium" else 700,
                color=tokens.text_primary,
                subtitleFont=body_font,
                subtitleFontSize=tokens.subtitle_size_px,
                subtitleFontStyle="italic" if tokens.subtitle_italic else "normal",
                subtitleColor=tokens.text_muted,
                anchor="start",
                offset=12,
            )
            .configure_axis(
                domain=False,
                ticks=False,
                labelFont=body_font,
                labelFontSize=tokens.tick_size_px,
                labelColor=tokens.text_secondary,
                labelPadding=6,
                titleFont=body_font,
                titleFontSize=12,
                titleFontWeight=500,
                titleColor=tokens.text_secondary,
                titlePadding=10,
                gridColor=tokens.gridline,
                gridDash=[2, 3],
                gridWidth=1,
            )
            .configure_axisX(
                grid=is_horiz_bar,
                domain=False,
            )
            .configure_axisY(
                grid=show_y_grid,
                domain=False,
            )
            .configure_legend(
                strokeColor=None,
                fillColor=None,
                labelFont=body_font,
                labelFontSize=legend_size,
                labelColor=tokens.text_secondary,
                labelLimit=180,
                titleFont=body_font,
                titleFontSize=legend_size,
                titleColor=tokens.text_primary,
                titlePadding=6,
                columnPadding=12,
                rowPadding=6,
                offset=8,
                symbolType="circle",
                symbolSize=68 if is_compact else 76,
                gradientLength=120,
                gradientThickness=10,
                orient=legend_orient,
                direction="horizontal",
            )
            .configure_range(
                category=list(tokens.series_palette),
                heatmap=list(tokens.heatmap_stops),
            )
            .configure_bar(
                cornerRadiusEnd=tokens.bar_corner_radius_px,
                color=tokens.primary,
            )
            .configure_line(
                strokeWidth=tokens.line_width_px,
                strokeCap="round",
                strokeJoin="round",
                color=tokens.primary,
            )
            .configure_area(
                opacity=area_opacity,
                line={"strokeWidth": tokens.line_width_px, "color": tokens.primary},
                color=tokens.primary,
            )
            .configure_point(
                filled=True,
                size=55,
                opacity=0.92,
                stroke=tokens.surface,
                strokeWidth=1.2,
                color=tokens.primary,
            )
            .configure_circle(
                size=55,
                opacity=0.92,
                stroke=tokens.surface,
                strokeWidth=1.2,
                color=tokens.primary,
            )
            .configure_arc(
                stroke=tokens.surface,
                strokeWidth=2.4,
            )
            .configure_rect(
                cornerRadius=tokens.heatmap_cell_radius_px,
            )
        )

        _BEAUTIFIED_CHARTS.add(chart, style=tokens.name)
        return chart
