# SatyArt

Style existing Python charts and export them as images, PDFs, or interactive web pages. SatyArt preserves your data and axis scales.

[![PyPI](https://img.shields.io/pypi/v/satyart?color=193E32)](https://pypi.org/project/satyart/)
[![Python versions](https://img.shields.io/pypi/pyversions/satyart?color=193E32)](https://github.com/satyearth/satyart/blob/main/pyproject.toml)
[![MIT License](https://img.shields.io/github/license/satyearth/satyart?color=193E32)](https://github.com/satyearth/satyart/blob/main/LICENSE)

## Install

```bash
pip install satyart
```

Use Python 3.9 or later and install your plotting library separately.

## Beautify a chart

Create a chart as usual, then run this while your Matplotlib figure is open. In a notebook, you can add these lines to the cell that creates the chart.

```python
import satyart

satyart.beautify()
satyart.export("chart.png")
```

Both styles are **free**. `normal` (Botanical Terracotta) is the default. `premium` (Premium Editorial) uses serif headings and an indigo palette.

- `satyart.beautify()` uses the active Matplotlib figure.
- `satyart.beautify(style="premium")` switches to Premium. Use `style="normal"` to switch back.
- `chart = satyart.beautify(target=chart)` styles a specific chart. Keep the returned chart for libraries such as Altair.

## Export a chart

The filename extension selects the format. Use `.png`, `.jpg`, `.jpeg`, or `.webp` for images, `.svg` or `.pdf` for scalable graphics, and `.html` for interactive charts. The folder must already exist. The function returns the saved path.

- `satyart.export("chart.png")` saves the active Matplotlib figure. Export before closing it or calling `plt.show()`.
- `satyart.export("chart.pdf", fig=fig)` saves a specific figure. Pass `fig=` for charts outside Matplotlib as well.
- `satyart.export("chart.png", dpi=150)` sets image resolution. The default is 300 DPI and the range is 1–2400.
- `satyart.export("chart.png", transparent=True)` removes the background. The default keeps it. Transparency is available for PNG, WebP, SVG, and PDF.
- `satyart.export("chart.png", overwrite=False)` raises an error if the file exists. By default, export replaces it.

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/satyearth/satyart/blob/main/examples/satyart.ipynb)

## Features

- **One-line styling** for existing charts across 16 Python plotting ecosystems.
- **Two free styles** you can switch between on the same chart.
- **Local styling** with bundled fonts and no telemetry.

## Showcase

**Normal · Premium**

<a href="https://raw.githubusercontent.com/satyearth/satyart/main/examples/output/normal/master_9.png"><img src="https://raw.githubusercontent.com/satyearth/satyart/main/examples/output/normal/master_9.png" alt="Nine charts in the Normal Botanical Terracotta style" width="46%"></a>
<a href="https://raw.githubusercontent.com/satyearth/satyart/main/examples/output/premium/master_9.png"><img src="https://raw.githubusercontent.com/satyearth/satyart/main/examples/output/premium/master_9.png" alt="The same nine charts in the Premium Editorial style" width="46%"></a>

**Before and after**

<a href="https://raw.githubusercontent.com/satyearth/satyart/main/examples/output/comparisons/before_vs_normal_master9.png"><img src="https://raw.githubusercontent.com/satyearth/satyart/main/examples/output/comparisons/before_vs_normal_master9.png" alt="Default Matplotlib charts compared with SatyArt Normal" width="46%"></a>
<a href="https://raw.githubusercontent.com/satyearth/satyart/main/examples/output/comparisons/before_vs_premium_master9.png"><img src="https://raw.githubusercontent.com/satyearth/satyart/main/examples/output/comparisons/before_vs_premium_master9.png" alt="Default Matplotlib charts compared with SatyArt Premium" width="46%"></a>

## Compatibility

Export formats depend on your plotting library. Matplotlib and Plotnine save static files. PyECharts saves HTML only, and Bokeh supports HTML and static images but skips PDF. HoloViews and hvPlot follow the plotting library selected for rendering.

Static Plotly exports require Kaleido and a Chromium browser. Altair and Polars require `vl-convert-python` for static files. Bokeh uses Selenium and a browser driver. JPEG and WebP may require Pillow.

[User guide](https://github.com/satyearth/satyart/blob/main/docs/USAGE.md) · [API reference](https://github.com/satyearth/satyart/blob/main/docs/API.md) · [Compatibility matrix](https://github.com/satyearth/satyart/blob/main/docs/COMPATIBILITY.md) · [Export formats](https://github.com/satyearth/satyart/blob/main/docs/EXPORT_COMPATIBILITY.md)

[MIT License](https://github.com/satyearth/satyart/blob/main/LICENSE) · Developed by [Satya](https://github.com/satyearth) · [Releases](https://github.com/satyearth/satyart/releases)
