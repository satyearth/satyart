# SatyArt Technical Blueprint

## 1. Overview
SatyArt (`satyart`) is a universal, local-only Python chart beautification library that applies a single cohesive signature design system across Python visualization ecosystems via `satyart.beautify()`.

## 2. Public API Design
```python
import satyart

# Implicit active figure (Matplotlib / Seaborn / Pandas / NetworkX)
satyart.beautify()

# Explicit chart / figure / axes object
styled = satyart.beautify(fig)
```
- `beautify(target=None)`:
  - When `target is None`, resolves an active, non-empty Matplotlib figure via `matplotlib.pyplot` **only if Matplotlib is already imported and has at least one active figure (`plt.get_fignums()`)**. Never creates an empty figure silently; raises `NoActiveChartError` with clear guidance.
  - Returns the beautified object (same `Figure`/`Axes` reference for in-place backends like Matplotlib/Plotly/Bokeh/PyECharts, or a new styled `Chart`/object for immutable/declarative specs like Altair/HoloViews/hvPlot/Plotnine).

## 3. Design System (`satyart.design`)
Tokens in `design/tokens.py`, `design/palette.py`, `design/typography.py` implement `references/DESIGN_SPEC.md`:
- **Palette:** `#7959F5`, `#19BFAE`, `#E9B92F`, `#F77E70` (+ harmonious extensions `#4E8DF5`, `#B565F7`, `#F2994A`, `#2D9CDB`).
- **Heatmap Ramp:** `#F0EBFF` → `#D8CCFF` → `#B39DFF` → `#9478FA` → `#7959F5`.
- **Chrome:** `#FFFFFF` surface, `#E5E7EF` horizontal gridlines, `#202438` title/metric text, `#596174` secondary/tick/legend text, spines hidden, ticks hidden, borderless legends.

## 4. Adapter Architecture (`satyart.adapters`)
Every backend implements `BackendAdapter`:
- `can_handle(obj) -> bool`: fast, safe type/module check without importing uninstalled backends (`sys.modules` / MRO checks).
- `beautify(obj) -> Any`:
  1. Detect chart type(s) & visual elements.
  2. Preserve data & explicit semantic encodings.
  3. Apply universal styling (typography, backgrounds, gridlines, spines, legends, spacing).
  4. Apply chart-specific styling (rounded bar corners, line strokes & markers, area tint fills, donut geometry & center summary, scatter dot styling, heatmap ramp, statistical/financial/network refinements).
  5. Tag/record idempotency state so repeat calls do not distort layout or double-apply styling.

### Shared-Backend Strategy
- **Matplotlib Ecosystem Adapter (`MatplotlibAdapter`):** Handles `matplotlib.figure.Figure`, `matplotlib.axes.Axes`, `seaborn.axisgrid.FacetGrid`/`PairGrid`/`JointGrid`, Pandas `.plot()` outputs, GeoPandas `Axes`, NetworkX `Axes`, Yellowbrick visualizers (`.ax` / `.fig`), Missingno `Axes`, and Polars-via-Matplotlib/hvPlot when applicable.
- **Plotly Adapter (`PlotlyAdapter`):** Handles `plotly.graph_objects.Figure` and `plotly.express` figures.
- **Altair Adapter (`AltairAdapter`):** Handles `altair.Chart`, `LayerChart`, `HConcatChart`, `VConcatChart`, `FacetChart`, `RepeatChart` (Vega-Lite JSON specs, including Polars `.plot` Altair outputs when produced).
- **Bokeh Adapter (`BokehAdapter`):** Handles `bokeh.plotting.figure` (`Figure`), `LayoutDOM` (`Row`, `Column`, `GridPlot`, `Tabs`).
- **PyECharts Adapter (`PyEChartsAdapter`):** Handles `pyecharts.charts.*` (`Bar`, `Line`, `Pie`, `Scatter`, `HeatMap`, `Grid`, `Overlap`, etc.) via `options` dict mutation while guarding against uninstalled dependency.
- **HoloViews / hvPlot Adapter (`HoloViewsAdapter`):** Handles `holoviews.core.Element`, `Overlay`, `Layout`, `NdLayout`, `HoloMap`, `DynamicMap` (and hvPlot outputs, which are HoloViews objects) via `.opts(...)` styling for both Bokeh and Matplotlib backends.
- **Plotnine Adapter (`PlotnineAdapter`):** Handles `plotnine.ggplot` objects by adding a clean SatyArt `theme(...)` and non-destructive scale/geom defaults when installed.

## 5. Data Integrity & Idempotency Rules
- Track beautified objects via `BeautifiedRegistry` (`id(obj)` + `weakref.finalize`) so repeated `satyart.beautify(fig)` calls skip destructive re-transforms across both mutable and strict-schema/unhashable objects (e.g., Altair `Chart`, Plotly `Figure`, Bokeh `Plot`).
- Detect default Matplotlib/Plotly/Seaborn/Altair/Bokeh cycle colors vs. explicit user-supplied or data-mapped colors (e.g. `c=...` scatter colormaps, positive/negative bar coloring, categorical hue mappings) so meaningful encodings are preserved or cleanly re-mapped without losing category identity.
- Never alter `x`/`y` coordinates, bar heights/widths (in data units), errorbar caps/intervals, axis scale (`log`/`symlog`), or category ordering.

## 6. Testing Strategy
- Unit tests for tokens, palette cycle remapping, detection, lazy imports, exceptions, and idempotency.
- Integration tests across all 16 visualization ecosystems verified in Python `3.14.10` and isolated Python `3.12.16` (`satyart-py312` with `geopandas`, `yellowbrick`, `missingno`, `pyecharts`, `plotnine`, `polars`).
- Data integrity tests verifying exact data arrays, hue-to-legend color correspondence, tick labels, axis limits/scales, and interactive hover/tool preservation.
- Visual regression & before/after rendering suite generating PNGs of the 9 master charts plus statistical, relationship/matrix, and advanced/combined galleries for inspection against `references/DESIGN_SPEC.md` and `references/satyart-reference.png`.
- Wheel packaging and clean zero-dependency `venv` installation verification (`python -m build --no-isolation --wheel`).
