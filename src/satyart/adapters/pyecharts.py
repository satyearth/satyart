"""PyECharts backend adapter."""

from __future__ import annotations

from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.design.palette import HEATMAP_PALETTE, SIGNATURE_PALETTE
from satyart.design.tokens import TOKENS
from satyart.design.typography import web_font_family
from satyart.styling import has_mro_prefix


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
        if getattr(target, "_satyart_beautified", False):
            return target

        opts = target.options
        opts["backgroundColor"] = TOKENS.surface
        opts["color"] = list(SIGNATURE_PALETTE)

        # Title
        titles = opts.get("title")
        if isinstance(titles, list):
            for t in titles:
                if isinstance(t, dict):
                    t["textStyle"] = {
                        **t.get("textStyle", {}),
                        "color": TOKENS.text_primary,
                        "fontFamily": web_font_family(),
                        "fontSize": TOKENS.title_size_px,
                        "fontWeight": 600,
                    }
                    t["subtextStyle"] = {
                        **t.get("subtextStyle", {}),
                        "color": TOKENS.text_secondary,
                        "fontFamily": web_font_family(),
                        "fontSize": TOKENS.subtitle_size_px,
                    }

        # Legend
        legends = opts.get("legend")
        if isinstance(legends, list):
            for leg in legends:
                if isinstance(leg, dict):
                    leg.setdefault("icon", "circle")
                    leg.setdefault("itemWidth", 9)
                    leg.setdefault("itemHeight", 9)
                    leg["textStyle"] = {
                        **leg.get("textStyle", {}),
                        "color": TOKENS.text_secondary,
                        "fontFamily": web_font_family(),
                        "fontSize": TOKENS.legend_size_px,
                    }

        # Axes
        for axis_key, is_y in (("xAxis", False), ("yAxis", True)):
            axes = opts.get(axis_key)
            if isinstance(axes, list):
                for ax in axes:
                    if not isinstance(ax, dict):
                        continue
                    ax["axisLine"] = {"show": False}
                    ax["axisTick"] = {"show": False}
                    ax["axisLabel"] = {
                        **ax.get("axisLabel", {}),
                        "color": TOKENS.text_secondary,
                        "fontFamily": web_font_family(),
                        "fontSize": TOKENS.tick_size_px,
                    }
                    ax["splitLine"] = {
                        "show": is_y,
                        "lineStyle": {"color": TOKENS.gridline, "width": 1},
                    }

        # Series styling
        series = opts.get("series")
        if isinstance(series, list):
            for idx, s in enumerate(series):
                if not isinstance(s, dict):
                    continue
                stype = s.get("type")
                if stype == "bar":
                    is_stacked = bool(s.get("stack"))
                    if not is_stacked:
                        s["itemStyle"] = {
                            **s.get("itemStyle", {}),
                            "borderRadius": TOKENS.bar_corner_radius_px,
                        }
                elif stype == "line":
                    s["lineStyle"] = {
                        **s.get("lineStyle", {}),
                        "width": TOKENS.line_width_px,
                        "cap": "round",
                        "join": "round",
                    }
                    s.setdefault("symbol", "circle")
                    s.setdefault("symbolSize", 7)
                elif stype == "scatter":
                    s.setdefault("symbolSize", 8)
                elif stype == "pie":
                    s["itemStyle"] = {
                        **s.get("itemStyle", {}),
                        "borderColor": TOKENS.surface,
                        "borderWidth": 2.5,
                    }
                elif stype == "heatmap":
                    s["itemStyle"] = {
                        **s.get("itemStyle", {}),
                        "borderColor": TOKENS.surface,
                        "borderWidth": 2,
                        "borderRadius": TOKENS.heatmap_cell_radius_px,
                    }

        # VisualMap for heatmaps
        vm = opts.get("visualMap")
        if isinstance(vm, dict) and "inRange" not in vm:
            vm["inRange"] = {"color": list(HEATMAP_PALETTE)}

        setattr(target, "_satyart_beautified", True)
        return target
