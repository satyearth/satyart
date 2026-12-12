# SatyArt Compatibility

SatyArt 1.0.0 supports beautification across 16 visualization ecosystems.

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

## Compatibility evidence for 1.0.0

Before the version change, the complete 65-test stability suite passed on Windows with CPython 3.9.25, 3.10.22, 3.11.18, 3.12.16, 3.13.18 and 3.14.10. Each run included all optional ecosystems. The [CI workflow](https://github.com/satyearth/satyart/actions/workflows/ci.yml) tests Linux, macOS and Windows across those six Python series.

The Python 3.10 run paired Matplotlib 3.6.0, Seaborn 0.12.0, Pandas 1.5.0, Plotly 5.10.0, PyECharts 2.0.0, Plotnine 0.12.0, HoloViews 1.16.0 and hvPlot 0.9.0. Polars 1.6.0 requires Altair 5.4.0 for its plotting API. Panel 1.0 requires Bokeh 3.1.1 in this stack. Standalone tests also exercised Altair 5.0.0 and Bokeh 3.0.0. Older Plotly versions render square bars when the rounded-corner property is unavailable.

## Dependency security

The minimum versions exercise older APIs in isolated tests. Avoid deploying that stack. Choose a maintained Python version, upgrade your plotting libraries and audit the resolved environment with `pip-audit`. Older Python versions may prevent installation of patched packages.

The historical audit reported the following versions and fixes. These fixes address the recorded findings only. Check for newer advisories when deploying.

| Package | Tested historical version | Upgrade to at least | Affected area |
|---|---|---|---|
| Bokeh | 3.1.1 | 3.8.2 | [Server WebSocket origin checks](https://github.com/advisories/GHSA-793v-589g-574v) |
| GeoPandas | 1.0.1 | 1.1.2 | [Database writes with `to_postgis`](https://github.com/advisories/GHSA-6497-prx7-gpmq) |
| Pillow | 12.3.0 | 13.0.0 | Image processing |
| setuptools | 80.10.2 | 84.1.0 | Packaging and builds |
| Tornado | 6.5.10 | 6.6.1 | HTTP handling |

## Limitations

- Non-Matplotlib backends require an explicit target.
- Keep the returned chart for declarative libraries.
- The current HoloViews backend determines rendering behavior.
- Palette remapping recognizes backend defaults by value. A color explicitly set to the exact default cycle value can be indistinguishable from a library-assigned color.
- Bundled fonts cover Latin and extended-Latin; unsupported glyphs use system fallbacks.
- Save with the plotting library's native method before display.
