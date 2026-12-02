"""Safe target detection and backend adapter resolution."""

from __future__ import annotations

import sys
from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.exceptions import NoActiveChartError, UnsupportedChartError


def resolve_active_chart() -> Any:
    """Resolve the active chart when ``satyart.beautify()`` is called with no arguments.

    Only inspects ``matplotlib.pyplot`` if it is already imported and has an active
    figure. Never imports heavy backends speculatively and never creates an empty chart.
    """
    pyplot = sys.modules.get("matplotlib.pyplot")
    if pyplot is None:
        raise NoActiveChartError(
            "No active chart detected. Pass a chart or figure explicitly, e.g. "
            "`satyart.beautify(fig)`."
        )

    fignums = pyplot.get_fignums()
    if not fignums:
        raise NoActiveChartError(
            "No active Matplotlib figure exists. Create a chart first or pass an "
            "explicit figure: `satyart.beautify(fig)`."
        )

    return pyplot.gcf()


def select_adapter(target: Any, adapters: tuple[BackendAdapter, ...]) -> BackendAdapter:
    """Select the first registered adapter capable of handling ``target``."""
    for adapter in adapters:
        if adapter.can_handle(target):
            return adapter

    type_name = f"{type(target).__module__}.{type(target).__name__}"
    raise UnsupportedChartError(
        f"Unsupported visualization object of type {type_name!r}. "
        "Supported targets include Matplotlib Figure/Axes, Seaborn Grids, Pandas/NetworkX/GeoPandas/Missingno "
        "Axes, Yellowbrick Visualizers, Plotly Figures, Altair Charts, Bokeh Figures/Layouts, "
        "PyECharts Charts, HoloViews/hvPlot objects, and Plotnine ggplot objects."
    )
