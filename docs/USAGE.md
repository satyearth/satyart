# SatyArt User Guide

**SatyArt (`satyart` v0.1.0) — One Line. Beautiful Charts.**

SatyArt turns default charts across 16 Python visualization ecosystems into clean, publication-ready charts with a single function call and exports them reliably across raster, vector, and interactive formats — without altering your underlying data, statistical calculations, axis scales, or explicit semantic colors.

---

## Table of Contents

1. [Getting Started](#1-getting-started)
2. [Beautify API (`satyart.beautify`)](#2-beautify-api-satyartbeautify)
3. [Export API (`satyart.export`)](#3-export-api-satyartexport)
4. [Library-Wise Examples (All 16 Ecosystems)](#4-library-wise-examples-all-16-ecosystems)
5. [Chart-Wise Examples](#5-chart-wise-examples)
6. [Troubleshooting](#6-troubleshooting)
7. [Best Practices](#7-best-practices)

---

## 1. Getting Started

### Installation

> **PyPI Status:** SatyArt `0.1.0` is prepared in this repository and **PyPI publication is pending**. Once published to PyPI, install directly via `pip install satyart`. Until then, install from a local clone of the repository.

```bash
# Once published on PyPI:
pip install satyart

# Pre-release install from a local repository clone:
pip install .
```

Core `satyart` requires **zero mandatory third-party dependencies** (`dependencies = []`) and bundles `OFL-1.1` fonts (`DM Sans`, `Lora`, `Inter`) for consistent offline typography.

### Optional Extras (`pyproject.toml`)

Install only the plotting backends or export engines you use:

| Extra | Included Packages | Purpose |
|---|---|---|
| `matplotlib` | `matplotlib>=3.6` | Matplotlib figures and axes |
| `seaborn` | `matplotlib>=3.6`, `seaborn>=0.12` | Seaborn charts and grids |
| `pandas` | `matplotlib>=3.6`, `pandas>=1.5` | `df.plot(...)` charts |
| `plotly` | `plotly>=5.10` | Plotly Graph Objects and Plotly Express |
| `altair` | `altair>=5.0` | Vega-Lite / Altair declarative charts |
| `bokeh` | `bokeh>=3.0` | Interactive Bokeh plots and layouts |
| `pyecharts` | `pyecharts>=2.0` | Interactive ECharts charts |
| `holoviews` | `holoviews>=1.16` | HoloViews charts |
| `plotnine` | `plotnine>=0.12` | Grammar of Graphics `ggplot` charts |
| `export` | `pillow>=9.0`, `kaleido>=0.2.1`, `vl-convert-python>=1.3` | JPEG/WebP conversion + static Plotly/Altair exports |
| `all` | All 9 backend extras above + `hvplot>=0.9` + `export` | Full suite + hvPlot |
| `dev` | `pytest>=7.0`, `build>=1.0`, `twine>=5.0` | Testing and package building |

```bash
# Examples:
pip install ".[export]"
pip install ".[plotly,export]"
pip install ".[all]"
```

Optional domain libraries tested alongside `satyart` that are installed separately when needed:

```bash
pip install networkx geopandas yellowbrick missingno polars selenium
```

### Python Compatibility

- Declared support: `Python >= 3.9` (`3.9` through `3.14`).
- Verified in this repository on **Python `3.12.16`** (all 16 ecosystems) and **Python `3.14.10`**.

### Importing SatyArt

Always import `satyart` directly without an alias:

```python
import satyart
```

### Your First Beautiful Chart

```python
import matplotlib.pyplot as plt
import satyart

months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
accounts = [42, 68, 54, 89, 73, 96]

plt.bar(months, accounts)
plt.title("Monthly Active Accounts")

satyart.beautify()                          # Applies 'normal' (Botanical Terracotta)
satyart.export("first_chart.png", dpi=300)  # Saves 300 DPI PNG
plt.close()
```

---

## 2. Beautify API (`satyart.beautify`)

### Signature

```python
satyart.beautify(target=None, style="normal")
```

### Parameters & Return Value

| Parameter | Type | Default | Description |
|---|---|---|---|
| `target` | `Any \| None` | `None` | Chart, figure, axes, grid, or visualizer object. When `None`, detects the currently active Matplotlib figure (`plt.gcf()`) if `matplotlib.pyplot` is imported and an open figure exists. |
| `style` | `Literal["normal", "premium"]` | `"normal"` | Built-in free style (`"normal"` = **Botanical Terracotta**; `"premium"` = **Premium Editorial**). Both are completely free. |

**Return value:**
- **In-place backends** (`Matplotlib`, `Seaborn`, `Pandas`, `NetworkX`, `GeoPandas`, `Yellowbrick`, `Missingno`, `Plotly`, `Bokeh`, `PyECharts`): mutates and returns the same object (`styled is target`).
- **Declarative / immutable backends** (`Altair`, `HoloViews`, `hvPlot`, `Plotnine`, `Polars`): returns a newly styled chart copy without mutating the original variable.

### Automatic vs. Explicit Targets

```python
import matplotlib.pyplot as plt
import satyart

# Automatic detection: targets the active Matplotlib figure
plt.plot(["Q1", "Q2", "Q3", "Q4"], [12, 19, 17, 25])
plt.title("Quarterly Signups")
fig = satyart.beautify()
plt.close(fig)

# Explicit target (recommended in scripts with multiple figures or non-pyplot libraries)
fig1, ax1 = plt.subplots()
ax1.bar(["A", "B", "C"], [10, 25, 18])

fig2, ax2 = plt.subplots()
ax2.bar(["X", "Y", "Z"], [30, 15, 22])

satyart.beautify(fig1, style="normal")
satyart.beautify(fig2, style="premium")
plt.close("all")
```

When multiple Matplotlib figures are open and you call `satyart.beautify()` with no arguments, **only the current active figure (`fig2`) is styled** — earlier figures stay untouched until passed explicitly or activated with `plt.figure(fig1.number)`.

### Normal vs. Premium Styles & Bidirectional Switching

Both styles are completely free (`"premium"` refers strictly to the editorial visual theme):

- **`style="normal"` (Default — Botanical Terracotta):** Warm linen canvas (`#FAF8F4`), burnt terracotta / pine / saffron / aubergine palette (`#C85032`, `#1F6E58`, `#D99B26`, `#5C4D7D`), `DM Sans` typography, dotted gridlines, rounded outer bar caps, and clean horizontal bounded percentage/score tracks where applicable.
- **`style="premium"` (Free Built-In — Premium Editorial):** Ivory paper (`#F5F3ED`) with crisp white plates (`#FFFEFB`), dark top accent rule (`#181A20`), indigo / teal / gold / coral palette (`#3C3499`, `#0E8B7A`, `#C88919`, `#CC5547`), `Lora` serif headings + `Inter` sans body, and uncluttered direct callouts.

Switching back and forth cleanly replaces colors, typography, rules, and helper artists without duplicating titles, legends, gauge tracks, or colorbars:

```python
import matplotlib.pyplot as plt
import satyart

fig, ax = plt.subplots()
ax.barh(["Enterprise", "Mid-Market", "Starter"], [94, 72, 48])
ax.set_xlim(0, 105)
ax.set_xticks([0, 25, 50, 75, 100])
ax.set_title("Retention Index (0-100)")

satyart.beautify(fig, style="normal")
satyart.export("retention_normal.png", fig=fig)

satyart.beautify(fig, style="premium")   # Cleanly removes normal tracks, adds editorial rule + labels
satyart.export("retention_premium.png", fig=fig)

satyart.beautify(fig, style="normal")    # Cleanly reverses back to normal
plt.close(fig)
```

### Declarative Chart Reassignment (`Altair`, `Plotnine`, `HoloViews`, `hvPlot`, `Polars`)

Always capture the returned object for declarative libraries:

```python
import altair as alt
import pandas as pd
import satyart

df = pd.DataFrame({"Month": ["Jan", "Feb", "Mar"], "Sales": [40, 65, 52]})
chart = alt.Chart(df).mark_bar().encode(x="Month:N", y="Sales:Q")

styled = satyart.beautify(chart, style="premium")
satyart.export("sales.html", fig=styled)
```

### Supported & Unsupported Scenarios

- **Supported:** Non-empty figures, axes, arrays of axes (`df.plot(subplots=True)`), Seaborn grids, Yellowbrick visualizers, GeoPandas axes, Plotly figures, Altair charts, Bokeh `Figure`/`LayoutDOM`, PyECharts charts, Plotnine `ggplot`, HoloViews/hvPlot objects, and Polars `.plot` charts.
- **Raises `InvalidStyleError`:** Any style other than `"normal"` or `"premium"` (including `"Normal"`, `"signature"`, `"editorial"`, `"dark"`, `None`, etc.).
- **Raises `NoActiveChartError`:** Calling `satyart.beautify()` with `target=None` before creating any Matplotlib figure, or passing a closed pyplot figure.
- **Raises `EmptyChartError`:** Calling `satyart.beautify(fig)` on an empty figure (`plt.figure()`, `go.Figure()`) with no plotted data/axes.
- **Raises `UnsupportedChartError`:** Passing arbitrary Python objects (`dict`, `str`, unsupported plotting classes).

---

## 3. Export API (`satyart.export`)

### Signature

```python
satyart.export(
    path,
    fig=None,
    dpi=300,
    transparent=False,
    *,
    overwrite=True,
)
```

### Parameters & Return Value

| Parameter | Type | Default | Description |
|---|---|---|---|
| `path` | `str \| os.PathLike[str]` | *(required)* | Output file path (`str` or `pathlib.Path`). Format is inferred from extension (`.png`, `.jpg`, `.jpeg`, `.svg`, `.pdf`, `.webp`, `.html`). Parent directory must already exist. |
| `fig` | `Any \| None` | `None` | Chart object to export. If `None`, exports the active Matplotlib figure **without** altering or auto-beautifying it. Required explicitly for non-Matplotlib libraries. |
| `dpi` | `float` | `300` | Raster resolution in dots per inch (`1` to `2400`). Normalized to integer DPI. |
| `transparent` | `bool` | `False` | Export with a transparent background (`png`, `webp`, `svg`, `pdf`). Non-mutating (original chart stays unchanged). Rejected on `jpg`, `jpeg`, and `html`. |
| `overwrite` | `bool` *(keyword-only)* | `True` | When `True`, writes atomically via a temp file in the destination directory and swaps via `os.replace`. Set `overwrite=False` to raise `DestinationExistsError` if `path` exists (including symlinks). |

**Return value:** `pathlib.Path` pointing to the created destination file.

### Supported Export Formats & Practical Examples

```python
from pathlib import Path
import matplotlib.pyplot as plt
import satyart

fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(["Q1", "Q2", "Q3", "Q4"], [42, 68, 54, 89])
ax.set_title("Quarterly Volume")
satyart.beautify(fig, style="premium")

out_dir = Path("outputs")
out_dir.mkdir(exist_ok=True)

# Raster exports (PNG, JPG, JPEG, WebP)
png_path = satyart.export(out_dir / "chart.png", fig=fig, dpi=300)
jpg_path = satyart.export(out_dir / "chart.jpg", fig=fig, dpi=200)
jpeg_path = satyart.export(out_dir / "chart.jpeg", fig=fig, dpi=200)
webp_path = satyart.export(out_dir / "chart.webp", fig=fig, dpi=180)

# Transparent backgrounds (non-destructive: fig retains its surface/paper colors)
trans_png = satyart.export(out_dir / "chart_alpha.png", fig=fig, dpi=300, transparent=True)
trans_webp = satyart.export(out_dir / "chart_alpha.webp", fig=fig, transparent=True)

# Vector exports (SVG paths & PDF Type 42 fonts)
svg_path = satyart.export(out_dir / "chart.svg", fig=fig)
pdf_path = satyart.export(out_dir / "chart.pdf", fig=fig)

# Overwrite protection (raises DestinationExistsError if file already exists)
try:
    satyart.export(png_path, fig=fig, overwrite=False)
except satyart.exceptions.DestinationExistsError as err:
    print("Protected existing file:", err)

plt.close(fig)
```

For interactive **HTML** export:

```python
import plotly.express as px
import satyart

fig = px.bar(x=["A", "B", "C"], y=[25, 60, 40], title="Interactive Share")
satyart.beautify(fig, style="normal")
html_path = satyart.export("outputs/interactive.html", fig=fig)  # Self-contained offline HTML
```

### Optional Export Dependencies & Backend Restrictions

| Format / Backend | Requirement / Limitation |
|---|---|
| `Matplotlib` / `Plotnine` (`png`, `svg`, `pdf`) | Built-in (`svg.fonttype = "path"`, `pdf.fonttype = 42`). |
| `Matplotlib` / `Plotnine` (`jpg`, `jpeg`, `webp`) | Requires `pillow` (`pip install pillow`). |
| `Matplotlib` / `Plotnine` (`html`) | **Unsupported** — raises `UnsupportedFormatError`. |
| `Plotly` (`html`) | Built-in (`include_plotlyjs=True`, self-contained offline HTML). |
| `Plotly` (`png`, `jpg`, `jpeg`, `svg`, `pdf`, `webp`) | Requires `kaleido` plus a local Chromium / Chrome / Edge browser (`pip install kaleido`). |
| `Altair` / `Polars` (`html`) | Built-in (`inline=True` when `vl-convert-python` is present). |
| `Altair` / `Polars` (`png`, `svg`, `pdf`, `jpg`, `jpeg`, `webp`) | Requires `vl-convert-python` (+ `pillow` for JPEG/WebP). |
| `Bokeh` (`html`) | Built-in (`INLINE` BokehJS). |
| `Bokeh` (`png`, `jpg`, `jpeg`, `svg`, `webp`) | Requires `selenium` + installed browser webdriver (+ `pillow` for JPEG/WebP). |
| `Bokeh` (`pdf`) | **Unsupported** — raises `UnsupportedFormatError`. |
| `HoloViews` / `hvPlot` | Uses Matplotlib or Bokeh exporter matching active backend (`pdf` raises `UnsupportedFormatError` on Bokeh backend); `html` is built-in. |
| `PyECharts` (`html`) | Built-in; all static raster/vector formats raise `UnsupportedFormatError`. |

### Export Error Handling

All export errors derive from `satyart.exceptions.SatyArtError`:
- `InvalidDestinationError` — Missing extension, directory destination, empty/invalid path, or missing parent directory.
- `DestinationExistsError` — File (or symlink) already exists and `overwrite=False`.
- `UnsupportedFormatError` — Unknown extension or unsupported format for that backend.
- `InvalidExportOptionError` — `dpi` outside `1..2400`, non-bool `transparent`/`overwrite`, or `transparent=True` on `.jpg`, `.jpeg`, `.html`.
- `MissingExportDependencyError` — Optional exporter package (`pillow`, `kaleido`, `vl-convert-python`, `selenium`) or browser runtime missing.
- `NoActiveChartError` / `EmptyChartError` / `ExportError` — No open figure, empty chart, or filesystem/backend render failure (atomic staging leaves existing destination untouched).

---

## 4. Library-Wise Examples (All 16 Ecosystems)

> Examples below use minimal synthetic data so every snippet runs offline out of the box.

### 1. Matplotlib
Install: `pip install ".[matplotlib]"`
```python
import matplotlib.pyplot as plt
import satyart

fig, ax = plt.subplots()
ax.bar(["Q1", "Q2", "Q3", "Q4"], [42, 68, 54, 89])
ax.set_title("Quarterly Revenue")

satyart.beautify(fig, style="normal")
satyart.export("mpl_normal.png", fig=fig)
satyart.beautify(fig, style="premium")
satyart.export("mpl_premium.pdf", fig=fig)
plt.close(fig)
```
*Limitations:* No `.html` export (`UnsupportedFormatError`). `pillow` required for `.jpg`/`.jpeg`/`.webp`.

### 2. Seaborn
Install: `pip install ".[seaborn]"`
```python
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import satyart

df = pd.DataFrame({"Group": ["A", "B", "A", "B"], "Score": [72, 85, 68, 91], "Stage": ["S1", "S1", "S2", "S2"]})
fig, ax = plt.subplots()
sns.barplot(data=df, x="Stage", y="Score", hue="Group", ax=ax)
ax.set_title("Cohort Comparison")

satyart.beautify(fig, style="premium")
satyart.export("seaborn_bar.png", fig=fig)
plt.close(fig)

# Seaborn Grids (pass grid object explicitly for FacetGrid / PairGrid / JointGrid / ClusterGrid)
fg = sns.FacetGrid(df, col="Group")
fg.map_dataframe(sns.barplot, x="Stage", y="Score")
satyart.beautify(fg, style="normal")
satyart.export("seaborn_facet.png", fig=fg)
plt.close(fg.figure)
```
*Limitations:* `fig=None` detects `plt.gcf()`; pass `fg`/`pg`/`jg`/`cg` explicitly for multi-axes Seaborn Grid objects.

### 3. Pandas Plotting
Install: `pip install ".[pandas]"`
```python
import matplotlib.pyplot as plt
import pandas as pd
import satyart

df = pd.DataFrame({"Revenue": [40, 65, 52, 88], "Profit": [15, 28, 21, 39]}, index=["Q1", "Q2", "Q3", "Q4"])
ax = df.plot(kind="bar", title="Financial Performance")
satyart.beautify(ax, style="normal")
satyart.export("pandas_normal.png", fig=ax)

# For subplots=True (returns an ndarray of Axes), pass `axes` explicitly:
axes = df.plot(subplots=True)
satyart.beautify(axes, style="premium")
satyart.export("pandas_subplots.png", fig=axes)
plt.close("all")
```
*Limitations:* When `df.plot(subplots=True)` returns a NumPy `ndarray` of `Axes`, pass `axes` (or `axes[0].figure`) explicitly to both `beautify()` and `export()`.

### 4. Plotly (`plotly.graph_objects`)
Install: `pip install ".[plotly,export]"`
```python
import plotly.graph_objects as go
import satyart

fig = go.Figure(data=[go.Bar(x=["Jan", "Feb", "Mar"], y=[42, 68, 54], name="Orders")])
fig.update_layout(title="Monthly Orders")

satyart.beautify(fig, style="normal")
satyart.export("plotly_normal.html", fig=fig)      # Offline HTML (no kaleido needed)
satyart.beautify(fig, style="premium")
satyart.export("plotly_premium.png", fig=fig)      # Requires kaleido + Chrome/Edge/Chromium
```
*Limitations:* Static exports (`.png`/`.svg`/`.pdf`/`.jpg`/`.webp`) require `kaleido` plus Chromium/Chrome/Edge; donut traces keep native square legend glyphs.

### 5. Plotly Express (`plotly.express`)
Install: `pip install ".[plotly,export]"`
```python
import plotly.express as px
import satyart

fig = px.scatter(x=[10, 25, 45, 70], y=[18, 40, 52, 85], title="Growth Trend")
satyart.beautify(fig, style="premium")
satyart.export("px_scatter.html", fig=fig)
satyart.export("px_scatter.svg", fig=fig)         # Requires kaleido
```
*Limitations:* Same as Plotly Graph Objects; explicit `fig=` required.

### 6. Altair
Install: `pip install ".[altair,export]"`
```python
import altair as alt
import pandas as pd
import satyart

df = pd.DataFrame({"Month": ["Jan", "Feb", "Mar"], "Volume": [42, 68, 54]})
chart = alt.Chart(df).mark_bar().encode(x="Month:N", y="Volume:Q", tooltip=["Month", "Volume"]).properties(title="Altair Volume")

chart_n = satyart.beautify(chart, style="normal")
satyart.export("altair_normal.html", fig=chart_n)

chart_p = satyart.beautify(chart_n, style="premium")
satyart.export("altair_premium.png", fig=chart_p)  # Requires vl-convert-python
```
*Limitations:* Immutable/declarative — assign the returned object. Static `.png`/`.svg`/`.pdf` require `vl-convert-python`; `.jpg`/`.webp` also require `pillow`.

### 7. Bokeh
Install: `pip install ".[bokeh]"`
```python
from bokeh.plotting import figure as bk_figure
import satyart

p = bk_figure(x_range=["Jan", "Feb", "Mar"], title="Bokeh Volume", width=520, height=340)
p.vbar(x=["Jan", "Feb", "Mar"], top=[42, 68, 54], width=0.5)

satyart.beautify(p, style="normal")
satyart.export("bokeh_normal.html", fig=p)         # Offline HTML built-in
satyart.beautify(p, style="premium")
# Static PNG/SVG/JPG/WebP export requires optional `selenium` + browser webdriver:
# satyart.export("bokeh_premium.png", fig=p)
```
*Limitations:* Native PDF export is unsupported (`UnsupportedFormatError`); static image/SVG exports require `selenium` + webdriver. Explicit `fig=` required.

### 8. PyECharts
Install: `pip install ".[pyecharts]"`
```python
from pyecharts.charts import Bar
from pyecharts import options as opts
import satyart

bar = (
    Bar()
    .add_xaxis(["Jan", "Feb", "Mar"])
    .add_yaxis("Volume", [42, 68, 54])
    .set_global_opts(title_opts=opts.TitleOpts(title="PyECharts Monthly Volume"))
)

satyart.beautify(bar, style="normal")
satyart.beautify(bar, style="premium")
satyart.export("pyecharts_premium.html", fig=bar)
```
*Limitations:* Exports `.html` only; all raster/vector extensions raise `UnsupportedFormatError`. Generated HTML references the ECharts JS CDN by default. Explicit `fig=` required.

### 9. Plotnine
Install: `pip install ".[plotnine]"`
```python
import pandas as pd
import plotnine as p9
import satyart

df = pd.DataFrame({"Month": ["Jan", "Feb", "Mar"], "Volume": [42, 68, 54]})
gg = p9.ggplot(df, p9.aes(x="Month", y="Volume")) + p9.geom_col() + p9.labs(title="Plotnine Volume")

gg_normal = satyart.beautify(gg, style="normal")
satyart.export("plotnine_normal.png", fig=gg_normal)

gg_premium = satyart.beautify(gg_normal, style="premium")
satyart.export("plotnine_premium.svg", fig=gg_premium)
```
*Limitations:* Declarative — reassign the returned `ggplot`. Does not support `.html` export (`UnsupportedFormatError`).

### 10. HoloViews
Install: `pip install ".[holoviews]"` (+ Matplotlib or Bokeh installed)
```python
import holoviews as hv
import satyart

hv.extension("bokeh")
curve = hv.Curve([(1, 10), (2, 24), (3, 19), (4, 32)], label="Growth").opts(title="HoloViews Curve")

styled_n = satyart.beautify(curve, style="normal")
satyart.export("holoviews_normal.html", fig=styled_n)

styled_p = satyart.beautify(styled_n, style="premium")
# On Bokeh backend, HTML is built-in; PNG/SVG/JPG/WebP requires selenium; PDF is unsupported.
# On `hv.extension("matplotlib")`, PNG/JPG/JPEG/SVG/PDF/WebP export natively without selenium.
```
*Limitations:* Reassign the returned object. Static/vector export capability depends on the active HoloViews backend (`matplotlib` vs `bokeh`).

### 11. hvPlot
Install: `pip install ".[all]"` (or `holoviews` + `hvplot` + `pandas`)
```python
import hvplot.pandas  # noqa: F401
import pandas as pd
import satyart

df = pd.DataFrame({"Quarter": ["Q1", "Q2", "Q3", "Q4"], "Revenue": [38, 54, 49, 77]})
plot = df.hvplot.bar(x="Quarter", y="Revenue", title="hvPlot Revenue")

styled_n = satyart.beautify(plot, style="normal")
satyart.export("hvplot_normal.html", fig=styled_n)

styled_p = satyart.beautify(styled_n, style="premium")
satyart.export("hvplot_premium.html", fig=styled_p)
```
*Limitations:* Declarative wrapper routed through HoloViews — capture return value and pass `fig=` explicitly.

### 12. NetworkX
Install: `pip install matplotlib networkx`
```python
import matplotlib.pyplot as plt
import networkx as nx
import satyart

fig, ax = plt.subplots()
G = nx.karate_club_graph()
pos = nx.spring_layout(G, seed=5)
nx.draw(G, pos=pos, ax=ax, node_size=120)
ax.set_title("Network Topology")

satyart.beautify(ax, style="normal")
satyart.export("network_normal.png", fig=fig)
satyart.beautify(ax, style="premium")
satyart.export("network_premium.svg", fig=fig)
plt.close(fig)
```
*Limitations:* Matplotlib-backed; HTML export unsupported.

### 13. GeoPandas
Install: `pip install matplotlib geopandas`
```python
import geopandas as gpd
import matplotlib.pyplot as plt
from shapely.geometry import Polygon
import satyart

gdf = gpd.GeoDataFrame(
    {"Region": ["West", "Central", "North"], "Index": [38, 72, 91]},
    geometry=[
        Polygon([(0, 0), (1, 0), (1, 1), (0, 1)]),
        Polygon([(1, 0), (2, 0), (2, 1), (1, 1)]),
        Polygon([(0, 1), (1, 1), (1, 2), (0, 2)]),
    ],
)
ax = gdf.plot(column="Index", legend=True)
ax.set_title("Regional Index")
ax.set_axis_off()

satyart.beautify(ax, style="normal")
satyart.export("geopandas_normal.png", fig=ax)
satyart.beautify(ax, style="premium")
satyart.export("geopandas_premium.png", fig=ax)
plt.close(ax.figure)
```
*Limitations:* SatyArt synchronizes both the choropleth palette and attached GeoPandas colorbar cleanly on Matplotlib figures.

### 14. Yellowbrick
Install: `pip install matplotlib yellowbrick scikit-learn`
```python
import matplotlib.pyplot as plt
import numpy as np
from yellowbrick.features import PCA
import satyart

rng = np.random.default_rng(42)
X = rng.normal(size=(40, 4))
y = rng.integers(0, 2, size=40)

viz = PCA(classes=["Class A", "Class B"])
viz.fit_transform(X, y)
viz.finalize()

satyart.beautify(viz, style="normal")
satyart.export("yellowbrick_pca_normal.png", fig=viz)
satyart.beautify(viz, style="premium")
satyart.export("yellowbrick_pca_premium.png", fig=viz)
plt.close(viz.fig)
```
*Limitations:* Upstream `yellowbrick 1.5`'s `ResidualsPlot` fails under `scikit-learn >= 1.6` due to upstream estimator tag changes unrelated to SatyArt. Explicit visualizer passing recommended.

### 15. Missingno
Install: `pip install matplotlib missingno`
```python
import matplotlib.pyplot as plt
import missingno as msno
import numpy as np
import pandas as pd
import satyart

df = pd.DataFrame({"A": [1, 2, np.nan, 4], "B": [np.nan, 2, 3, np.nan], "C": [1, 2, 3, 4]})
ax = msno.bar(df)
satyart.beautify(ax, style="normal")
satyart.export("missingno_normal.png", fig=ax)
satyart.beautify(ax, style="premium")
satyart.export("missingno_premium.png", fig=ax)
plt.close(ax.figure)
```
*Limitations:* Verified with `msno.bar`, `msno.matrix`, and `msno.heatmap`; static/vector exports follow Matplotlib rules.

### 16. Polars Plotting
Install: `pip install polars altair` (+ `vl-convert-python` for static image export)
```python
import polars as pl
import satyart

pl_df = pl.DataFrame({"Month": ["Jan", "Feb", "Mar"], "Volume": [40, 65, 52]})
chart = pl_df.plot.bar(x="Month", y="Volume")

styled_n = satyart.beautify(chart, style="normal")
satyart.export("polars_normal.html", fig=styled_n)

styled_p = satyart.beautify(styled_n, style="premium")
satyart.export("polars_premium.png", fig=styled_p)  # Requires vl-convert-python
```
*Limitations:* Polars `.plot` builds Altair/Vega-Lite charts internally — reassign the returned chart and follow Altair export dependencies.

---

## 5. Chart-Wise Examples

All chart patterns below have been verified in the SatyArt test suite and visual galleries:

### Basic Charts (Bar, Horizontal Bar, Grouped Bar, Stacked Bar, Line, Area, Pie, Donut)

```python
import matplotlib.pyplot as plt
import numpy as np
import satyart

months = ["Jan", "Feb", "Mar", "Apr"]
a = [42, 68, 54, 89]
b = [26, 44, 38, 57]

# Vertical, Grouped, Stacked Bar & Line / Area
fig, axes = plt.subplots(2, 2, figsize=(10, 7))
axes[0, 0].bar(months, a)
axes[0, 0].set_title("Vertical Bar")

x = np.arange(len(months))
axes[0, 1].bar(x - 0.16, a, width=0.3, label="Pipeline")
axes[0, 1].bar(x + 0.16, b, width=0.3, label="Closed")
axes[0, 1].set_xticks(x, months)
axes[0, 1].legend()
axes[0, 1].set_title("Grouped Bar")

axes[1, 0].fill_between(x, a, alpha=0.35)
axes[1, 0].plot(x, a, label="Series A")
axes[1, 0].fill_between(x, b, alpha=0.25)
axes[1, 0].plot(x, b, label="Series B")
axes[1, 0].set_xticks(x, months)
axes[1, 0].legend()
axes[1, 0].set_title("Overlapping Area")

axes[1, 1].pie([42, 29, 29], labels=None, wedgeprops={"width": 0.34})
axes[1, 1].text(0, 0, "100%", ha="center", va="center", fontweight="bold")
axes[1, 1].legend(["A 42%", "B 29%", "C 29%"], loc="lower center", bbox_to_anchor=(0.5, -0.18), ncol=3)
axes[1, 1].set_title("Donut")

satyart.beautify(fig, style="normal")
satyart.export("basic_charts.png", fig=fig)
plt.close(fig)
```

- **Horizontal Bar Gauge Tracks:** Under `style="normal"`, horizontal bar charts explicitly bounded to `0–100` or `0–1` (e.g. `ax.set_xlim(0, 100)` or retention/score index labels) display subtle `#EFEBE2` gauge tracks. Unbounded bars (such as dollar revenue or unit counts) keep clean open canvas space with zero fabricated tracks.
- **Stacked Bars & Pie:** Use `ax.bar(..., bottom=...)` for stacked bars and `ax.pie(...)` (without `wedgeprops={"width": ...}`) for full pies.

### Statistical Charts (Histogram, Box, Violin, KDE, ECDF)

```python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import satyart

rng = np.random.default_rng(7)
df = pd.DataFrame({
    "group": ["Control"] * 80 + ["Treatment"] * 80,
    "score": np.concatenate([rng.normal(50, 10, 80), rng.normal(64, 9, 80)]),
})

fig, axes = plt.subplots(2, 2, figsize=(10, 7))
axes[0, 0].hist(df["score"], bins=15)
axes[0, 0].set_title("Histogram")

sns.boxplot(data=df, x="group", y="score", ax=axes[0, 1])
axes[0, 1].set_title("Box Plot")

sns.violinplot(data=df, x="group", y="score", ax=axes[1, 0])
axes[1, 0].set_title("Violin Plot")

sns.ecdfplot(data=df, x="score", hue="group", ax=axes[1, 1])
axes[1, 1].set_title("ECDF Plot")

satyart.beautify(fig, style="premium")
satyart.export("statistical_charts.png", fig=fig)
plt.close(fig)
```

*(Also verified: `sns.kdeplot`, `sns.stripplot`, `sns.rugplot`, `scipy.stats.probplot` Q-Q plots, and `ax.errorbar`.)*

### Relationship Charts (Scatter, Bubble, Regression, Hexbin)

```python
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import satyart

rng = np.random.default_rng(12)
x = np.linspace(10, 90, 25)
y = 0.85 * x + rng.normal(0, 6, 25)
sizes = rng.uniform(50, 320, 25)

fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(13, 4))
ax1.scatter(x, y, s=sizes, alpha=0.7)
ax1.set_title("Bubble Chart")

sns.regplot(x=x, y=y, ax=ax2)
ax2.set_title("Regression")

ax3.hexbin(rng.normal(size=800), rng.normal(size=800), gridsize=15)
ax3.set_title("Hexbin")

satyart.beautify(fig, style="normal")
satyart.export("relationships.png", fig=fig)
plt.close(fig)
```

### Matrix Charts (Heatmap, Correlation Matrix, Confusion Matrix)

```python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import satyart

rng = np.random.default_rng(42)
corr = pd.DataFrame(rng.normal(size=(40, 4)), columns=["A", "B", "C", "D"]).corr()
cm = np.array([[42, 4, 2], [3, 38, 5], [1, 4, 45]])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=ax1)
ax1.set_title("Correlation Matrix")

sns.heatmap(cm, annot=True, fmt="d", ax=ax2)
ax2.set_title("Confusion Matrix")

satyart.beautify(fig, style="premium")
satyart.export("matrices.png", fig=fig)
plt.close(fig)
```

### Business, Financial, Hierarchical & Geographical Charts

- **Business (`Radar / Polar`, `Waterfall`, `Funnel`, `Indicator`, `Pareto`, `Gantt`):**

```python
# Plotly Waterfall
import plotly.graph_objects as go
import satyart

wf = go.Figure(
    go.Waterfall(
        x=["Start", "Sales", "Refunds", "Tax", "Net"],
        measure=["absolute", "relative", "relative", "relative", "total"],
        y=[100, 60, -15, -20, 0],
    )
)
wf.update_layout(title="Cash Flow Waterfall")
satyart.beautify(wf, style="normal")
satyart.export("waterfall.html", fig=wf)
```

```python
# Matplotlib Polar / Radar
import matplotlib.pyplot as plt
import numpy as np
import satyart

fig = plt.figure(figsize=(5, 4.5))
ax = fig.add_subplot(111, projection="polar")
theta = np.linspace(0, 2 * np.pi, 5, endpoint=False)
vals = [4, 5, 3, 5, 4]
ax.plot(np.append(theta, theta[0]), np.append(vals, vals[0]))
ax.fill(theta, vals, alpha=0.25)
ax.set_title("Capability Radar")

satyart.beautify(fig, style="premium")
satyart.export("radar.png", fig=fig)
plt.close(fig)
```

- **Financial (`Candlestick` via Plotly):**

```python
import plotly.graph_objects as go
import satyart

cfig = go.Figure(
    data=[
        go.Candlestick(
            x=["Mon", "Tue", "Wed", "Thu", "Fri"],
            open=[102, 108, 106, 114, 112],
            high=[110, 113, 115, 119, 121],
            low=[100, 104, 103, 110, 111],
            close=[108, 106, 114, 112, 118],
        )
    ]
)
cfig.update_layout(title="Equity OHLC", xaxis_rangeslider_visible=False)
satyart.beautify(cfig, style="normal")
satyart.export("candlestick.html", fig=cfig)
```

- **Hierarchical (`Treemap` / `Sunburst` via Plotly Express, `Dendrogram` via SciPy/Matplotlib):** See `px.treemap`, `px.sunburst`, and `scipy.cluster.hierarchy.dendrogram` in `examples/generate_all_charts_showcase.py`.
- **Geographical (`Choropleth` via GeoPandas):** See GeoPandas section above (`gdf.plot(column="...", legend=True)`).
- **Advanced & Combined Subplots (`Contour`, `Streamplot`, `3D Scatter/Wireframe`, `Network Graph`, Multi-Panel Subplots):** Verified across multi-axis Matplotlib figures (`plt.subplots(3, 3)`), 3D projections, polar projections, and dual-axis (`twinx()`) layouts.

---

## 6. Troubleshooting

| Symptom / Exception | Cause & Solution |
|---|---|
| `MissingExportDependencyError` | An optional exporter is not installed. Run the exact install command printed in the exception message (e.g. `pip install pillow`, `pip install kaleido`, `pip install vl-convert-python`, or `pip install selenium`). |
| `NoActiveChartError` | Called `satyart.beautify()` or `satyart.export("out.png")` with no active Matplotlib figure, or after calling `plt.close(fig)`. Create a chart first or pass `fig=fig` / `target=fig` explicitly. |
| `EmptyChartError` | Passed an empty `plt.figure()` or `go.Figure()` with no traces or axes. Add at least one plot before beautifying or exporting. |
| `UnsupportedChartError` | Passed a raw DataFrame, NumPy array, or unsupported object, or forgot `fig=` for Plotly/Altair/Bokeh/PyECharts/Plotnine. Pass the chart/figure object itself. |
| `UnsupportedFormatError` | Requested an unsupported extension or backend combination (e.g. `.html` on Matplotlib/Plotnine, any raster/vector format on PyECharts, `.pdf` on Bokeh). Choose a format supported by that backend (see [Export Compatibility](EXPORT_COMPATIBILITY.md)). |
| `InvalidStyleError` | Supplied an unknown style string (`"editorial"`, `"dark"`, `"NORMAL"`). Only `"normal"` (default) and `"premium"` are valid (case-sensitive lowercase). |
| `InvalidDestinationError` | Missing file extension, path points to an existing directory, empty string, or parent directory does not exist. Create parent folders first (`path.parent.mkdir(parents=True, exist_ok=True)`). |
| `DestinationExistsError` | File (or symlink) already exists and `overwrite=False`. Set `overwrite=True` (default) or choose a new filename. |
| **Font differences across SVG/PDF vs HTML** | Matplotlib `.svg` converts text to crisp vector paths (`svg.fonttype = "path"`) and `.pdf` embeds Type 42 fonts (`pdf.fonttype = 42`), so offline renders always match `DM Sans` / `Lora` / `Inter`. Interactive web HTML exports (`Plotly`, `Altair`, `Bokeh`, `PyECharts`) reference font families via CSS and fall back cleanly to system fonts if the viewing browser lacks those local fonts. |
| **Kaleido / Selenium browser errors** | `kaleido >= 1.x` requires Google Chrome, Microsoft Edge, or Chromium installed locally on the machine; `Bokeh` static export requires `selenium` plus a matching browser webdriver (`chromedriver` / `geckodriver`). Interactive `.html` exports work without either. |
| **Yellowbrick `ResidualsPlot` error** | `yellowbrick 1.5`'s `ResidualsPlot` fails upstream under `scikit-learn >= 1.6` due to estimator tag API changes unrelated to SatyArt. Use supported visualizers (`PCA`, `Rank2D`, etc.) or upgrade once upstream Yellowbrick releases a fix. |

---

## 7. Best Practices

1. **Finalize data, labels, scales, and legends before calling `satyart.beautify()`:** Call plotting functions, `.set_title(...)`, `.set_xlim(...)`, `.legend(...)`, and `plt.yscale(...)` first, then run `satyart.beautify(...)`, then call `satyart.export(...)`.
2. **Pass explicit handles in multi-chart code:** Pass `fig` / `ax` / `chart` explicitly in scripts or dashboards (`satyart.beautify(fig)` / `satyart.export(path, fig=fig)`), and remember declarative libraries (`Altair`, `Plotnine`, `HoloViews`, `hvPlot`, `Polars`) require reassignment: `chart = satyart.beautify(chart)`.
3. **Preserve semantic colors explicitly:** If specific bars or points encode semantic meaning (e.g., green `#2ECC71` for profit, red `#E74C3C` for loss), specify those colors directly — SatyArt detects and preserves user-specified semantic colors automatically.
4. **Choose the right format:**
   - Papers, reports, slide decks, web crispness: `.svg` or `.pdf` (vector; use `.png` at `dpi=300` where raster is required; `.png` / `.webp` with `transparent=True` for overlays).
   - Interactive exploration & sharing: `.html` (`Plotly`, `Altair`, `Bokeh`, `HoloViews` generate self-contained offline HTML files).
5. **Choosing `normal` vs. `premium`:**
   - Use **`normal` (Botanical Terracotta)** for warm, approachable product/analytics storytelling, dashboards, and `0–100` retention/score progress visuals.
   - Use **`premium` (Premium Editorial)** for whitepapers, editorial reports, board decks, and data journalism needing serif titles, crisp top rules, and direct numeric callouts.
6. **Workflow environments:**
   - **Jupyter Notebook / JupyterLab / Google Colab:** Create charts normally, inspect styled outputs inline, call `satyart.export(...)` when saving deliverables, and close temporary Matplotlib figures (`plt.close(fig)`) when generating many charts in loops. On Colab, install optional backends once per session via `!pip install ...` as needed.
   - **VS Code Interactive Window / Headless Python Scripts:** In batch scripts with no GUI display, set `matplotlib.use("Agg")` before importing `matplotlib.pyplot`, and always close figures after `satyart.export(...)` to keep memory flat.
