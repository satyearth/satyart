# SatyArt Compatibility Matrix

> Only libraries and chart types verified by actual test execution in this environment are marked **Verified**. Libraries not installed in this environment are explicitly marked **Contract / Adapter Implemented (Not Installed in Env)**.

## Verified Environment
- **Python:** `3.14.10`
- **OS:** Windows
- **Package Version:** `satyart 0.1.0`

## Visualization Library Support

| Library | Version Tested | Adapter | Status | Verified Scope & Limitations |
|---|---|---|---|---|
| **Matplotlib** | `3.11.2` | `MatplotlibAdapter` | **Verified** | Auto-detection (`beautify()`), explicit `Figure`/`Axes`/arrays; all 9 reference charts (vertical/horizontal/grouped/stacked bar, line, area, donut, scatter, heatmap), plus pie, histogram, boxplot, violinplot, errorbar, stem, step, contourf, polar/radar (`fill`), 3D, dual-axis (`twinx`), subplots, log/datetime axes |
| **Seaborn** | `0.13.2` | `MatplotlibAdapter` | **Verified** | `barplot`, `boxplot`, `violinplot`, `kdeplot`, `ecdfplot`, `histplot`, `heatmap` (with contrast-aware annotations), `FacetGrid`, `PairGrid` (`pairplot`), `JointGrid` (`jointplot`) |
| **Pandas plotting** | `3.1.0` | `MatplotlibAdapter` | **Verified** | Single `Axes` (`bar`, `area`) and `subplots=True` `ndarray` of `Axes` |
| **NetworkX** | `3.6.1` | `MatplotlibAdapter` | **Verified** | Node-link graphs (`nx.draw` with labels), crisp white node outlines & `#7959F5` nodes while keeping axis frame off |
| **Plotly / Plotly Express** | `7.1.0` | `PlotlyAdapter` | **Verified** | `bar` (vertical/horizontal/grouped/stacked + rounded corners), `scatter` (lines/markers/area fill), `pie`/`donut`, `heatmap`, `box`/`violin`/`histogram`, `scatterpolar`, `candlestick` (semantic financial colors preserved); preserves hovertemplates and data arrays |
| **Altair** | `6.3.0` | `AltairAdapter` | **Verified** | Vega-Lite config styling for bar (vertical/horizontal), line, area, scatter, heatmap, arc, compound layered charts; preserves `.interactive()` params and `tooltip` encodings; returns styled `Chart` |
| **Bokeh** | `3.10.2` | `BokehAdapter` | **Verified** | `Figure` and `LayoutDOM` (`column`/`row`/`gridplot`); `VBar`/`HBar` (`border_radius`), `Line`, `Scatter`/`Circle`, `VArea`, `Wedge`/`AnnularWedge`, `Rect`; preserves `HoverTool` and `ColumnDataSource` |
| **HoloViews** | `1.23.2` | `HoloViewsAdapter` | **Verified** | `Curve`, `Bars`, `Scatter`, `Area`, `HeatMap`, overlays/layouts; verified Bokeh rendering via `hv.render()` |
| **hvPlot** | `0.13.0` | `HoloViewsAdapter` | **Verified** | `df.hvplot.*` outputs routed through `HoloViewsAdapter` and verified with Bokeh rendering |
| **GeoPandas** | Not installed | `MatplotlibAdapter` | **Adapter Implemented (Uninstalled in Env)** | Uses Matplotlib `Axes` + `PatchCollection`; untested in this environment |
| **Yellowbrick** | Not installed | `MatplotlibAdapter` | **Adapter Implemented (Uninstalled in Env)** | Duck-typed `.fig`/`.ax` visualizer support verified via contract test |
| **Missingno** | Not installed | `MatplotlibAdapter` | **Adapter Implemented (Uninstalled in Env)** | Returns Matplotlib `Axes`; untested in this environment |
| **PyECharts** | Not installed | `PyEChartsAdapter` | **Adapter Implemented (Uninstalled in Env)** | Options dict mutator verified via contract test |
| **Plotnine** | Not installed | `PlotnineAdapter` | **Adapter Implemented (Uninstalled in Env)** | Theme application verified via contract test |
| **Polars plotting** | Not installed | `AltairAdapter` / `HoloViewsAdapter` | **Adapter Implemented (Uninstalled in Env)** | Polars `.plot` delegates to Altair/hvPlot; untested in this environment |

## Known Limitations
1. `satyart.export()` is intentionally not implemented in `0.1.0` (scheduled for a future milestone).
2. Matplotlib charts with CJK ideographs fall back to system fonts that may emit standard Matplotlib missing-glyph warnings if a CJK font is not installed on the host.
3. For Altair, HoloViews, hvPlot, and Plotnine, charts are immutable/copy-on-style; callers should capture the return value (`chart = satyart.beautify(chart)`).
