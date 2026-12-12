# SatyArt

**One Line. Beautiful Charts.** SatyArt transforms existing Python charts into consistent, polished visuals while preserving their data and analytical meaning.

[![PyPI](https://img.shields.io/pypi/v/satyart?color=193E32)](https://pypi.org/project/satyart/)
[![Python versions](https://img.shields.io/pypi/pyversions/satyart?color=193E32)](https://github.com/satyearth/satyart/blob/main/pyproject.toml)
[![MIT License](https://img.shields.io/github/license/satyearth/satyart?color=193E32)](https://github.com/satyearth/satyart/blob/main/LICENSE)

## Install

```bash
pip install satyart
```

SatyArt 1.0.0 supports Python 3.9–3.14. Use a maintained Python version and up-to-date plotting libraries. Install your preferred library separately, or install all 16 ecosystems with `pip install "satyart[all]"`.

## Beautify

Create a chart first. Choose one of the six calls below. Here, `fig` is your chart or figure.

```python
import satyart

satyart.beautify()                              # Active Matplotlib figure, Normal
satyart.beautify(style="normal")                # Normal explicitly
satyart.beautify(style="premium")               # Premium explicitly
satyart.beautify(target=fig)                    # Specific chart, Normal
satyart.beautify(target=fig, style="normal")    # Specific chart, Normal
satyart.beautify(target=fig, style="premium")   # Specific chart, Premium
```

Positional arguments are also supported: `satyart.beautify(fig, "premium")`.

For declarative libraries, keep the returned chart:

```python
chart = satyart.beautify(chart, style="premium")
```

For Matplotlib, style the figure in the same cell where you create it. To save it, call `fig.savefig("chart.png", dpi=300)` before `plt.show()`.

## Styles

Both styles are completely free:

- **Normal — Botanical Terracotta:** warm linen, terracotta, forest, saffron, aubergine, and DM Sans.
- **Premium — Premium Editorial:** ivory paper, indigo, teal, gold, coral, Lora headings, and Inter text.

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/satyearth/satyart/blob/main/examples/satyart.ipynb)

## Showcases

**Normal · Premium**

<a href="https://raw.githubusercontent.com/satyearth/satyart/main/examples/output/normal/master_9.png"><img src="https://raw.githubusercontent.com/satyearth/satyart/main/examples/output/normal/master_9.png" alt="Normal Botanical Terracotta chart showcase" width="46%"></a>
<a href="https://raw.githubusercontent.com/satyearth/satyart/main/examples/output/premium/master_9.png"><img src="https://raw.githubusercontent.com/satyearth/satyart/main/examples/output/premium/master_9.png" alt="Premium Editorial chart showcase" width="46%"></a>

**Before and after**

<a href="https://raw.githubusercontent.com/satyearth/satyart/main/examples/output/comparisons/before_vs_normal_master9.png"><img src="https://raw.githubusercontent.com/satyearth/satyart/main/examples/output/comparisons/before_vs_normal_master9.png" alt="Before and Normal comparison" width="46%"></a>
<a href="https://raw.githubusercontent.com/satyearth/satyart/main/examples/output/comparisons/before_vs_premium_master9.png"><img src="https://raw.githubusercontent.com/satyearth/satyart/main/examples/output/comparisons/before_vs_premium_master9.png" alt="Before and Premium comparison" width="46%"></a>

## Features

- One-line beautification for existing charts.
- Normal and Premium styles with clean switching and repeated-call safety.
- Preserves chart data, labels, axis scales, chart types, and interactivity.
- Local processing, bundled offline fonts, lazy imports, and zero mandatory dependencies.

## Compatibility

SatyArt supports 16 visualization ecosystems:

Matplotlib, Seaborn, Pandas, Plotly, Plotly Express, Altair, Bokeh, PyECharts, Plotnine, HoloViews, hvPlot, Polars, GeoPandas, NetworkX, Yellowbrick, and Missingno.

[User guide](https://github.com/satyearth/satyart/blob/main/docs/USAGE.md) · [API reference](https://github.com/satyearth/satyart/blob/main/docs/API.md) · [Compatibility](https://github.com/satyearth/satyart/blob/main/docs/COMPATIBILITY.md)

## Links

[Developed by Satyarth Ranjan](https://github.com/satyearth) · [Documentation](https://github.com/satyearth/satyart#readme) · [Releases](https://github.com/satyearth/satyart/releases) · [MIT License](https://github.com/satyearth/satyart/blob/main/LICENSE)
