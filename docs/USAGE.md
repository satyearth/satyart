# SatyArt User Guide

SatyArt formats and exports charts you have already created using your preferred Python visualization library.

---

## 1. Install & Import

Download the wheel from the [private v0.1.0 release](https://github.com/satyearth/satyart/releases/tag/v0.1.0) and install it from the download folder:

```bash
python -m pip install satyart-0.1.0-py3-none-any.whl
```

Install your plotting library separately or request wheel extras with `python -m pip install "satyart-0.1.0-py3-none-any.whl[matplotlib,export]"`. The `export` extra installs Pillow, Kaleido, and vl-convert-python. The `all` extra includes several plotting libraries and the same exporters. Install GeoPandas, NetworkX, Yellowbrick, Missingno, Polars, and Selenium separately as needed. Browsers and browser drivers are separate from the wheel extras.

For Colab, use the [quick-start notebook](../examples/satyart.ipynb) and follow its wheel upload instructions.

Always import directly without an alias:

```python
import satyart
```

---

## 2. Core Workflow

Create your chart as usual, then beautify and export:

```python
# Format the active Matplotlib chart using the default 'normal' style
satyart.beautify()

# Explicitly apply the default Botanical Terracotta ('normal') style
satyart.beautify(style="normal")

# Switch cleanly to the free Premium Editorial ('premium') style
satyart.beautify(style="premium")

# Target a specific figure or chart object explicitly
satyart.beautify(fig)
```

Exporting never mutates or auto-beautifies your chart:

```python
# Save the active Matplotlib figure to PNG at default 300 DPI
satyart.export("chart.png")

# Set raster resolution between 1 and 2400 DPI
satyart.export("chart.png", dpi=300)

# Export with a transparent background (supported on png, webp, svg, pdf)
satyart.export("chart.png", transparent=True)

# Prevent accidentally overwriting an existing file (raises DestinationExistsError)
satyart.export("chart.png", overwrite=False)

# Export an explicit figure or chart object to another format
satyart.export("chart.pdf", fig=fig)
```

Full signatures, return types, and exception classes are documented in [API Reference](API.md).

---

## 3. Usage by Visualization Ecosystem

All 16 verified ecosystems follow one of three integration patterns after you build your chart.

### Group A — In-Place Active or Explicit Target

Applies to: **Matplotlib**, **Seaborn**, **Pandas**, **NetworkX**, **GeoPandas**, **Missingno**, **Yellowbrick**.

```python
# Implicit active Matplotlib figure
satyart.beautify()
satyart.export("chart.png")

# Or pass an explicit object (fig, ax, multi-axes array, Seaborn grid, or Yellowbrick visualizer)
satyart.beautify(fig)
satyart.export("chart.pdf", fig=fig)
```

- **Return handling:** Mutates the figure in place and returns the passed object.
- **Display:** Standard Matplotlib display (`plt.show()` or inline notebook output).
- **Export:** `.png`, `.svg`, `.pdf` built-in; `.jpg`, `.jpeg`, `.webp` require `pillow`; `.html` is unsupported (`UnsupportedFormatError`).
- **Notes:** Always pass `grid` explicitly for multi-axes Seaborn grids (`FacetGrid`, `PairGrid`, `JointGrid`, `ClusterGrid`), `axes` for `df.plot(subplots=True)`, and `viz` for Yellowbrick (`yellowbrick 1.5` `ResidualsPlot` fails upstream on `scikit-learn >= 1.6`).

### Group B — In-Place Explicit Target Required

Applies to: **Plotly**, **Plotly Express**, **Bokeh**, **PyECharts**.

```python
# Plotly / Plotly Express / Bokeh / PyECharts chart object
satyart.beautify(fig)
satyart.export("chart.html", fig=fig)
```

- **Return handling:** Mutates `fig` in place and returns it. Always pass `fig` explicitly to both `beautify()` and `export()`.
- **Display:** Use the library's native display (`fig.show()`, Bokeh `show(plot)`, PyECharts `chart.render_notebook()`).
- **Export & Limitations:**
  - **Plotly / Plotly Express:** Offline `.html` built-in. Static formats require `kaleido`. With Kaleido 1.x, the runtime also needs a compatible browser such as Chrome or Chromium.
  - **Bokeh:** Offline `.html` built-in; `.png`, `.jpg`, `.jpeg`, `.svg`, `.webp` require `selenium` + browser webdriver (`pillow` for JPEG/WebP); `.pdf` is unsupported (`UnsupportedFormatError`).
  - **PyECharts:** `.html` only (references ECharts JS URL by default); all static/vector formats raise `UnsupportedFormatError`.

### Group C — Declarative Return Assignment Required

Applies to: **Altair**, **Polars plotting**, **Plotnine**, **HoloViews**, **hvPlot**.

```python
# Declarative libraries return a styled copy
chart = satyart.beautify(chart)
```

For Altair, Polars, or Bokeh-backed HoloViews/hvPlot, use `satyart.export("chart.html", fig=chart)`. For Plotnine or Matplotlib-backed HoloViews/hvPlot, use `satyart.export("chart.png", fig=chart)`.

- **Return handling:** Returns a styled copy without altering the original variable. Pass the reassigned variable to display or `satyart.export(..., fig=chart)`.
- **Display:** Display the returned object in notebooks or render via the backend (`plot.draw()` in Plotnine).
- **Export & Limitations:**
  - **Altair & Polars `.plot`:** HTML can embed its runtime when `vl-convert-python` is installed and can reference external scripts otherwise. Static formats require `vl-convert-python`, plus Pillow for JPEG/WebP.
  - **Plotnine:** `.png`, `.svg`, `.pdf` built-in (plus JPEG/WebP with `pillow`); `.html` is unsupported.
  - **HoloViews & hvPlot:** Offline `.html` built-in; raster/vector exports follow the active `hv.extension(...)` backend (`matplotlib` supports PNG/SVG/PDF/JPEG/WebP cleanly; `bokeh` requires `selenium` and does not support `.pdf`).

---

## 4. Best Practices & Quick Tips

- **Style last:** Finish plotting, axis scales, labels, and legends before calling `satyart.beautify()`, then call `satyart.export()`.
- **Preserve meaning:** User-specified semantic colors, axis scales (such as log scales), and error bars remain unchanged. Switch freely between `normal` and `premium` without duplicating helper artists.
- **Format choice:** Use `.svg` or `.pdf` for scalable vector output, `.png` / `.webp` at `dpi=300` (or `transparent=True`) for slides, and `.html` for offline interactive sharing.
- **More details:** See [API Reference](API.md), [Cheat Sheet](CHEATSHEET.md), [Compatibility Matrix](COMPATIBILITY.md), and [Export Compatibility](EXPORT_COMPATIBILITY.md).
