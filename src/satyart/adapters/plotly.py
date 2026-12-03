"""Plotly / Plotly Express backend adapter."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.design.palette import (
    hex_to_css_rgba,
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

_BEAUTIFIED_FIGURES = BeautifiedRegistry()

_SATYART_HEATMAP_STOPS = {
    tuple(col.upper() for col in tok.heatmap_stops) for tok in STYLE_TOKENS.values()
} | {
    tuple(col.upper() for col in tok.diverging_stops) for tok in STYLE_TOKENS.values()
}


def _normalize_hex(color: Any) -> str | None:
    if not isinstance(color, str):
        return None
    c = color.strip()
    if c.startswith("#") and len(c) == 4:
        c = "#" + "".join(ch * 2 for ch in c[1:])
    if c.startswith("#") and len(c) == 7:
        return c.upper()
    return None


def _is_default_plotly_color(color: Any) -> bool:
    if color is None:
        return True
    hx = _normalize_hex(color)
    if hx is not None:
        return is_default_library_color(hx)
    return False


_DEFAULT_PLOTLY_COLORSCALE_STOPS = frozenset(
    {
        "#0D0887",  # Plotly default Plasma start
        "#F0F921",  # Plotly default Plasma end
        "#440154",  # Viridis start
        "#FDE725",  # Viridis end
        "#000004",  # Inferno/Magma start
        "#2A788E",
    }
)


def _is_satyart_or_default_colorscale(colorscale: Any, *, autocolorscale: Any = False) -> bool:
    if colorscale is None or autocolorscale:
        return True
    if not isinstance(colorscale, (list, tuple)) or not colorscale:
        return False
    cols = tuple(
        (_normalize_hex(item[1]) or str(item[1]).strip().upper())
        for item in colorscale
        if isinstance(item, (list, tuple)) and len(item) == 2
    )
    if cols in _SATYART_HEATMAP_STOPS:
        return True
    if cols and (cols[0] in _DEFAULT_PLOTLY_COLORSCALE_STOPS or cols[-1] in _DEFAULT_PLOTLY_COLORSCALE_STOPS):
        return True
    return False


def _remap_plotly_color(color: Any, idx: int, style: str) -> str:
    hx = _normalize_hex(color)
    if hx is not None:
        mapped = remap_default_library_color(hx, style=style)
        if mapped is not None:
            return mapped
    return series_color(idx, style=style)


class PlotlyAdapter(BackendAdapter):
    """Adapter for Plotly ``Figure`` objects (including Plotly Express)."""

    name = "plotly"
    export_formats = ("png", "jpg", "jpeg", "svg", "pdf", "webp", "html")

    def can_handle(self, target: Any) -> bool:
        return has_mro_prefix(target, "plotly.basedatatypes")

    def export(
        self,
        target: Any,
        stage_path: Path,
        fmt: str,
        *,
        dpi: int = 300,
        transparent: bool = False,
    ) -> None:
        traces = list(getattr(target, "data", ()))
        if not traces:
            raise EmptyChartError("Cannot export an empty Plotly figure with no traces.")

        if fmt == "html":
            try:
                target.write_html(
                    str(stage_path),
                    include_plotlyjs=True,
                    full_html=True,
                )
            except Exception as exc:
                raise ExportError(f"Plotly HTML export failed: {exc}") from exc
            return

        try:
            import kaleido  # noqa: F401
        except ImportError as exc:
            raise MissingExportDependencyError(
                f"Exporting Plotly figures to '.{fmt}' requires optional `kaleido`. "
                "Install via: pip install kaleido"
            ) from exc

        import plotly.graph_objects as go

        export_fig = go.Figure(target)
        if transparent:
            export_fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
            )

        scale = 1.0 if fmt in ("svg", "pdf") else max(float(dpi) / 96.0, 0.25)
        try:
            export_fig.write_image(str(stage_path), format=fmt, scale=scale)
        except Exception as exc:
            msg = str(exc)
            if any(k in msg.lower() for k in ("kaleido", "chrome", "chromium", "browser", "choreographer")):
                raise MissingExportDependencyError(
                    f"Plotly static export to '.{fmt}' requires `kaleido` with a local Chromium/Edge/Chrome browser: {msg}"
                ) from exc
            raise ExportError(f"Plotly export to '.{fmt}' failed: {exc}") from exc

    def beautify(self, target: Any, style: StyleName = "normal") -> Any:
        tokens = resolve_style_tokens(style)
        if _BEAUTIFIED_FIGURES.contains(target, style=tokens.name):
            return target

        traces = list(getattr(target, "data", ()))
        if not traces:
            raise EmptyChartError("Cannot beautify an empty Plotly figure with no traces.")

        prev_style = _BEAUTIFIED_FIGURES.get_style(target)
        title_font = web_font_family(style=tokens.name, role="title")
        body_font = web_font_family(style=tokens.name, role="body")

        trace_types = {getattr(t, "type", "") for t in traces}
        is_horiz_bar = any(
            getattr(t, "type", "") == "bar" and getattr(t, "orientation", "v") == "h"
            for t in traces
        )
        is_cartesian = bool(
            trace_types - {"pie", "sunburst", "treemap", "icicle", "funnelarea", "indicator"}
        )
        is_heatmap_only = trace_types <= {"heatmap", "heatmapgl"}
        bar_traces = [t for t in traces if getattr(t, "type", "") == "bar"]
        is_stacked = len(bar_traces) > 1 and getattr(target.layout, "barmode", None) in (
            "stack",
            "relative",
        )

        # Universal layout styling (preserves user title text, hovermode, and data)
        fig_w = getattr(target.layout, "width", None)
        fig_h = getattr(target.layout, "height", None)
        is_compact = (
            (isinstance(fig_w, (int, float)) and fig_w <= 520)
            or (isinstance(fig_h, (int, float)) and fig_h <= 380)
        )
        legend_size = max(tokens.legend_size_px - 1, 10) if is_compact else tokens.legend_size_px

        target.update_layout(
            paper_bgcolor=tokens.figure_bg,
            plot_bgcolor=tokens.surface,
            colorway=list(tokens.series_palette),
            font=dict(
                family=body_font,
                size=tokens.tick_size_px,
                color=tokens.text_secondary,
            ),
            legend=dict(
                bgcolor="rgba(0,0,0,0)",
                borderwidth=0,
                itemsizing="constant",
                tracegroupgap=4 if is_compact else 8,
                itemwidth=28 if is_compact else 30,
                font=dict(
                    family=body_font,
                    size=legend_size,
                    color=tokens.text_secondary,
                ),
            ),
        )

        satyart_colorscale = [
            [idx / (len(tokens.heatmap_stops) - 1), col]
            for idx, col in enumerate(tokens.heatmap_stops)
        ]
        satyart_div_colorscale = [
            [idx / (len(tokens.diverging_stops) - 1), col]
            for idx, col in enumerate(tokens.diverging_stops)
        ]

        coloraxis = getattr(target.layout, "coloraxis", None)
        if coloraxis is not None:
            ca_cs = getattr(coloraxis, "colorscale", None)
            if _is_satyart_or_default_colorscale(
                ca_cs, autocolorscale=getattr(coloraxis, "autocolorscale", False)
            ):
                chosen_ca_cs = (
                    satyart_div_colorscale
                    if getattr(coloraxis, "cmid", None) == 0
                    else satyart_colorscale
                )
                target.update_layout(
                    coloraxis=dict(
                        colorscale=chosen_ca_cs,
                        autocolorscale=False,
                        colorbar=dict(
                            outlinewidth=0,
                            thickness=12,
                            len=0.84,
                            tickfont=dict(
                                family=body_font,
                                size=max(tokens.tick_size_px - 1, 10),
                                color=tokens.text_secondary,
                            ),
                        ),
                    )
                )

        non_stacked_area_indices = [
            i
            for i, t in enumerate(traces)
            if getattr(t, "type", "") in ("scatter", "scattergl")
            and getattr(t, "fill", None) in ("tozeroy", "tonexty")
            and not getattr(t, "stackgroup", None)
        ]
        overlapping_tozeroy_count = sum(
            1
            for i in non_stacked_area_indices
            if getattr(traces[i], "fill", None) == "tozeroy"
        )

        title_obj = getattr(target.layout, "title", None)
        if title_obj is not None and getattr(title_obj, "text", None):
            target.update_layout(
                title_font=dict(
                    family=title_font,
                    size=tokens.title_size_px,
                    color=tokens.text_primary,
                )
            )

        if is_cartesian:
            show_y_grid = not is_horiz_bar and not is_heatmap_only
            show_x_grid = is_horiz_bar
            xaxis_updates = dict(
                showline=False,
                zeroline=is_horiz_bar and not is_heatmap_only,
                zerolinecolor=tokens.baseline_color,
                zerolinewidth=tokens.baseline_width_pt,
                showgrid=show_x_grid,
                gridcolor=tokens.gridline,
                gridwidth=1,
                griddash="dot",
                ticks="",
                tickfont=dict(
                    family=body_font,
                    size=tokens.tick_size_px,
                    color=tokens.text_secondary,
                ),
                title_font=dict(
                    family=body_font,
                    size=12,
                    color=tokens.text_secondary,
                ),
            )
            yaxis_updates = dict(
                showline=False,
                zeroline=(not is_horiz_bar and not is_heatmap_only),
                zerolinecolor=tokens.baseline_color,
                zerolinewidth=tokens.baseline_width_pt,
                showgrid=show_y_grid,
                gridcolor=tokens.gridline,
                gridwidth=1,
                griddash="dot",
                ticks="",
                tickfont=dict(
                    family=body_font,
                    size=tokens.tick_size_px,
                    color=tokens.text_secondary,
                ),
                title_font=dict(
                    family=body_font,
                    size=12,
                    color=tokens.text_secondary,
                ),
            )
            target.update_xaxes(**xaxis_updates)
            target.update_yaxes(**yaxis_updates)

        if any(getattr(t, "type", "") in ("scatterpolar", "barpolar") for t in traces):
            target.update_layout(
                polar=dict(
                    bgcolor=tokens.surface,
                    radialaxis=dict(
                        gridcolor=tokens.gridline,
                        griddash="dot",
                        linecolor=tokens.gridline,
                        tickfont=dict(color=tokens.text_secondary, size=tokens.tick_size_px),
                    ),
                    angularaxis=dict(
                        gridcolor=tokens.gridline,
                        griddash="dot",
                        linecolor=tokens.gridline,
                        tickfont=dict(color=tokens.text_secondary, size=tokens.tick_size_px),
                    ),
                )
            )

        tozeroy_seen = 0
        for idx, trace in enumerate(traces):
            ttype = getattr(trace, "type", "")
            default_col = series_color(idx, style=tokens.name)

            if ttype == "bar":
                marker = getattr(trace, "marker", None)
                cur_col = getattr(marker, "color", None) if marker else None
                updates: dict[str, Any] = {
                    "marker_line_width": 0,
                }
                if _is_default_plotly_color(cur_col):
                    updates["marker_color"] = _remap_plotly_color(cur_col, idx, tokens.name)
                if not is_stacked:
                    updates["marker_cornerradius"] = tokens.bar_corner_radius_px
                else:
                    updates["marker_cornerradius"] = 0
                    updates["marker_line_color"] = tokens.surface
                    updates["marker_line_width"] = 1.2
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
                        else _remap_plotly_color(cur_line_col or cur_mark_col, idx, tokens.name)
                    )
                )

                updates = {}
                if "lines" in mode:
                    updates["line_width"] = tokens.line_width_px
                    if _is_default_plotly_color(cur_line_col):
                        updates["line_color"] = chosen
                if "markers" in mode:
                    cur_size = getattr(marker_obj, "size", None) if marker_obj else None
                    if cur_size is None:
                        updates["marker_size"] = 8
                    if _is_default_plotly_color(cur_mark_col) and getattr(marker_obj, "colorscale", None) is None:
                        updates["marker_color"] = chosen
                    updates["marker_line_color"] = tokens.surface
                    updates["marker_line_width"] = 1.2

                fill_mode = getattr(trace, "fill", None)
                cur_fill = getattr(trace, "fillcolor", None)
                is_stacked_trace = bool(getattr(trace, "stackgroup", None))
                if fill_mode in ("tozeroy", "tonexty", "toself") and (
                    cur_fill is None or prev_style is not None
                ):
                    base_hex = chosen if isinstance(chosen, str) and chosen.startswith("#") else default_col
                    if fill_mode == "tozeroy" and not is_stacked_trace:
                        fill_hex, fill_alpha = resolve_area_fill_spec(
                            base_hex,
                            tokens.surface,
                            series_index=tozeroy_seen,
                            overlapping=overlapping_tozeroy_count >= 2,
                            base_alpha=tokens.area_fill_alpha,
                        )
                        updates["fillcolor"] = hex_to_css_rgba(fill_hex, fill_alpha)
                        tozeroy_seen += 1
                    else:
                        updates["fillcolor"] = hex_to_css_rgba(
                            base_hex,
                            0.72 if is_stacked_trace else tokens.area_fill_alpha,
                        )

                if updates:
                    trace.update(**updates)

            elif ttype == "pie":
                marker = getattr(trace, "marker", None)
                cur_colors = getattr(marker, "colors", None) if marker else None
                updates = {
                    "marker_line_color": tokens.surface,
                    "marker_line_width": 2.4,
                }
                if not cur_colors or all(_is_default_plotly_color(c) for c in cur_colors):
                    updates["marker_colors"] = list(tokens.series_palette)
                trace.update(**updates)

            elif ttype in ("heatmap", "heatmapgl"):
                cur_cs = getattr(trace, "colorscale", None)
                updates = {}
                if _is_satyart_or_default_colorscale(
                    cur_cs, autocolorscale=getattr(trace, "autocolorscale", False)
                ):
                    updates["colorscale"] = (
                        satyart_div_colorscale
                        if getattr(trace, "zmid", None) == 0
                        else satyart_colorscale
                    )
                    updates["autocolorscale"] = False
                if getattr(trace, "coloraxis", None) is None and getattr(trace, "showscale", None) is not False:
                    updates["colorbar"] = dict(
                        outlinewidth=0,
                        thickness=12,
                        len=0.84,
                        tickfont=dict(
                            family=body_font,
                            size=max(tokens.tick_size_px - 1, 10),
                            color=tokens.text_secondary,
                        ),
                    )
                z = getattr(trace, "z", None)
                if z is not None and len(z) <= 25:
                    updates.setdefault("xgap", 3)
                    updates.setdefault("ygap", 3)
                if updates:
                    trace.update(**updates)

            elif ttype in ("box", "violin"):
                cur_col = getattr(getattr(trace, "line", None), "color", None)
                chosen = (
                    cur_col
                    if (cur_col and not _is_default_plotly_color(cur_col))
                    else _remap_plotly_color(cur_col, idx, tokens.name)
                )
                updates = {
                    "line_width": 2,
                    "line_color": chosen,
                }
                cur_fc = getattr(trace, "fillcolor", None)
                if (cur_fc is None or prev_style is not None) and isinstance(chosen, str) and chosen.startswith("#"):
                    updates["fillcolor"] = hex_to_css_rgba(chosen, 0.22)
                trace.update(**updates)

            elif ttype == "histogram":
                marker = getattr(trace, "marker", None)
                cur_col = getattr(marker, "color", None) if marker else None
                updates = {
                    "marker_line_color": tokens.surface,
                    "marker_line_width": 1.2,
                }
                if _is_default_plotly_color(cur_col):
                    updates["marker_color"] = _remap_plotly_color(cur_col, idx, tokens.name)
                trace.update(**updates)

            elif ttype in ("treemap", "sunburst", "icicle"):
                trace.update(marker_line_color=tokens.surface, marker_line_width=1.5)

            elif ttype in ("funnel", "funnelarea"):
                marker = getattr(trace, "marker", None)
                cur_col = getattr(marker, "color", None) if marker else None
                updates = {"marker_line_color": tokens.surface, "marker_line_width": 1.5}
                if _is_default_plotly_color(cur_col):
                    updates["marker_color"] = _remap_plotly_color(cur_col, idx, tokens.name)
                trace.update(**updates)

            elif ttype == "waterfall":
                trace.update(
                    increasing_marker_color=tokens.secondary,
                    decreasing_marker_color=tokens.primary,
                    totals_marker_color=tokens.tertiary,
                    connector_line_color=tokens.gridline,
                )

            elif ttype == "sankey":
                trace.update(
                    node=dict(
                        pad=14,
                        thickness=18,
                        line=dict(color=tokens.surface, width=1.0),
                    )
                )

            elif ttype == "indicator":
                trace.update(
                    title_font=dict(color=tokens.text_secondary, family=body_font),
                    number_font=dict(color=tokens.text_primary, family=title_font),
                )

        _BEAUTIFIED_FIGURES.add(target, style=tokens.name)
        return target
