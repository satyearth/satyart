# SatyArt Compatibility Matrix

> **Evidence Policy:** Only libraries, styles (`normal`, `premium`), and chart types verified by actual automated test execution and/or real rendering in this repository are marked **Verified**.

## Verified Environments
- **Environment A (Primary Full-Ecosystem Environment, `satyart-py312`):** Python `3.12.16` (Windows) — **54 passed, 0 skipped, 0 failed**. Covers all 16 visualization ecosystems across both `style="normal"` and `style="premium"`, style switching, `satyart.export()` validation/formats/atomic writes, bounded gauge tracks, non-muddy overlapping area fills, `TwoSlopeNorm` heatmaps and non-duplicating/GeoPandas-synced colorbars, compact-figure legend spacing, circular donut legend markers (where supported), bundled font checks (`0` findfont warnings), GC weakref cleanup, and visual pixel regressions.
- **Environment B (Python 3.14 Compatibility Environment):** Python `3.14.10` (Windows) — **48 passed, 6 skipped, 0 failed** (skipped tests correspond strictly to optional libraries not installed in the base Py 3.14 env: `geopandas`, `yellowbrick`, `missingno`, `pyecharts`, `plotnine`, `polars`; an isolated Python `3.14.10` `venv` probe verified all 6 optional libraries install and pass `tests/test_live_optional_ecosystems.py` **8/8**).
- **Environment C (Packaging & Clean Zero-Dependency Wheel Check):** Fresh built wheel `satyart-0.1.0-py3-none-any.whl` (`1,333,678` bytes, `46` files including `15` OFL `.ttf` fonts + `3` runtime `OFL-*.txt` notices + `5` PEP 639 `.dist-info/licenses/*` files) + sdist (`satyart-0.1.0.tar.gz`, `1,337,826` bytes, `64` entries), built cleanly with `Metadata-Version: 2.4` / `License-Expression: MIT`, verified `PASSED` by `twine check`, verified `pip check` + `pip-audit` (`0` vulnerabilities across Py 3.12 & Py 3.14), and verified in a clean `--no-deps` `venv` (`dist_lics=5`, `pkg_fonts=18`, `heavy=[]`).

See [EXPORT_COMPATIBILITY.md](EXPORT_COMPATIBILITY.md) for the complete format-by-backend export compatibility matrix (`PNG`, `JPG/JPEG`, `SVG`, `PDF`, `WEBP`, `HTML`) and optional export dependency details.

---

## 1. Library-Wise Compatibility Matrix (`normal` & `premium`)

| Ecosystem | Library | Verified Version (Py 3.12 / Py 3.14) | Adapter | `normal` Status | `premium` Status | Verified Scope & Limitations |
|---|---|---|---|---|---|---|
| Batch A | **Matplotlib** | `3.11.2` / `3.11.2` | `MatplotlibAdapter` | **Verified** | **Verified** | Auto/explicit target, bidirectional switching, outer-corner bar rounding, zero baselines, dotted gridlines, all reference & extended charts, weakref leak-free GC |
| Batch A | **Seaborn** | `0.13.2` / `0.13.2` | `MatplotlibAdapter` | **Verified** | **Verified** | `barplot`, `boxplot`, `violinplot`, `kdeplot`, `ecdfplot` (exact hue sync), `histplot`, `stripplot`, `regplot`, `heatmap` (`TwoSlopeNorm` `center=0`), `FacetGrid`, `PairGrid`, `JointGrid`, `ClusterGrid` |
| Batch A | **Pandas plotting** | `3.1.2` / `3.1.0` | `MatplotlibAdapter` | **Verified** | **Verified** | `bar`, `area`, `line`, `subplots=True` `ndarray` of `Axes`, style switching |
| Batch A | **GeoPandas** | `1.2.1` (Py 3.12) | `MatplotlibAdapter` | **Verified (Py 3.12)** | **Verified (Py 3.12)** | Choropleths (`satyart_normal` terracotta / `satyart_premium` indigo + detached colorbar sync) and plain polygon geometry maps |
| Batch A | **NetworkX** | `3.7` / `3.6.1` | `MatplotlibAdapter` | **Verified** | **Verified** | Force-directed graphs with `#C85032` (`normal`) / `#3C3499` (`premium`) nodes, crisp outlines & subtle edges |
| Batch A | **Yellowbrick** | `1.5` (Py 3.12) | `MatplotlibAdapter` | **Verified (Py 3.12)** | **Verified (Py 3.12)** | Visualizer wrapper (`PCA`, `Rank2D`). *Limitation:* Upstream `ResidualsPlot` fails in `yellowbrick 1.5` under `scikit-learn >= 1.6` due to sklearn tag changes unrelated to SatyArt |
| Batch A | **Missingno** | `0.5.2` (Py 3.12) | `MatplotlibAdapter` | **Verified (Py 3.12)** | **Verified (Py 3.12)** | `msno.bar`, `msno.matrix`, `msno.heatmap` across both styles |
| Batch B | **Plotly** | `7.2.0` / `7.1.0` | `PlotlyAdapter` | **Verified** | **Verified** | `Bar` (v/h/group/stack + directional `cornerradius`), `Scatter`/`Scattergl`, `Pie`/Donut, `Heatmap`, `Box`, `Violin`, `Histogram`, `Scatterpolar`, `Candlestick`, `Treemap`, `Sunburst`, `Icicle`, `Funnel`, `Waterfall`, `Sankey`, `Indicator`; dotted gridlines (`griddash="dot"`), bidirectional switching |
| Batch B | **Plotly Express** | `7.2.0` / `7.1.0` | `PlotlyAdapter` | **Verified** | **Verified** | 16 PX chart types & facets verified across both styles |
| Batch B | **Altair** | `6.3.0` / `6.3.0` | `AltairAdapter` | **Verified** | **Verified** | Single & layered charts, dotted Vega-Lite grids (`gridDash`), bar corner radii, interactive params & tooltips preserved across style switches |
| Batch B | **Bokeh** | `3.10.2` / `3.10.2` | `BokehAdapter` | **Verified** | **Verified** | `Figure` & `LayoutDOM`, outer-only tuple `border_radius`, dotted grids, `HoverTool` preservation, bidirectional switching |
| Batch B | **PyECharts** | `2.1.0` (Py 3.12) | `PyEChartsAdapter` | **Verified (Py 3.12)** | **Verified (Py 3.12)** | `Bar`, `Line`, `Pie`, `Scatter`, `HeatMap` (`render_embed()` verified with outer bar radii & style switching) |
| Batch C | **Plotnine** | `0.15.9` (Py 3.12) | `PlotnineAdapter` | **Verified (Py 3.12)** | **Verified (Py 3.12)** | Single & grouped `ggplot` rendered to PNG in both styles with safe in-place `Scales` switching |
| Batch C | **HoloViews** | `1.23.2` / `1.23.2` | `HoloViewsAdapter` | **Verified** | **Verified** | `Curve`, `Bars`, `Scatter`, `Area`, `HeatMap`, Bokeh render hook verified in both styles |
| Batch C | **hvPlot** | `0.13.0` / `0.13.0` | `HoloViewsAdapter` | **Verified** | **Verified** | `df.hvplot.*` verified via Bokeh rendering in both styles |
| Batch C | **Polars plotting** | `2.2.0` (Py 3.12) | `AltairAdapter` | **Verified (Py 3.12)** | **Verified (Py 3.12)** | `df.plot.bar`, `df.plot.line`, `df.plot.scatter` routed cleanly through Altair in both styles |

---

## 2. Chart-Wise Compatibility Matrix (Verified Across Both `normal` & `premium`)

| Category | Chart Type | Matplotlib / Seaborn | Plotly / PX | Altair | Bokeh | PyECharts | HoloViews / hvPlot | Plotnine |
|---|---|---|---|---|---|---|---|---|
| Basic | Vertical / Horizontal / Grouped / Stacked Bar | **Verified** | **Verified** | **Verified** | **Verified** | **Verified** | **Verified** | **Verified** |
| Basic | Line / Multi-line / Step / Area / Stacked Area | **Verified** | **Verified** | Universal | **Verified** | **Verified** | **Verified** | Universal |
| Basic | Pie / Donut / Lollipop / Stem | **Verified** | **Verified** | Universal | Universal | **Verified** | Universal | Universal |
| Statistical | Histogram / Box / Violin / KDE / ECDF / Q-Q / Strip / Error Bar / Rug | **Verified** | **Verified** | Universal | Universal | Universal | Universal | Universal |
| Relationship | Scatter / Bubble / Regression / Pair / Joint / Hexbin | **Verified** | **Verified** | Universal | Universal | **Verified** | Universal | Universal |
| Matrix | Heatmap / Correlation (`TwoSlopeNorm`) / Confusion / Clustered | **Verified** | **Verified** | Universal | Universal | **Verified** | Universal | Universal |
| Business & Hierarchical | Funnel / Waterfall / Indicator / Radar / Pareto / Gantt / Treemap / Sunburst / Dendrogram | **Verified** | **Verified** | Universal | Universal | Universal | N/A / Universal | Universal |
| Financial & Advanced | Candlestick / Contour / Polar / 3D / Stream / Network / Choropleth / Combined Subplots | **Verified** | **Verified** | Universal | **Verified** | Universal | Universal | Universal |

## 3. Documented Limitations & Backend Nuances
1. Export support varies cleanly by backend and format (see [EXPORT_COMPATIBILITY.md](EXPORT_COMPATIBILITY.md)): static Matplotlib/Plotnine do not emit interactive HTML, PyECharts supports standalone HTML only (`UnsupportedFormatError` on raster/vector), Bokeh static exports require optional `selenium` + browser driver (`PDF` unsupported), Plotly static exports require optional `kaleido` + Chrome/Edge, and Altair/Polars static exports require optional `vl-convert-python`.
2. Bundled OFL fonts cover Latin/extended-Latin; CJK ideographs fall back cleanly to system CJK fonts if installed.
3. Immutable declarative libraries (`Altair`, `HoloViews`, `hvPlot`, `Plotnine`, `Polars`) require re-assigning the return value: `chart = satyart.beautify(chart, style="...")`.
4. Interactive web backends (`Plotly`, `Altair`, `Bokeh`, `PyECharts`) reference font family stacks via CSS rather than embedding TTF bytes in HTML. When offline fonts are not installed on the viewing browser, standard CSS fallbacks apply.
5. Subplot-level per-row top rules (`premium`) attach to each subplot's top spine (`ax.spines["top"]`), whereas `Plotly`/`Altair`/`Bokeh` express `premium` primarily through `#F5F3ED`/`#FFFEFB` surfaces, serif headings, indigo/teal/gold/coral palette, dotted grids, and micro-radius geometry.
6. Circular donut legend markers apply natively in `Matplotlib`, `Altair` (`symbolType="circle"`), and `PyECharts` (`icon="circle"`). `Plotly` `go.Pie` and `Bokeh` `AnnularWedge` render their native square/wedge legend glyphs without injecting synthetic traces or glyphs.
7. In `Yellowbrick 1.5`, `ResidualsPlot` fails upstream under `scikit-learn >= 1.6` due to sklearn tag incompatibility.
