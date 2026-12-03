"""PyECharts backend adapter."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.design.tokens import STYLE_TOKENS, StyleName, resolve_style_tokens
from satyart.design.typography import web_font_family
from satyart.exceptions import ExportError
from satyart.styling import BeautifiedRegistry, has_mro_prefix

_BEAUTIFIED_PYECHARTS = BeautifiedRegistry()

_SATYART_HEATMAP_SET = {
    tuple(c.upper() for c in tok.heatmap_stops) for tok in STYLE_TOKENS.values()
}


def _merge_opts(existing: Any, updates: dict[str, Any]) -> dict[str, Any]:
    """Merge updates into a PyECharts dict or Opts wrapper safely."""
    if isinstance(existing, dict):
        return {**existing, **updates}
    inner = getattr(existing, "opts", None)
    if isinstance(inner, dict):
        return {**inner, **updates}
    return dict(updates)


def _get_field(obj: Any, key: str) -> Any:
    if isinstance(obj, dict):
        return obj.get(key)
    inner = getattr(obj, "opts", None)
    if isinstance(inner, dict):
        return inner.get(key)
    return None


def _set_field(obj: Any, key: str, value: Any) -> None:
    if isinstance(obj, dict):
        obj[key] = value
        return
    inner = getattr(obj, "opts", None)
    if isinstance(inner, dict):
        inner[key] = value


class PyEChartsAdapter(BackendAdapter):
    """Adapter for PyECharts chart objects."""

    name = "pyecharts"
    export_formats = ("html",)

    def can_handle(self, target: Any) -> bool:
        return (
            has_mro_prefix(target, "pyecharts")
            and hasattr(target, "options")
            and isinstance(target.options, dict)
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
        try:
            target.render(path=str(stage_path))
        except Exception as exc:
            raise ExportError(f"PyECharts HTML export failed: {exc}") from exc

    def beautify(self, target: Any, style: StyleName = "normal") -> Any:
        tokens = resolve_style_tokens(style)
        if _BEAUTIFIED_PYECHARTS.contains(target, style=tokens.name):
            return target

        title_font = web_font_family(style=tokens.name, role="title")
        body_font = web_font_family(style=tokens.name, role="body")

        opts = target.options
        opts["backgroundColor"] = tokens.surface
        opts["color"] = list(tokens.series_palette)

        titles = opts.get("title")
        if isinstance(titles, list):
            for t in titles:
                _set_field(
                    t,
                    "textStyle",
                    _merge_opts(
                        _get_field(t, "textStyle"),
                        {
                            "color": tokens.text_primary,
                            "fontFamily": title_font,
                            "fontSize": tokens.title_size_px,
                            "fontWeight": 600 if tokens.name == "premium" else 700,
                        },
                    ),
                )
                _set_field(
                    t,
                    "subtextStyle",
                    _merge_opts(
                        _get_field(t, "subtextStyle"),
                        {
                            "color": tokens.text_muted,
                            "fontFamily": body_font,
                            "fontSize": tokens.subtitle_size_px,
                            "fontStyle": "italic" if tokens.subtitle_italic else "normal",
                        },
                    ),
                )

        series_list = opts.get("series") if isinstance(opts.get("series"), list) else []
        is_pie_only = bool(series_list) and all(
            _get_field(s, "type") == "pie" for s in series_list
        )
        has_pie_or_donut = any(_get_field(s, "type") == "pie" for s in series_list)
        y_axes = opts.get("yAxis") if isinstance(opts.get("yAxis"), list) else []
        is_horiz_bar = any(_get_field(ax, "type") == "category" for ax in y_axes)

        legends = opts.get("legend")
        if isinstance(legends, list):
            for leg in legends:
                if has_pie_or_donut or _get_field(leg, "icon") is None:
                    _set_field(leg, "icon", "circle")
                if _get_field(leg, "itemWidth") is None or has_pie_or_donut:
                    _set_field(leg, "itemWidth", 9)
                if _get_field(leg, "itemHeight") is None or has_pie_or_donut:
                    _set_field(leg, "itemHeight", 9)
                if _get_field(leg, "itemGap") is None:
                    _set_field(leg, "itemGap", 14)
                _set_field(
                    leg,
                    "textStyle",
                    _merge_opts(
                        _get_field(leg, "textStyle"),
                        {
                            "color": tokens.text_secondary,
                            "fontFamily": body_font,
                            "fontSize": tokens.legend_size_px,
                        },
                    ),
                )

        if not is_pie_only:
            for axis_key, is_y in (("xAxis", False), ("yAxis", True)):
                axes = opts.get(axis_key)
                if isinstance(axes, list):
                    show_grid = is_y if not is_horiz_bar else (not is_y)
                    for ax in axes:
                        _set_field(ax, "axisLine", {"show": False})
                        _set_field(ax, "axisTick", {"show": False})
                        _set_field(
                            ax,
                            "axisLabel",
                            _merge_opts(
                                _get_field(ax, "axisLabel"),
                                {
                                    "color": tokens.text_secondary,
                                    "fontFamily": body_font,
                                    "fontSize": tokens.tick_size_px,
                                },
                            ),
                        )
                        _set_field(
                            ax,
                            "splitLine",
                            {
                                "show": show_grid,
                                "lineStyle": {
                                    "color": tokens.gridline,
                                    "width": 1,
                                    "type": "dotted",
                                },
                            },
                        )

        r = tokens.bar_corner_radius_px
        bar_radius = [0, r, r, 0] if is_horiz_bar else [r, r, 0, 0]
        unstacked_area_count = sum(
            1
            for s in series_list
            if _get_field(s, "type") == "line"
            and _get_field(s, "areaStyle") is not None
            and not _get_field(s, "stack")
        )
        for s in series_list:
            stype = _get_field(s, "type")
            if stype == "bar":
                is_stacked = bool(_get_field(s, "stack"))
                if not is_stacked:
                    _set_field(
                        s,
                        "itemStyle",
                        _merge_opts(
                            _get_field(s, "itemStyle"),
                            {"borderRadius": bar_radius},
                        ),
                    )
                else:
                    _set_field(
                        s,
                        "itemStyle",
                        _merge_opts(
                            _get_field(s, "itemStyle"),
                            {"borderRadius": 0},
                        ),
                    )
            elif stype == "line":
                _set_field(
                    s,
                    "lineStyle",
                    _merge_opts(
                        _get_field(s, "lineStyle"),
                        {
                            "width": tokens.line_width_px,
                            "cap": "round",
                            "join": "round",
                        },
                    ),
                )
                area_style = _get_field(s, "areaStyle")
                if area_style is not None and unstacked_area_count >= 2 and not _get_field(s, "stack"):
                    _set_field(
                        s,
                        "areaStyle",
                        _merge_opts(area_style, {"opacity": min(tokens.area_fill_alpha, 0.14)}),
                    )
                if _get_field(s, "symbol") in (None, "emptyCircle"):
                    _set_field(s, "symbol", "circle")
                if _get_field(s, "symbolSize") is None:
                    _set_field(s, "symbolSize", 7)
            elif stype == "scatter":
                if _get_field(s, "symbolSize") is None:
                    _set_field(s, "symbolSize", 8)
            elif stype == "pie":
                _set_field(
                    s,
                    "itemStyle",
                    _merge_opts(
                        _get_field(s, "itemStyle"),
                        {"borderColor": tokens.surface, "borderWidth": 2.4},
                    ),
                )
            elif stype == "heatmap":
                _set_field(
                    s,
                    "itemStyle",
                    _merge_opts(
                        _get_field(s, "itemStyle"),
                        {
                            "borderColor": tokens.surface,
                            "borderWidth": 2,
                            "borderRadius": tokens.heatmap_cell_radius_px,
                        },
                    ),
                )

        vm = opts.get("visualMap")
        if vm is not None:
            cur_in = _get_field(vm, "inRange")
            cur_cols = (
                tuple(str(c).upper() for c in cur_in.get("color", ()))
                if isinstance(cur_in, dict)
                else ()
            )
            if not cur_in or cur_cols in _SATYART_HEATMAP_SET:
                _set_field(vm, "inRange", {"color": list(tokens.heatmap_stops)})

        _BEAUTIFIED_PYECHARTS.add(target, style=tokens.name)
        return target
