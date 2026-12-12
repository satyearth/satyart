"""HoloViews and hvPlot backend adapter."""

from __future__ import annotations

from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.design.tokens import StyleName, resolve_style_tokens
from satyart.styling import has_mro_prefix


class HoloViewsAdapter(BackendAdapter):
    """Adapter for HoloViews and hvPlot visualization objects."""

    name = "holoviews"

    def can_handle(self, target: Any) -> bool:
        return has_mro_prefix(target, "holoviews.core")

    def beautify(self, target: Any, style: StyleName = "normal") -> Any:
        tokens = resolve_style_tokens(style)
        import holoviews as hv

        backend = hv.Store.current_backend
        current = target.opts.get(backend=backend, defaults=False).kwargs
        hooks = current.get("hooks", [])
        user_hooks = [hook for hook in hooks if not getattr(hook, "_is_satyart_hook", False)]
        previous = next((hook for hook in hooks if getattr(hook, "_is_satyart_hook", False)), None)

        def style_plot(plot: Any, element: Any) -> None:
            from satyart.adapters import get_adapters
            from satyart.detection import select_adapter

            state = plot.state
            select_adapter(state, get_adapters()).beautify(state, style=tokens.name)

        palette = hv.Cycle(list(tokens.series_palette))
        styles = {
            "Bars": {"color": palette},
            "Curve": {"color": palette, "line_width": tokens.line_width_pt},
            "Area": {"color": palette, "alpha": min(tokens.area_fill_alpha, 0.16)},
            "Scatter": {"color": palette, "size": 8 if backend == "bokeh" else tokens.scatter_marker_area_pt2},
            "HeatMap": {"cmap": list(tokens.heatmap_stops)},
            "Histogram": {"fill_color": tokens.primary, "line_color": tokens.surface},
            "BoxWhisker": {"box_fill_color": tokens.area_fill_primary},
        }
        name = type(target).__name__
        options = styles.get(name, {})
        if backend == "matplotlib" and "line_width" in options:
            options["linewidth"] = options.pop("line_width")
        old_options = getattr(previous, "_satyart_options", {})
        allowed = hv.Store.lookup_options(backend, target, "style").allowed_keywords
        updates = {
            key: value for key, value in options.items()
            if key in allowed and (key not in current or current[key] is old_options.get(key)
                                   or (key in old_options and current[key] == old_options[key]))
        }
        if (previous is not None and getattr(previous, "_satyart_style", None) == tokens.name
                and hooks == [*user_hooks, previous] and current.get("bgcolor") == tokens.surface
                and all(key in current for key in updates)):
            return target

        if backend in ("bokeh", "matplotlib"):
            setattr(style_plot, "_is_satyart_hook", True)
            setattr(style_plot, "_satyart_style", tokens.name)
            setattr(style_plot, "_satyart_options", updates.copy())
            updates["hooks"] = [*user_hooks, style_plot]
        return target.opts(clone=True, backend=backend, bgcolor=tokens.surface, **updates)
