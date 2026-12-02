# SatyArt

**One Line. Beautiful Charts.**

SatyArt (`satyart`) is a universal Python chart beautification library that transforms existing visualizations into a consistent, modern, publication-ready visual style — without altering your underlying data, statistical calculations, or analytical meaning.

---

## Installation

```bash
pip install satyart
```

Core `satyart` has **zero mandatory heavy dependencies** and uses lazy imports for all visualization backends. Install the optional extras you use, or install alongside your existing plotting stack:

```bash
pip install "satyart[matplotlib]"
pip install "satyart[plotly,altair,bokeh]"
```

---

## Quick Start

### Implicit Active Figure (Matplotlib / Seaborn / Pandas)

```python
import matplotlib.pyplot as plt
import satyart

plt.bar(["Jan", "Feb", "Mar", "Apr"], [40, 65, 52, 88])
plt.title("Monthly Volume")

satyart.beautify()

plt.show()
```

### Explicit Chart or Figure Object

```python
import plotly.express as px
import satyart

fig = px.bar(x=["A", "B", "C"], y=[20, 50, 35], title="Category Volume")
satyart.beautify(fig)
fig.show()
```

For immutable / declarative libraries like **Altair**, **HoloViews**, **hvPlot**, and **Plotnine**, assign the returned chart:

```python
import altair as alt
import satyart

chart = alt.Chart(df).mark_bar().encode(x="month:N", y="volume:Q")
chart = satyart.beautify(chart)
```

---

## Signature Visual Identity

- **Core Series Palette:** `#7959F5` (Purple), `#19BFAE` (Teal), `#E9B92F` (Gold), `#F77E70` (Coral)
- **Surfaces & Chrome:** `#FFFFFF` clean chart surface, `#E5E7EF` subtle horizontal gridlines, `#202438` primary text, `#596174` secondary text, hidden spines and tick marks
- **Chart-Specific Refinements:** Rounded corners on non-stacked bars, smooth round-capped strokes with clean markers on discrete lines, 20% lavender area fills, crisp white-separated donut rings, borderless scatter markers, and a 5-stop purple heatmap scale (`#F0EBFF` → `#7959F5`)

---

## Before & After (Master Reference Gallery)

Generated directly with `examples/generate_reference_gallery.py`:

- Before: [`examples/output/before_gallery.png`](examples/output/before_gallery.png)
- After (`satyart.beautify()`): [`examples/output/after_gallery.png`](examples/output/after_gallery.png)

---

## Supported Libraries

| Ecosystem | Libraries |
|---|---|
| **Matplotlib Ecosystem** | Matplotlib, Seaborn, Pandas plotting, NetworkX *(verified)*; GeoPandas, Yellowbrick, Missingno *(shared Matplotlib adapter)* |
| **Interactive** | Plotly, Plotly Express, Altair, Bokeh *(verified)*; PyECharts *(adapter implemented)* |
| **Additional Ecosystems** | HoloViews, hvPlot *(verified)*; Plotnine, Polars plotting *(adapter implemented)* |

See [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md) for exact tested versions, verified chart types, and documented limitations.

---

## Current Scope & Limitations

- Only `satyart.beautify()` is implemented in `0.1.0`. `satyart.export()` is reserved for a future milestone.
- Fully local execution: zero telemetry, zero external APIs, zero cloud calls.
- Repeated calls to `satyart.beautify(fig)` are idempotent and preserve user-defined semantic colors, axis scales (such as log scales), error bars, annotations, and interactive hover/zoom behaviors.

## License

MIT — see [LICENSE](LICENSE).
