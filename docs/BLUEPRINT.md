# SatyArt Technical Blueprint

## Overview

SatyArt is a dependency-free Python package focused on one public functional API:

```python
satyart.beautify(target=None, style="normal")
```

The plotting library handles saving and display.

## Core flow

1. Validate style.
2. Resolve the active Matplotlib figure when `target` is omitted.
3. Select a backend adapter without blind object scanning.
4. Apply the selected style.
5. Return the target, or a styled copy for declarative backends.

## Detection

`detection.py` uses safe module/MRO checks and explicit adapter selection. Active figure detection is limited to open, registered Matplotlib pyplot figures.

## Adapter contract

Every adapter implements:

```python
can_handle(target) -> bool
beautify(target, style="normal") -> Any
```

Adapters preserve chart data and interactive handlers. Declarative adapters style copies and may reuse already styled objects. Imperative adapters mutate and return the original target.

## Design system

`design/tokens.py`, `palette.py`, and `typography.py` centralize the two approved styles. Bundled fonts are registered lazily only when Matplotlib styling runs.

## Idempotency

Each pass inspects the current chart. Matplotlib groups axes by owning figure and replaces generated annotations, tracks and retired colorbars. Declarative adapters preserve user configuration and hooks while replacing SatyArt-owned options. Weak identity tracking supports unhashable Plotnine objects.

## Ecosystems

- Matplotlib adapter: Matplotlib, Seaborn, Pandas, GeoPandas, NetworkX, Yellowbrick, Missingno.
- Plotly adapter: Plotly and Plotly Express.
- Altair adapter: Altair and Polars plotting.
- Bokeh adapter: Bokeh figures and layouts.
- PyECharts adapter: PyECharts charts.
- HoloViews adapter: HoloViews and hvPlot.
- Plotnine adapter: Plotnine ggplot objects.

## Safety

SatyArt has no mandatory plotting dependencies, runtime network calls, telemetry, API keys, or global Matplotlib configuration mutation.
