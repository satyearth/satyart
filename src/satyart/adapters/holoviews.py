"""HoloViews and hvPlot backend adapter."""

from __future__ import annotations

from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.design.palette import HEATMAP_PALETTE, SIGNATURE_PALETTE
from satyart.design.tokens import TOKENS
from satyart.styling import BeautifiedRegistry, has_mro_prefix

_BEAUTIFIED_HV = BeautifiedRegistry()


class HoloViewsAdapter(BackendAdapter):
    """Adapter for HoloViews and hvPlot visualization objects."""

    name = "holoviews"

    def can_handle(self, target: Any) -> bool:
        return has_mro_prefix(target, "holoviews.core")

    def beautify(self, target: Any) -> Any:
        if _BEAUTIFIED_HV.contains(target):
            return target

        import holoviews as hv

        backend = hv.Store.current_backend

        # Build backend-specific non-destructive styling hook
        if backend == "bokeh":
            from satyart.adapters.bokeh import BokehAdapter

            bokeh_adapter = BokehAdapter()

            def _satyart_bokeh_hook(plot: Any, element: Any) -> None:
                fig = getattr(plot, "state", None)
                if fig is not None:
                    bokeh_adapter._style_plot(fig)

            styled = target.opts(
                bgcolor=TOKENS.surface,
                hooks=[_satyart_bokeh_hook],
            )
            # Apply palette cycle cleanly to common elements if supported
            styled = self._apply_hv_element_opts(styled, backend="bokeh")
        elif backend == "matplotlib":
            from satyart.adapters.matplotlib import MatplotlibAdapter

            mpl_adapter = MatplotlibAdapter()

            def _satyart_mpl_hook(plot: Any, element: Any) -> None:
                fig = getattr(plot, "state", None)
                if fig is not None and not getattr(fig, "_satyart_beautified", False):
                    mpl_adapter.beautify(fig)

            styled = target.opts(
                bgcolor=TOKENS.surface,
                hooks=[_satyart_mpl_hook],
            )
            styled = self._apply_hv_element_opts(styled, backend="matplotlib")
        else:
            styled = target.opts(bgcolor=TOKENS.surface)

        _BEAUTIFIED_HV.add(styled)
        return styled

    def _apply_hv_element_opts(self, obj: Any, backend: str) -> Any:
        import holoviews as hv

        pal = hv.Cycle(list(SIGNATURE_PALETTE))
        common_opts = []
        for elem_name, kw in (
            ("Bars", {"color": pal}),
            ("Curve", {"color": pal, "line_width": TOKENS.line_width_pt}),
            ("Area", {"color": pal, "alpha": TOKENS.area_fill_alpha}),
            ("Scatter", {"color": pal, "size": 8 if backend == "bokeh" else 48}),
            ("HeatMap", {"cmap": list(HEATMAP_PALETTE)}),
            ("Histogram", {"fill_color": TOKENS.purple, "line_color": TOKENS.surface}),
            ("BoxWhisker", {"box_fill_color": TOKENS.area_fill_primary}),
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
