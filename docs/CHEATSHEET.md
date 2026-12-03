# SatyArt Quick Reference Cheat Sheet

Always import directly without aliases: `import satyart`

## Install

```bash
pip install satyart          # Core package from PyPI (zero mandatory dependencies)
pip install "satyart[export]"  # With optional static exporters (pillow, kaleido, vl-convert-python)
pip install "satyart[all]"     # With all supported plotting backends and exporters
```

## Public API

```python
satyart.beautify(target=None, style="normal")
satyart.export(path, fig=None, dpi=300, transparent=False, *, overwrite=True)
```

## Essential Commands

```python
satyart.beautify()                              # Style active chart ('normal', default)
satyart.beautify(style="normal")                # Botanical Terracotta style (free)
satyart.beautify(style="premium")               # Premium Editorial style (free)
satyart.beautify(fig)                           # Style explicit figure or chart object
chart = satyart.beautify(chart)                 # Reassign for declarative backends

satyart.export("chart.png")                     # Save active chart at 300 DPI
satyart.export("chart.png", dpi=300)            # Custom raster DPI (1..2400)
satyart.export("chart.png", transparent=True)   # Transparent backdrop (png/webp/svg/pdf)
satyart.export("chart.png", overwrite=False)    # Fail if destination already exists
satyart.export("chart.pdf", fig=fig)            # Export an explicit figure or chart
```

Supported extensions: `.png`, `.jpg`, `.jpeg`, `.svg`, `.pdf`, `.webp`, `.html`.

## Backend Patterns (All 16 Ecosystems)

| Library Group | Beautify | Export | Notes |
|---|---|---|---|
| **Matplotlib, Seaborn, Pandas, NetworkX, GeoPandas, Missingno, Yellowbrick** | `satyart.beautify()` or `satyart.beautify(fig)` | `satyart.export("out.png")` / `.pdf` / `.svg` | JPEG/WebP need `pillow`; `.html` unsupported |
| **Plotly, Plotly Express** | `satyart.beautify(fig)` | `satyart.export("out.html", fig=fig)` | Static/vector needs `kaleido` + browser |
| **Bokeh** | `satyart.beautify(plot)` | `satyart.export("out.html", fig=plot)` | Static needs `selenium`; `.pdf` unsupported |
| **PyECharts** | `satyart.beautify(chart)` | `satyart.export("out.html", fig=chart)` | `.html` only |
| **Altair, Polars `.plot`** | `chart = satyart.beautify(chart)` | `satyart.export("out.html", fig=chart)` | Static/vector needs `vl-convert-python` |
| **Plotnine** | `gg = satyart.beautify(gg)` | `satyart.export("out.png", fig=gg)` | `.html` unsupported |
| **HoloViews, hvPlot** | `obj = satyart.beautify(obj)` | `satyart.export("out.html", fig=obj)` | Static/vector follows `hv.extension()` backend |

## Common Errors

| Error | Fix |
|---|---|
| `NoActiveChartError` | Create/open a chart first or pass `fig=fig`. |
| `EmptyChartError` | Plot data before calling `beautify()` or `export()`. |
| `InvalidStyleError` | Use `"normal"` or `"premium"`. |
| `UnsupportedFormatError` | Choose a format supported by the chart backend. |
| `InvalidExportOptionError` | Use `1 <= dpi <= 2400`; avoid `transparent=True` on `.jpg`/`.jpeg`/`.html`. |
| `DestinationExistsError` | Use `overwrite=True` or change destination path. |
| `MissingExportDependencyError` | Install the missing exporter (`pillow`, `kaleido`, `vl-convert-python`, or `selenium`). |
