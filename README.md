# SatyArt — One Line. Beautiful Charts.

SatyArt (`satyart`) is a universal Python chart beautification and export library that transforms existing visualizations across 16 major Python plotting libraries into consistent, publication-ready charts — and exports them cleanly to PNG, JPG/JPEG, SVG, PDF, HTML, and WebP — without altering your underlying data, statistical calculations, or analytical meaning.

---

## Installation

> Note: `satyart` (`0.1.0`) is release-ready in this repository and is not yet published on PyPI. Install locally from source:

```bash
pip install .
# Or editable development install with optional export engines:
pip install -e ".[export]"
```

Core `satyart` has **zero mandatory dependencies**, bundles legally redistributable OFL-1.1 fonts (`DM Sans`, `Lora`, `Inter`) for offline cross-platform consistency, runs 100% locally with zero telemetry or runtime downloads, and lazily integrates with installed plotting and export backends.

---

## Built-In Visual Styles

`satyart.beautify()` provides **two completely free built-in styles**:

| Style | Aesthetic Identity | Colors & Surfaces | Typography |
|---|---|---|---|
| `normal` *(default)* | **Botanical Terracotta** | Warm linen `#FAF8F4`, Terracotta `#C85032`, Forest Pine `#1F6E58`, Saffron `#D99B26`, Aubergine `#5C4D7D` | `DM Sans` |
| `premium` *(free built-in)* | **Premium Editorial** | Warm ivory paper `#F5F3ED` / `#FFFEFB`, Indigo `#3C3499`, Teal `#0E8B7A`, Gold `#C88919`, Coral `#CC5547` | `Lora` serif headings + `Inter` sans body |

---

## Quick Start

### Implicit Active Figure (Matplotlib / Seaborn / Pandas / NetworkX)

```python
import matplotlib.pyplot as plt
import satyart

plt.bar(["Jan", "Feb", "Mar", "Apr"], [42, 68, 54, 89])
plt.title("Monthly Volume")

satyart.beautify()                          # Default 'normal' (Botanical Terracotta)
satyart.export("chart.png", dpi=300)        # High-resolution raster export

satyart.beautify(style="premium")           # Free built-in Premium Editorial style
satyart.export("chart.pdf")                 # Vector PDF export
satyart.export("chart.png", transparent=True)
```

### Explicit Chart or Figure Object

```python
import plotly.express as px
import satyart

fig = px.bar(x=["A", "B", "C"], y=[20, 50, 35], title="Category Volume")
satyart.beautify(fig, style="premium")
satyart.export("chart.html", fig=fig)       # Self-contained offline interactive HTML
satyart.export("chart.svg", fig=fig)        # Vector SVG (requires `kaleido`)
```

For immutable / declarative libraries (**Altair**, **HoloViews**, **hvPlot**, **Plotnine**, **Polars**), assign the returned object:

```python
import altair as alt
import satyart

chart = alt.Chart(df).mark_bar().encode(x="month:N", y="volume:Q")
chart = satyart.beautify(chart, style="normal")
```

---

## Visual Showcases

Generated directly using `satyart.beautify()` via [examples/generate_reference_gallery.py](examples/generate_reference_gallery.py) and [examples/generate_all_charts_showcase.py](examples/generate_all_charts_showcase.py):

- **Master 9 Reference Charts:**
  - [Before](examples/output/before/master_9.png) · [Normal (`Botanical Terracotta`)](examples/output/normal/master_9.png) · [Premium (`Premium Editorial`)](examples/output/premium/master_9.png)
  - Side-by-Side Comparisons: [Before vs Normal](examples/output/comparisons/before_vs_normal_master9.png) · [Before vs Premium](examples/output/comparisons/before_vs_premium_master9.png) · [Normal vs Premium](examples/output/comparisons/normal_vs_premium_master9.png)
- **Extended Chart Categories:**
  - Statistical: [Normal](examples/output/normal/statistical.png) · [Premium](examples/output/premium/statistical.png)
  - Relationship & Matrix: [Normal](examples/output/normal/relationship_matrix.png) · [Premium](examples/output/premium/relationship_matrix.png)
  - Advanced & Combined: [Normal](examples/output/normal/advanced_combined.png) · [Premium](examples/output/premium/advanced_combined.png)

---

## Supported Ecosystems (16 Libraries Verified)

- **Matplotlib Ecosystem:** Matplotlib (`3.11.2`), Seaborn (`0.13.2`), Pandas plotting (`3.1.x`), GeoPandas (`1.2.1`), NetworkX (`3.6.1`/`3.7`), Yellowbrick (`1.5`), Missingno (`0.5.2`)
- **Interactive Backends:** Plotly (`7.x`), Plotly Express (`7.x`), Altair (`6.3.0`), Bokeh (`3.10.2`), PyECharts (`2.1.0`)
- **Additional Ecosystems:** Plotnine (`0.15.9`), HoloViews (`1.23.2`), hvPlot (`0.13.0`), Polars plotting (`2.2.0`)

See [docs/API.md](docs/API.md), [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md), and [docs/EXPORT_COMPATIBILITY.md](docs/EXPORT_COMPATIBILITY.md) for the complete API specification, export format matrix, Python `3.12.16` & `3.14.10` test results, and documented limitations.

---

## Scope & Guarantees

- **Two Public Functions Only:** `satyart.beautify()` and `satyart.export()`.
- **Export Showcases:** Generated via [examples/generate_export_showcase.py](examples/generate_export_showcase.py), with sample static/vector outputs under [examples/output/exports/](examples/output/exports/) (`normal/`, `premium/`).
- **Idempotent & Reversible:** Repeated calls and switching between `normal` and `premium` do not duplicate labels, baseline lines, gauge tracks, colorbars, or mutate global plotting configuration (`rcParams`).
- **Safe Atomic Exports:** Validates extensions, destinations, `dpi`, transparency support, and optional dependencies upfront, writing atomically via same-directory staging files so failed exports never corrupt existing files.
- **Data-Preserving:** Bar heights, line values, scatter coordinates, semantic user colors, error bars, axis scales, and interactive hover tooltips remain intact. Exporting never auto-beautifies or alters the source chart.

## Contributing

```bash
git clone https://github.com/satyearth/satyart.git
cd satyart
pip install -e ".[all,dev]"
python -m pytest
```

Please keep public API changes restricted to `satyart.beautify()` and `satyart.export()`, preserve data/semantic-color/scale fidelity, verify idempotency and bidirectional `normal <-> premium` switching, and avoid runtime network calls or mandatory dependencies in core `satyart`.

## License & Third-Party Fonts

Code is licensed under the MIT License ([LICENSE](LICENSE)). Bundled `DM Sans`, `Lora`, and `Inter` font files in `src/satyart/fonts/` are distributed under the SIL Open Font License 1.1 (`OFL-1.1`); see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
