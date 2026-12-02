"""Backend adapter registry for SatyArt."""

from __future__ import annotations

from functools import lru_cache

from satyart.adapters.altair import AltairAdapter
from satyart.adapters.base import BackendAdapter
from satyart.adapters.bokeh import BokehAdapter
from satyart.adapters.holoviews import HoloViewsAdapter
from satyart.adapters.matplotlib import MatplotlibAdapter
from satyart.adapters.plotly import PlotlyAdapter
from satyart.adapters.plotnine import PlotnineAdapter
from satyart.adapters.pyecharts import PyEChartsAdapter


@lru_cache(maxsize=1)
def get_adapters() -> tuple[BackendAdapter, ...]:
    """Return all registered backend adapters in priority order."""
    return (
        MatplotlibAdapter(),
        PlotlyAdapter(),
        AltairAdapter(),
        BokehAdapter(),
        PyEChartsAdapter(),
        HoloViewsAdapter(),
        PlotnineAdapter(),
    )


__all__ = [
    "AltairAdapter",
    "BackendAdapter",
    "BokehAdapter",
    "HoloViewsAdapter",
    "MatplotlibAdapter",
    "PlotlyAdapter",
    "PlotnineAdapter",
    "PyEChartsAdapter",
    "get_adapters",
]
