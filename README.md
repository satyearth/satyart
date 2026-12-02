# SatyArt

**One Line. Beautiful Charts.**

SatyArt (`satyart`) is a universal Python chart beautification library that transforms existing visualizations across major Python plotting libraries into consistent, publication-ready charts — without altering your underlying data, statistical calculations, or analytical meaning.

---

## Installation

> Note: `satyart` is currently in active `0.1.0` development and is not yet published on PyPI. Install directly from this repository for local development:

```bash
pip install -e .
```

Core `satyart` has **zero mandatory heavy dependencies**, ships legally redistributable bundled OFL-1.1 fonts (`DM Sans`, `Lora`, `Inter`) for cross-platform consistency, runs 100% locally with zero telemetry or network requests, and lazily integrates with your installed plotting backends.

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

satyart.beautify()  # Default 'normal' (Botanical Terracotta)
# Or select the free editorial style:
# satyart.beautify(style="premium")

plt.show()
```

### Explicit Chart or Figure Object

```python
import plotly.express as px
import satyart

fig = px.bar(x=["A", "B", "C"], y=[20, 50, 35], title="Category Volume")
satyart.beautify(fig, style="premium")
fig.show()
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

- **Batch A (Matplotlib Ecosystem):** Matplotlib (`3.11.2`), Seaborn (`0.13.2`), Pandas plotting (`3.1.x`), GeoPandas (`1.2.1`), NetworkX (`3.6.1`/`3.7`), Yellowbrick (`1.5`), Missingno (`0.5.2`)
- **Batch B (Interactive):** Plotly (`7.x`), Plotly Express (`7.x`), Altair (`6.3.0`), Bokeh (`3.10.2`), PyECharts (`2.1.0`)
- **Batch C (Additional Ecosystems):** Plotnine (`0.15.9`), HoloViews (`1.23.2`), hvPlot (`0.13.0`), Polars plotting (`2.2.0`)

See [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md) for the full compatibility matrix, Python `3.12.16` and `3.14.10` test results, and documented limitations.

---

## Scope & Guarantees

- Only `satyart.beautify(target=None, style="normal")` is implemented in `0.1.0`; `satyart.export()` is planned for a future milestone.
- Idempotent & reversible: repeated calls and switching between `normal` and `premium` do not duplicate labels, baseline lines, gauge tracks, or mutate global plotting configuration (`rcParams`).
- Data-preserving: bar heights, line values, scatter coordinates, semantic user colors, error bars, axis scales, and interactive hover tooltips remain intact.

## License & Third-Party Fonts

Code is licensed under the MIT License ([LICENSE](LICENSE)). Bundled `DM Sans`, `Lora`, and `Inter` font files in `src/satyart/fonts/` are distributed under the SIL Open Font License 1.1 (`OFL-1.1`); see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
