"""Plotly / Plotly Express backend adapter."""

from __future__ import annotations

from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.design.palette import (
    HEATMAP_PALETTE,
    SIGNATURE_PALETTE,
    hex_to_css_rgba,
    is_default_library_color,
    series_color,
)
from satyart.design.tokens import TOKENS
from satyart.design.typography import web_font_family
from satyart.exceptions import EmptyChartError
from satyart.styling import BeautifiedRegistry, has_mro_prefix

_BEAUTIFIED_FIGURES = BeautifiedRegistry()


def _is_default_plotly_color(color: Any) -> bool:
    if color is None:
        return True
    if isinstance(color, str):
        c = color.strip()
        if c.startswith("#") and len(c) in (4, 7):
            if len(c) == 4:
                c = "#" + "".join(ch * 2 for ch in c[1:])
            return is_default_library_color(c)
    return False


class PlotlyAdapter(BackendAdapter):
    """Adapter for Plotly ``Figure`` objects (including Plotly Express)."""

    name = "plotly"

    def can_handle(self, target: Any) -> bool:
        return has_mro_prefix(target, "plotly.basedatatypes")

    def beautify(self, target: Any) -> Any:
        if _BEAUTIFIED_FIGURES.contains(target):
            return target

        traces = list(getattr(target, "data", ()))
        if not traces:
            raise EmptyChartError("Cannot beautify an empty Plotly figure with no traces.")

        trace_types = {getattr(t, "type", "") for t in traces}
        is_horiz_bar = any(
            getattr(t, "type", "") == "bar" and getattr(t, "orientation", "v") == "h"
            for t in traces
        )
        is_cartesian = bool(trace_types - {"pie", "sunburst", "treemap", "icicle", "funnelarea", "indicator"})
        is_heatmap_only = trace_types <= {"heatmap", "heatmapgl"}
        bar_traces = [t for t in traces if getattr(t, "type", "") == "bar"]
        is_stacked = len(bar_traces) > 1 and getattr(target.layout, "barmode", None) in (
            "stack",
            "relative",
        )

        # Universal layout styling (preserves user title text, hovermode, and data)
        target.update_layout(
            paper_bgcolor=TOKENS.surface,
            plot_bgcolor=TOKENS.surface,
            colorway=list(SIGNATURE_PALETTE),
            font=dict(
                family=web_font_family(),
                size=TOKENS.tick_size_px,
                color=TOKENS.text_secondary,
            ),
            legend=dict(
                bgcolor="rgba(0,0,0,0)",
                borderwidth=0,
                font=dict(
                    family=web_font_family(),
                    size=TOKENS.legend_size_px,
                    color=TOKENS.text_secondary,
                ),
            ),
        )

        # Style title without overwriting existing title text or custom coordinates
        title_obj = getattr(target.layout, "title", None)
        if title_obj is not None and getattr(title_obj, "text", None):
            target.update_layout(
                title_font=dict(
                    family=web_font_family(),
                    size=TOKENS.title_size_px,
                    color=TOKENS.text_primary,
                )
            )

        if is_cartesian:
            show_y_grid = not is_horiz_bar and not is_heatmap_only
            xaxis_updates = dict(
                showline=False,
                zeroline=False,
                showgrid=False,
                ticks="",
                tickfont=dict(
                    family=web_font_family(),
                    size=TOKENS.tick_size_px,
                    color=TOKENS.text_secondary,
                ),
                title_font=dict(
                    family=web_font_family(),
                    size=13,
                    color=TOKENS.text_secondary,
                ),
            )
            yaxis_updates = dict(
                showline=False,
                zeroline=False,
                showgrid=show_y_grid,
                gridcolor=TOKENS.gridline,
                gridwidth=1,
                ticks="",
                tickfont=dict(
                    family=web_font_family(),
                    size=TOKENS.tick_size_px,
                    color=TOKENS.text_secondary,
                ),
                title_font=dict(
                    family=web_font_family(),
                    size=13,
                    color=TOKENS.text_secondary,
                ),
            )
            target.update_xaxes(**xaxis_updates)
            target.update_yaxes(**yaxis_updates)

        if any(getattr(t, "type", "") in ("scatterpolar", "barpolar") for t in traces):
            target.update_layout(
                polar=dict(
                    bgcolor=TOKENS.surface,
                    radialaxis=dict(
                        gridcolor=TOKENS.gridline,
                        linecolor=TOKENS.gridline,
                        tickfont=dict(color=TOKENS.text_secondary, size=TOKENS.tick_size_px),
                    ),
                    angularaxis=dict(
                        gridcolor=TOKENS.gridline,
                        linecolor=TOKENS.gridline,
                        tickfont=dict(color=TOKENS.text_secondary, size=TOKENS.tick_size_px),
                    ),
                )
            )

        # Trace-level styling
        satyart_colorscale = [
            [idx / (len(HEATMAP_PALETTE) - 1), col]
            for idx, col in enumerate(HEATMAP_PALETTE)
        ]

        for idx, trace in enumerate(traces):
            ttype = getattr(trace, "type", "")
            default_col = series_color(idx)

            if ttype == "bar":
                marker = getattr(trace, "marker", None)
                cur_col = getattr(marker, "color", None) if marker else None
                updates: dict[str, Any] = {
                    "marker_line_width": 0,
                }
                if _is_default_plotly_color(cur_col):
                    updates["marker_color"] = default_col
                if not is_stacked:
                    updates["marker_cornerradius"] = TOKENS.bar_corner_radius_px
                trace.update(**updates)

            elif ttype in ("scatter", "scattergl"):
                mode = getattr(trace, "mode", None) or "lines"
                line_obj = getattr(trace, "line", None)
                marker_obj = getattr(trace, "marker", None)
                cur_line_col = getattr(line_obj, "color", None) if line_obj else None
                cur_mark_col = getattr(marker_obj, "color", None) if marker_obj else None

                chosen = (
                    cur_line_col
                    if (cur_line_col and not _is_default_plotly_color(cur_line_col))
                    else (
                        cur_mark_col
                        if (cur_mark_col and not _is_default_plotly_color(cur_mark_col))
                        else default_col
                    )
                )

                updates = {}
                if "lines" in mode:
                    updates["line_width"] = TOKENS.line_width_px
                    if _is_default_plotly_color(cur_line_col):
                        updates["line_color"] = chosen
                if "markers" in mode:
                    # Only standardize uniform default marker size (preserve Bubble size arrays!)
                    cur_size = getattr(marker_obj, "size", None) if marker_obj else None
                    if cur_size is None:
                        updates["marker_size"] = 8
                    if _is_default_plotly_color(cur_mark_col) and getattr(marker_obj, "colorscale", None) is None:
                        updates["marker_color"] = chosen
                    updates["marker_line_width"] = 0

                fill_mode = getattr(trace, "fill", None)
                if fill_mode in ("tozeroy", "tonexty", "toself") and getattr(trace, "fillcolor", None) is None:
                    base_hex = chosen if isinstance(chosen, str) and chosen.startswith("#") else default_col
                    updates["fillcolor"] = hex_to_css_rgba(base_hex, TOKENS.area_fill_alpha)

                if updates:
                    trace.update(**updates)

            elif ttype == "pie":
                marker = getattr(trace, "marker", None)
                cur_colors = getattr(marker, "colors", None) if marker else None
                updates = {
                    "marker_line_color": TOKENS.surface,
                    "marker_line_width": 2.5,
                }
                if not cur_colors:
                    updates["marker_colors"] = list(SIGNATURE_PALETTE)
                trace.update(**updates)

            elif ttype in ("heatmap", "heatmapgl"):
                cur_cs = getattr(trace, "colorscale", None)
                updates = {}
                if cur_cs is None or getattr(trace, "autocolorscale", False):
                    updates["colorscale"] = satyart_colorscale
                    updates["autocolorscale"] = False
                z = getattr(trace, "z", None)
                if z is not None and len(z) <= 25:
                    updates.setdefault("xgap", 3)
                    updates.setdefault("ygap", 3)
                if updates:
                    trace.update(**updates)

            elif ttype in ("box", "violin"):
                cur_col = getattr(getattr(trace, "line", None), "color", None)
                chosen = cur_col if (cur_col and not _is_default_plotly_color(cur_col)) else default_col
                updates = {
                    "line_width": 2,
                    "line_color": chosen,
                }
                if getattr(trace, "fillcolor", None) is None and isinstance(chosen, str) and chosen.startswith("#"):
                    updates["fillcolor"] = hex_to_css_rgba(chosen, 0.22)
                trace.update(**updates)

            elif ttype == "histogram":
                marker = getattr(trace, "marker", None)
                cur_col = getattr(marker, "color", None) if marker else None
                updates = {
                    "marker_line_color": TOKENS.surface,
                    "marker_line_width": 1.2,
                }
                if _is_default_plotly_color(cur_col):
                    updates["marker_color"] = default_col
                trace.update(**updates)

            elif ttype in ("treemap", "sunburst", "icicle"):
                trace.update(marker_line_color=TOKENS.surface, marker_line_width=1.5)

            elif ttype in ("funnel", "funnelarea"):
                marker = getattr(trace, "marker", None)
                cur_col = getattr(marker, "color", None) if marker else None
                updates = {"marker_line_color": TOKENS.surface, "marker_line_width": 1.5}
                if _is_default_plotly_color(cur_col):
                    updates["marker_color"] = default_col
                trace.update(**updates)

            elif ttype == "waterfall":
                trace.update(
                    increasing_marker_color=TOKENS.teal,
                    decreasing_marker_color=TOKENS.coral,
                    totals_marker_color=TOKENS.purple,
                    connector_line_color=TOKENS.gridline,
                )

            elif ttype == "sankey":
                trace.update(
                    node=dict(
                        pad=14,
                        thickness=18,
                        line=dict(color=TOKENS.surface, width=1.0),
                    )
                )

            elif ttype == "indicator":
                trace.update(
                    title_font=dict(color=TOKENS.text_secondary, family=web_font_family()),
                    number_font=dict(color=TOKENS.text_primary, family=web_font_family()),
                )

        _BEAUTIFIED_FIGURES.add(target)
        return target
