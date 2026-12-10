"""HoloViews and hvPlot backend adapter."""

from __future__ import annotations

from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.design.tokens import SatyArtTokens, StyleName, resolve_style_tokens
from satyart.styling import BeautifiedRegistry, has_mro_prefix

_BEAUTIFIED_HV = BeautifiedRegistry()


class HoloViewsAdapter(BackendAdapter):
    """Adapter for HoloViews and hvPlot visualization objects."""

    name = "holoviews"

    def can_handle(self, target: Any) -> bool:
        return has_mro_prefix(target, "holoviews.core")

    def beautify(self, target: Any, style: StyleName = "normal") -> Any:
        tokens = resolve_style_tokens(style)
        if _BEAUTIFIED_HV.contains(target, style=tokens.name):
            return target

        import holoviews as hv

        backend = hv.Store.current_backend

        if backend == "bokeh":
            from satyart.adapters.bokeh import BokehAdapter

            bokeh_adapter = BokehAdapter()

            def _satyart_bokeh_hook(plot: Any, element: Any) -> None:
                fig = getattr(plot, "state", None)
                if fig is not None:
                    bokeh_adapter._style_plot(fig, style=tokens.name)

            setattr(_satyart_bokeh_hook, "_is_satyart_hook", True)
            styled = target.opts(bgcolor=tokens.surface, hooks=[_satyart_bokeh_hook])
            styled = self._apply_hv_element_opts(styled, backend="bokeh", tokens=tokens)
        elif backend == "matplotlib":
            from satyart.adapters.matplotlib import MatplotlibAdapter

            mpl_adapter = MatplotlibAdapter()

            def _satyart_mpl_hook(plot: Any, element: Any) -> None:
                fig = getattr(plot, "state", None)
                if fig is not None and getattr(fig, "_satyart_style", None) != tokens.name:
                    mpl_adapter.beautify(fig, style=tokens.name)

            setattr(_satyart_mpl_hook, "_is_satyart_hook", True)
            styled = target.opts(bgcolor=tokens.surface, hooks=[_satyart_mpl_hook])
            styled = self._apply_hv_element_opts(styled, backend="matplotlib", tokens=tokens)
        else:
            styled = target.opts(bgcolor=tokens.surface)

        _BEAUTIFIED_HV.add(styled, style=tokens.name)
        return styled

    def _apply_hv_element_opts(
        self,
        obj: Any,
        *,
        backend: str,
        tokens: SatyArtTokens,
    ) -> Any:
        import holoviews as hv

        pal = hv.Cycle(list(tokens.series_palette))
        common_opts = []
        for elem_name, kw in (
            ("Bars", {"color": pal}),
            ("Curve", {"color": pal, "line_width": tokens.line_width_pt}),
            ("Area", {"color": pal, "alpha": min(tokens.area_fill_alpha, 0.16)}),
            ("Scatter", {"color": pal, "size": 8 if backend == "bokeh" else tokens.scatter_marker_area_pt2}),
            ("HeatMap", {"cmap": list(tokens.heatmap_stops)}),
            ("Histogram", {"fill_color": tokens.primary, "line_color": tokens.surface}),
            ("BoxWhisker", {"box_fill_color": tokens.area_fill_primary}),
        ):
            opt_cls = getattr(hv.opts, elem_name, None)
            if opt_cls is not None:
                try:
                    common_opts.append(opt_cls(**kw))
                except Exception:
                    pass
        if not common_opts:
            return obj
        try:
            return obj.opts(*common_opts)
        except Exception:
            return obj
