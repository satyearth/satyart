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

## Before & After Visual Galleries

Generated directly with [examples/generate_reference_gallery.py](examples/generate_reference_gallery.py) and [examples/generate_all_charts_showcase.py](examples/generate_all_charts_showcase.py):

- **Master 9 Reference Charts:** [before_gallery.png](examples/output/before_gallery.png) → [after_gallery.png](examples/output/after_gallery.png)
- **Statistical Charts:** [statistical_before.png](examples/output/statistical_before.png) → [statistical_after.png](examples/output/statistical_after.png)
- **Relationship & Matrix Charts:** [relationship_matrix_before.png](examples/output/relationship_matrix_before.png) → [relationship_matrix_after.png](examples/output/relationship_matrix_after.png)
- **Advanced & Combined Charts:** [advanced_combined_before.png](examples/output/advanced_combined_before.png) → [advanced_combined_after.png](examples/output/advanced_combined_after.png)

---

## Supported Libraries

| Ecosystem | Verified Libraries |
|---|---|
| **Batch A — Matplotlib Ecosystem** | Matplotlib (`3.11.2`), Seaborn (`0.13.2`), Pandas plotting (`3.1.x`), GeoPandas (`1.2.1`), NetworkX (`3.6.1`/`3.7`), Yellowbrick (`1.5`), Missingno (`0.5.2`) |
| **Batch B — Interactive** | Plotly (`7.x`), Plotly Express (`7.x`), Altair (`6.3.0`), Bokeh (`3.10.2`), PyECharts (`2.1.0`) |
| **Batch C — Additional Ecosystems** | Plotnine (`0.15.9`), HoloViews (`1.23.2`), hvPlot (`0.13.0`), Polars plotting (`2.2.0`) |

See [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md) for the complete library-wise and chart-wise compatibility matrix, tested Python environments (`3.12.16` and `3.14.10`), and documented limitations.

---

## Current Scope & Limitations

- Only `satyart.beautify()` is implemented in `0.1.0`. `satyart.export()` is reserved for a future milestone.
- Fully local execution: zero telemetry, zero external APIs, zero cloud calls.
- Repeated calls to `satyart.beautify(fig)` are idempotent and preserve user-defined semantic colors, axis scales (such as log scales), error bars, annotations, and interactive hover/zoom behaviors.

## License

MIT — see [LICENSE](LICENSE).
