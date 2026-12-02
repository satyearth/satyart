# SatyArt Compatibility Matrix

> **Evidence Policy:** Only libraries and chart types verified by actual test execution and/or real rendering in this repository are marked **Verified**. Partial support and untested/backend-limited combinations are documented honestly.

## Verified Environments
- **Environment A (Core + Interactive + Matplotlib Stack):** Python `3.14.10` (Windows) — `27 passed, 6 skipped` (optional extras not installed on 3.14).
- **Environment B (Full Ecosystem Audit, `satyart-py312`):** Python `3.12.16` (Windows, installed from built `satyart-0.1.0-py3-none-any.whl`) — **`33 passed, 0 skipped`**.
- **Environment C (Zero-Dependency Wheel Check):** Clean `venv` with `satyart-0.1.0-py3-none-any.whl` (`--no-deps`) — `import satyart` and exception APIs verified with zero plotting libraries installed.

---

## 1. Library-Wise Compatibility Matrix

| Ecosystem | Library | Verified Version(s) | Adapter | Status | Verified Scope & Notes |
|---|---|---|---|---|---|
| Batch A | **Matplotlib** | `3.11.2` | `MatplotlibAdapter` | **Verified** | Auto-detection (`beautify()`), explicit `Figure`/`Axes`/arrays, dynamic `axes.prop_cycle` & `image.cmap` detection, all 9 reference charts + extended statistical/relationship/matrix/advanced/combined charts |
| Batch A | **Seaborn** | `0.13.2` | `MatplotlibAdapter` | **Verified** | `barplot`, `boxplot`, `violinplot`, `kdeplot` (incl. `fill=True` hue sync), `ecdfplot` (hue sync), `histplot`, `stripplot`, `regplot`, `heatmap`, `FacetGrid`, `PairGrid` (`pairplot`), `JointGrid` (`jointplot`), `ClusterGrid` (`clustermap`) |
| Batch A | **Pandas plotting** | `3.1.0`, `3.1.2` | `MatplotlibAdapter` | **Verified** | `Series.plot` / `DataFrame.plot` (`bar`, `area`, `line`, `scatter`, `subplots=True` `ndarray` of `Axes`) |
| Batch A | **GeoPandas** | `1.2.1` | `MatplotlibAdapter` | **Verified (Py 3.12)** | Choropleth (`column=`, `legend=True` with colorbar) and plain polygon geometry maps (`gdf.plot()`) |
| Batch A | **NetworkX** | `3.6.1`, `3.7` | `MatplotlibAdapter` | **Verified** | Node-link graphs (`nx.draw` with labels), crisp white node outlines, `#7959F5` nodes, subtle edges |
| Batch A | **Yellowbrick** | `1.5` | `MatplotlibAdapter` | **Verified (Py 3.12)** | Visualizer wrapper (`.fig`/`.ax`), verified live with `PCA` & `Rank2D`. *Limitation:* Yellowbrick `1.5` `ResidualsPlot` raises `YellowbrickTypeError` under `scikit-learn 1.9.1` due to upstream `__sklearn_tags__` changes; Yellowbrick also mutates global `rcParams`, which `MatplotlibAdapter` handles dynamically |
| Batch A | **Missingno** | `0.5.2` | `MatplotlibAdapter` | **Verified (Py 3.12)** | `msno.bar`, `msno.matrix`, `msno.heatmap` |
| Batch B | **Plotly** | `7.1.0`, `7.2.0` | `PlotlyAdapter` | **Verified** | `Bar` (v/h/group/stack + `cornerradius`), `Scatter`/`Scattergl` (lines/markers/area), `Pie`/Donut, `Heatmap`, `Box`, `Violin`, `Histogram`, `Scatterpolar`, `Candlestick`, `Treemap`, `Sunburst`, `Icicle`, `Funnel`, `Waterfall`, `Sankey`, `Indicator`; preserves hovertemplates & data |
| Batch B | **Plotly Express** | `7.1.0`, `7.2.0` | `PlotlyAdapter` | **Verified** | Dedicated test coverage across `px.bar`, `px.line`, `px.area`, `px.scatter`, `px.pie`, `px.histogram`, `px.box`, `px.violin`, `px.imshow`, `px.line_polar`, `px.scatter_3d`, `px.treemap`, `px.sunburst`, `px.funnel`, and `facet_col` |
| Batch B | **Altair** | `6.3.0` | `AltairAdapter` | **Verified** | Single & compound charts (`Chart`, layered, horizontal bar grid suppression); preserves `.interactive()` params & `tooltip` encodings; returns styled `Chart` |
| Batch B | **Bokeh** | `3.10.2` | `BokehAdapter` | **Verified** | `Figure` & `LayoutDOM` (`column`/`row`/`gridplot`), `VBar`/`HBar` (`border_radius`), `Line`, `Scatter`/`Circle`, `VArea`, `Wedge`/`AnnularWedge`, `Rect`; preserves `HoverTool` & `ColumnDataSource` |
| Batch B | **PyECharts** | `2.1.0` | `PyEChartsAdapter` | **Verified (Py 3.12)** | `Bar`, `Line`, `Pie`, `Scatter`, `HeatMap` (`render_embed()` HTML/options verified, safely handles PyECharts `Opts` wrappers and `None` fields) |
| Batch C | **Plotnine** | `0.15.9` | `PlotnineAdapter` | **Verified (Py 3.12)** | Single & grouped `ggplot` (`geom_col`, `labs`, theme + discrete palette + unmapped geom default `#7959F5`, PNG export verified) |
| Batch C | **HoloViews** | `1.23.2` | `HoloViewsAdapter` | **Verified** | `Curve`, `Bars`, `Scatter`, `Area`, `HeatMap`, overlays/layouts; verified Bokeh rendering via `hv.render()` |
| Batch C | **hvPlot** | `0.13.0` | `HoloViewsAdapter` | **Verified** | `df.hvplot.*` outputs routed through `HoloViewsAdapter` and verified via Bokeh rendering |
| Batch C | **Polars plotting** | `2.2.0` | `AltairAdapter` | **Verified (Py 3.12)** | `df.plot.bar`, `df.plot.line`, `df.plot.scatter` (delegates to Altair in Polars `2.2.0`) |

---

## 2. Chart-Wise Compatibility Matrix

Legend: **Verified** = executed in automated tests and/or rendered outputs; **Universal** = receives safe universal styling (surface, typography, gridlines/axes, palette) without chart-specific geometry override; **N/A** = chart type not native to that backend.

| Category | Chart Type | Matplotlib / Seaborn | Plotly / PX | Altair | Bokeh | PyECharts | HoloViews / hvPlot | Plotnine |
|---|---|---|---|---|---|---|---|---|
| Basic | Vertical Bar | **Verified** | **Verified** | **Verified** | **Verified** | **Verified** | **Verified** | **Verified** |
| Basic | Horizontal Bar | **Verified** | **Verified** | **Verified** | Universal | Universal | Universal | Universal |
| Basic | Grouped Bar | **Verified** | **Verified** | **Verified** | Universal | Universal | Universal | **Verified** |
| Basic | Stacked / 100% Stacked Bar | **Verified** | **Verified** | Universal | Universal | Universal | Universal | Universal |
| Basic | Line / Multi-line | **Verified** | **Verified** | Universal | **Verified** | **Verified** | **Verified** | Universal |
| Basic | Step | **Verified** | Universal | Universal | Universal | Universal | Universal | Universal |
| Basic | Area / Stacked Area | **Verified** | **Verified** | Universal | Universal | Universal | Universal | Universal |
| Basic | Pie / Donut | **Verified** | **Verified** | Universal | Universal | **Verified** | N/A | N/A |
| Basic | Lollipop / Stem | **Verified** | Universal | Universal | Universal | N/A | Universal | Universal |
| Statistical | Histogram | **Verified** | **Verified** | Universal | Universal | Universal | Universal | Universal |
| Statistical | Box Plot | **Verified** | **Verified** | Universal | Universal | Universal | Universal | Universal |
| Statistical | Violin Plot | **Verified** | **Verified** | Universal | N/A | N/A | Universal | Universal |
| Statistical | KDE / ECDF Plot | **Verified** | Universal | Universal | Universal | N/A | Universal | Universal |
| Statistical | Q-Q Plot | **Verified** | Universal | Universal | Universal | N/A | N/A | Universal |
| Statistical | Strip / Swarm / Rug / Error Bar | **Verified** | Universal | Universal | Universal | N/A | Universal | Universal |
| Relationship | Scatter / Bubble | **Verified** | **Verified** | Universal | Universal | **Verified** | Universal | Universal |
| Relationship | Regression / Pair / Joint Plot | **Verified** | Universal | Universal | N/A | N/A | Universal | Universal |
| Relationship | Hexbin Plot | **Verified** | N/A | Universal | Universal | N/A | Universal | Universal |
| Matrix | Heatmap / Correlation / Confusion | **Verified** | **Verified** | Universal | Universal | **Verified** | Universal | Universal |
| Matrix | Clustered Heatmap | **Verified** | N/A | N/A | N/A | N/A | N/A | N/A |
| Business | Waterfall / Funnel / Gauge | Universal (Bar) | **Verified** (Funnel/Waterfall/Indicator) | Universal | Universal | Universal | N/A | Universal |
| Business | Radar | **Verified** | **Verified** | N/A | N/A | Universal | N/A | N/A |
| Business | Pareto / Bullet / Gantt | **Verified** (Pareto, Gantt) | Universal | Universal | Universal | Universal | Universal | Universal |
| Hierarchical | Treemap / Sunburst / Icicle | N/A (3rd-party rects) | **Verified** | N/A | N/A | Universal | N/A | N/A |
| Hierarchical | Dendrogram | **Verified** | Universal | N/A | N/A | N/A | N/A | N/A |
| Financial | Candlestick / OHLC / Volume | Universal | **Verified** (semantic colors preserved) | Universal | Universal | Universal | Universal | Universal |
| Advanced | Contour / Filled Contour | **Verified** | Universal | N/A | Universal | N/A | Universal | Universal |
| Advanced | Polar | **Verified** | **Verified** | N/A | N/A | Universal | N/A | N/A |
| Advanced | 3D Scatter / Surface / Wireframe | **Verified** | **Verified** (3D Scatter) | N/A | N/A | N/A | Universal | N/A |
| Advanced | Sankey | Universal | **Verified** | N/A | N/A | Universal | Universal | N/A |
| Advanced | Network Graph | **Verified** | Universal | N/A | Universal | Universal | Universal | N/A |
| Advanced | Geographic / Choropleth | **Verified** (GeoPandas) | Universal | Universal | Universal | Universal | Universal | Universal |
| Advanced | Stream Plot / Vector Field | **Verified** (Stream Plot) | Universal | N/A | N/A | N/A | Universal | N/A |
| Combined | Subplots / Facets / Dual-axis / Mixed | **Verified** | **Verified** | **Verified** | **Verified** | Universal | Universal | Universal |

## Known Limitations
1. `satyart.export()` is intentionally unimplemented in `0.1.0` (deferred to the next milestone).
2. Matplotlib charts containing CJK ideographs emit standard Matplotlib missing-glyph warnings if no CJK system font is installed.
3. For immutable/declarative libraries (`Altair`, `HoloViews`, `hvPlot`, `Plotnine`, `Polars`), callers must assign the return value: `chart = satyart.beautify(chart)`.
4. In `Yellowbrick 1.5`, certain estimator-wrapping visualizers (`ResidualsPlot`) raise `YellowbrickTypeError` under `scikit-learn >= 1.6` due to upstream scikit-learn tag changes unrelated to SatyArt.
