"""Altair / Vega-Lite backend adapter (also supports Polars Altair plots)."""

from __future__ import annotations

import copy
from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.design.palette import HEATMAP_PALETTE, SIGNATURE_PALETTE
from satyart.design.tokens import TOKENS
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

    def beautify(self, target: Any) -> Any:
        if _BEAUTIFIED_CHARTS.contains(target):
            return target

        chart = copy.copy(target)

        # Apply mark-level refinements safely on single-view Chart when top-level mark is explicit
        mark_val = getattr(chart, "mark", None)
        mark_type = (
            mark_val.get("type")
            if isinstance(mark_val, dict)
            else (mark_val if isinstance(mark_val, str) else getattr(mark_val, "type", None))
        )

        # Detect horizontal bar encoding (x quantitative, y nominal/ordinal) without triggering early to_dict()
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

        # Build Vega-Lite config rules via Altair's top-level configure_* APIs
        # Preserves all data, encodings, transforms, tooltips, selections, and interactive bindings.
        chart = (
            chart.configure(
                background=TOKENS.surface,
                font=web_font_family(),
            )
            .configure_view(
                strokeWidth=0,
                fill=TOKENS.surface,
            )
            .configure_title(
                font=web_font_family(),
                fontSize=TOKENS.title_size_px,
                fontWeight=600,
                color=TOKENS.text_primary,
                subtitleFont=web_font_family(),
                subtitleFontSize=TOKENS.subtitle_size_px,
                subtitleColor=TOKENS.text_secondary,
                anchor="start",
                offset=12,
            )
            .configure_axis(
                domain=False,
                ticks=False,
                labelFont=web_font_family(),
                labelFontSize=TOKENS.tick_size_px,
                labelColor=TOKENS.text_secondary,
                labelPadding=6,
                titleFont=web_font_family(),
                titleFontSize=12,
                titleFontWeight=500,
                titleColor=TOKENS.text_secondary,
                titlePadding=10,
                gridColor=TOKENS.gridline,
                gridWidth=1,
            )
            .configure_axisX(grid=False)
            .configure_axisY(grid=(mark_type not in ("arc", "rect") and not is_horiz_bar))
            .configure_legend(
                strokeColor=None,
                fillColor=None,
                labelFont=web_font_family(),
                labelFontSize=TOKENS.legend_size_px,
                labelColor=TOKENS.text_secondary,
                titleFont=web_font_family(),
                titleFontSize=TOKENS.legend_size_px,
                titleColor=TOKENS.text_primary,
                symbolType="circle",
                symbolSize=80,
                orient="bottom",
                direction="horizontal",
            )
            .configure_range(
                category=list(SIGNATURE_PALETTE),
                heatmap=list(HEATMAP_PALETTE),
            )
            .configure_bar(
                cornerRadiusEnd=TOKENS.bar_corner_radius_px,
                color=TOKENS.purple,
            )
            .configure_line(
                strokeWidth=TOKENS.line_width_px,
                strokeCap="round",
                strokeJoin="round",
                color=TOKENS.purple,
            )
            .configure_area(
                opacity=TOKENS.area_fill_alpha,
                line={"strokeWidth": TOKENS.line_width_px, "color": TOKENS.purple},
                color=TOKENS.purple,
            )
            .configure_point(
                filled=True,
                size=55,
                opacity=0.92,
                color=TOKENS.purple,
            )
            .configure_circle(
                size=55,
                opacity=0.92,
                color=TOKENS.purple,
            )
            .configure_arc(
                stroke=TOKENS.surface,
                strokeWidth=2.5,
            )
            .configure_rect(
                cornerRadius=TOKENS.heatmap_cell_radius_px,
            )
        )

        _BEAUTIFIED_CHARTS.add(chart)
        return chart
