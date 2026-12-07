# SatyArt

**One Line. Beautiful Charts.**

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/satyearth/satyart/blob/main/examples/satyart.ipynb)

SatyArt turns existing Python charts into clean, cohesive visualizations and exports them across image, vector, and HTML formats without modifying your data or analytical meaning.

---

## Installation

Install from [PyPI](https://pypi.org/project/satyart/).

```bash
pip install satyart
```

Core `satyart` has zero mandatory runtime dependencies and runs locally with zero telemetry. Install your plotting library separately or use an extra such as `pip install "satyart[matplotlib]"`. See the [User Guide](https://github.com/satyearth/satyart/blob/main/docs/USAGE.md#1-install--import) for optional exporters.

---

## Import & Beautify

Create a chart with your plotting library, then apply SatyArt in one line (`import satyart` without aliases):

```python
import satyart

satyart.beautify()                  # Apply default 'normal' style to active chart
satyart.beautify(style="premium")   # Switch to free 'premium' style
satyart.beautify(fig)               # Target an explicit figure or chart object
```

For declarative libraries (`Altair`, `Plotnine`, `HoloViews`, `hvPlot`, `Polars`), reassign the returned chart:

```python
chart = satyart.beautify(chart)
```

---

## Normal vs. Premium

Both built-in styles are completely free (`premium` is a visual style name, not a paid tier):

- **`normal` (Default — Botanical Terracotta):** Warm linen canvas, terracotta/pine/saffron/aubergine palette, `DM Sans` typography, and subtle dotted gridlines.
- **`premium` (Free Built-In — Premium Editorial):** Ivory paper with crisp white plates, top accent rule, indigo/teal/gold/coral palette, and `Lora` + `Inter` typography.

**Before vs. Normal (`Botanical Terracotta`)**

![Before vs Normal](https://raw.githubusercontent.com/satyearth/satyart/main/examples/output/comparisons/before_vs_normal_master9.png)

**Normal vs. Premium (`Premium Editorial`)**

![Normal vs Premium](https://raw.githubusercontent.com/satyearth/satyart/main/examples/output/comparisons/normal_vs_premium_master9.png)

---

## Export

Save beautified charts across `.png`, `.jpg`, `.jpeg`, `.svg`, `.pdf`, `.webp`, and `.html`:

```python
satyart.export("chart.png")                         # Active chart to 300 DPI PNG
satyart.export("chart.png", dpi=150)                # Custom raster DPI
satyart.export("chart.png", transparent=True)       # Transparent background
satyart.export("chart.png", overwrite=False)        # Guard against overwriting
satyart.export("chart.pdf", fig=fig)                # Explicit figure export
```

Export format support depends on each backend and optional exporters (`pillow`, `kaleido`, `vl-convert-python`, `selenium`). See [Export Compatibility](https://github.com/satyearth/satyart/blob/main/docs/EXPORT_COMPATIBILITY.md).

---

## Supported Libraries (16 Verified Ecosystems)

- **Active or explicit handle (in-place):** Matplotlib, Seaborn, Pandas plotting, GeoPandas, NetworkX, Yellowbrick, Missingno
- **Explicit handle required (in-place):** Plotly, Plotly Express, Bokeh, PyECharts
- **Reassign return value (declarative):** Altair, Polars plotting, Plotnine, HoloViews, hvPlot

See the [Compatibility Matrix](https://github.com/satyearth/satyart/blob/main/docs/COMPATIBILITY.md) for verified chart types, library versions, and backend limitations.

---

## Documentation

- [User Guide](https://github.com/satyearth/satyart/blob/main/docs/USAGE.md) — Complete SatyArt workflow across all 16 libraries
- [Quick Reference Cheat Sheet](https://github.com/satyearth/satyart/blob/main/docs/CHEATSHEET.md) — Every SatyArt command on one page
- [API Reference](https://github.com/satyearth/satyart/blob/main/docs/API.md) — Full signatures, parameters, return values, and exceptions
- [Interactive Tutorial](https://github.com/satyearth/satyart/blob/main/examples/satyart.ipynb) ([Open in Colab](https://colab.research.google.com/github/satyearth/satyart/blob/main/examples/satyart.ipynb)) — Short Jupyter/Colab quick-start notebook
- [PyPI](https://pypi.org/project/satyart/) · [GitHub Release](https://github.com/satyearth/satyart/releases/tag/v0.1.0) · [Changelog](https://github.com/satyearth/satyart/blob/main/CHANGELOG.md)
- [Compatibility Matrix](https://github.com/satyearth/satyart/blob/main/docs/COMPATIBILITY.md) & [Export Compatibility](https://github.com/satyearth/satyart/blob/main/docs/EXPORT_COMPATIBILITY.md) — Supported environments, formats, and backend notes

---

## License

Code is released under the [MIT License](https://github.com/satyearth/satyart/blob/main/LICENSE). Bundled `OFL-1.1` fonts are documented in the [third-party notices](https://github.com/satyearth/satyart/blob/main/THIRD_PARTY_NOTICES.md).
