"""Core public entry points for SatyArt."""

from __future__ import annotations

from typing import Any, overload

from satyart.adapters import get_adapters
from satyart.design.tokens import StyleName, validate_style
from satyart.detection import resolve_active_chart, select_adapter
from satyart.export import export

__all__ = ["beautify", "export"]


@overload
def beautify(target: None = None, style: StyleName = "normal") -> Any: ...


@overload
def beautify(target: Any, style: StyleName = "normal") -> Any: ...


def beautify(target: Any = None, style: StyleName = "normal") -> Any:
    """Transform an existing visualization into one of SatyArt's built-in styles.

    Parameters
    ----------
    target:
        An existing chart, figure, axes, or visualization object from a supported
        Python plotting library. When omitted (``None``), SatyArt automatically
        detects the current active Matplotlib figure if one exists.
    style:
        Built-in visual style to apply. Supported values are:
        - ``"normal"`` (default): Botanical Terracotta aesthetic.
        - ``"premium"``: Premium Editorial publication aesthetic (free built-in style).

    Returns
    -------
    Any
        The beautified visualization object (mutated in-place for imperative backends
        like Matplotlib, Plotly, Bokeh, and PyECharts; or a styled copy for
        declarative backends like Altair, HoloViews/hvPlot, and Plotnine).
    """
    validated_style = validate_style(style)
    resolved = resolve_active_chart() if target is None else target
    adapter = select_adapter(resolved, get_adapters())
    return adapter.beautify(resolved, style=validated_style)
