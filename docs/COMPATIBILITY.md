# SatyArt Compatibility

SatyArt 0.2.1 supports beautification across 16 visualization ecosystems.

| Ecosystem | Adapter | Target pattern |
|---|---|---|
| Matplotlib | Matplotlib | Active figure or explicit figure/axes |
| Seaborn | Matplotlib | Explicit figure, axes, or grid |
| Pandas | Matplotlib | Explicit axes or axes collection |
| Plotly | Plotly | Explicit figure |
| Plotly Express | Plotly | Explicit figure |
| Altair | Altair | Explicit chart; assign returned chart |
| Bokeh | Bokeh | Explicit plot or layout |
| PyECharts | PyECharts | Explicit chart |
| Plotnine | Plotnine | Explicit ggplot; assign returned chart |
| HoloViews | HoloViews | Explicit object; assign returned object |
| hvPlot | HoloViews | Explicit object; assign returned object |
| Polars | Altair | Explicit Polars plot; assign returned chart |
| GeoPandas | Matplotlib | Explicit axes |
| NetworkX | Matplotlib | Explicit axes |
| Yellowbrick | Matplotlib | Explicit visualizer |
| Missingno | Matplotlib | Explicit axes |

## Installation

Install `satyart` for the dependency-free core. Individual extras are `matplotlib`, `seaborn`, `pandas`, `plotly`, `altair`, `bokeh`, `pyecharts`, `holoviews` and `plotnine`. The optional `all` extra installs the libraries for every row above, including hvPlot, Polars, GeoPandas, NetworkX, Yellowbrick and Missingno. It includes setuptools on Python 3.12+ for Yellowbrick's distutils import.

## v0.2.1 validation

The complete 65-test suite passed on Windows with CPython 3.9.25, 3.10.22, 3.11.18, 3.12.16, 3.13.18 and 3.14.10. Each run included all optional ecosystems. GitHub Actions defines Linux, macOS and Windows jobs for all six Python versions.

The Python 3.10 run paired Matplotlib 3.6.0, Seaborn 0.12.0, Pandas 1.5.0, Plotly 5.10.0, PyECharts 2.0.0, Plotnine 0.12.0, HoloViews 1.16.0 and hvPlot 0.9.0. Polars 1.6.0 requires Altair 5.4.0 for its plotting API. Panel 1.0 requires Bokeh 3.1.1 in this stack. Standalone tests also exercised Altair 5.0.0 and Bokeh 3.0.0. Older Plotly versions render square bars when the rounded-corner property is unavailable.

Dependency floors describe compatibility. The historical test environment contained packages with known advisories. Use current compatible releases for production.

## Limitations

- Non-Matplotlib backends require an explicit target.
- Declarative libraries require assigning the returned styled copy.
- The current HoloViews backend determines rendering behavior.
- Palette remapping recognizes backend defaults by value. A color explicitly set to the exact default cycle value can be indistinguishable from a library-assigned color.
- Bundled fonts cover Latin and extended-Latin; unsupported glyphs use system fallbacks.
- SatyArt does not export files. Use the plotting library's native save/export API.
