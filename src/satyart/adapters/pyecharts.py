"""PyECharts backend adapter."""

from __future__ import annotations

from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.design.palette import HEATMAP_PALETTE, SIGNATURE_PALETTE
from satyart.design.tokens import TOKENS
from satyart.design.typography import web_font_family
from satyart.styling import BeautifiedRegistry, has_mro_prefix

_BEAUTIFIED_PYECHARTS = BeautifiedRegistry()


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

    def can_handle(self, target: Any) -> bool:
        return (
            has_mro_prefix(target, "pyecharts")
            and hasattr(target, "options")
            and isinstance(target.options, dict)
        )

    def beautify(self, target: Any) -> Any:
        if _BEAUTIFIED_PYECHARTS.contains(target):
            return target

        opts = target.options
        opts["backgroundColor"] = TOKENS.surface
        opts["color"] = list(SIGNATURE_PALETTE)

        # Title
        titles = opts.get("title")
        if isinstance(titles, list):
            for t in titles:
                _set_field(
                    t,
                    "textStyle",
                    _merge_opts(
                        _get_field(t, "textStyle"),
                        {
                            "color": TOKENS.text_primary,
                            "fontFamily": web_font_family(),
                            "fontSize": TOKENS.title_size_px,
                            "fontWeight": 600,
                        },
                    ),
                )
                _set_field(
                    t,
                    "subtextStyle",
                    _merge_opts(
                        _get_field(t, "subtextStyle"),
                        {
                            "color": TOKENS.text_secondary,
                            "fontFamily": web_font_family(),
                            "fontSize": TOKENS.subtitle_size_px,
                        },
                    ),
                )

        # Legend
        legends = opts.get("legend")
        if isinstance(legends, list):
            for leg in legends:
                if _get_field(leg, "icon") is None:
                    _set_field(leg, "icon", "circle")
                if _get_field(leg, "itemWidth") is None:
                    _set_field(leg, "itemWidth", 9)
                if _get_field(leg, "itemHeight") is None:
                    _set_field(leg, "itemHeight", 9)
                _set_field(
                    leg,
                    "textStyle",
                    _merge_opts(
                        _get_field(leg, "textStyle"),
                        {
                            "color": TOKENS.text_secondary,
                            "fontFamily": web_font_family(),
                            "fontSize": TOKENS.legend_size_px,
                        },
                    ),
                )

        # Axes
        series_list = opts.get("series") if isinstance(opts.get("series"), list) else []
        is_pie_only = bool(series_list) and all(
            _get_field(s, "type") == "pie" for s in series_list
        )
        if not is_pie_only:
            for axis_key, is_y in (("xAxis", False), ("yAxis", True)):
                axes = opts.get(axis_key)
                if isinstance(axes, list):
                    for ax in axes:
                        _set_field(ax, "axisLine", {"show": False})
                        _set_field(ax, "axisTick", {"show": False})
                        _set_field(
                            ax,
                            "axisLabel",
                            _merge_opts(
                                _get_field(ax, "axisLabel"),
                                {
                                    "color": TOKENS.text_secondary,
                                    "fontFamily": web_font_family(),
                                    "fontSize": TOKENS.tick_size_px,
                                },
                            ),
                        )
                        _set_field(
                            ax,
                            "splitLine",
                            {
                                "show": is_y,
                                "lineStyle": {"color": TOKENS.gridline, "width": 1},
                            },
                        )

        # Series styling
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
                            {"borderRadius": TOKENS.bar_corner_radius_px},
                        ),
                    )
            elif stype == "line":
                _set_field(
                    s,
                    "lineStyle",
                    _merge_opts(
                        _get_field(s, "lineStyle"),
                        {
                            "width": TOKENS.line_width_px,
                            "cap": "round",
                            "join": "round",
                        },
                    ),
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
                        {"borderColor": TOKENS.surface, "borderWidth": 2.5},
                    ),
                )
            elif stype == "heatmap":
                _set_field(
                    s,
                    "itemStyle",
                    _merge_opts(
                        _get_field(s, "itemStyle"),
                        {
                            "borderColor": TOKENS.surface,
                            "borderWidth": 2,
                            "borderRadius": TOKENS.heatmap_cell_radius_px,
                        },
                    ),
                )

        # VisualMap for heatmaps
        vm = opts.get("visualMap")
        if vm is not None and not _get_field(vm, "inRange"):
            _set_field(vm, "inRange", {"color": list(HEATMAP_PALETTE)})

        _BEAUTIFIED_PYECHARTS.add(target)
        return target
