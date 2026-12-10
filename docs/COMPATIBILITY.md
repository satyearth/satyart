# SatyArt Compatibility

SatyArt 0.2.0 supports beautification across 16 visualization ecosystems.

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

## Verified behavior

The Python 3.12 test run completed with **50 passed, 0 failed, 0 skipped**. It covers both Normal and Premium styles, repeated beautification, style switching, explicit targets, active Matplotlib detection, closed figures, missing active figures, invalid styles, unsupported objects, data integrity, axis scale preservation, subplots, bundled fonts, lazy imports, and optional ecosystem dependencies.

## Limitations

- Non-Matplotlib backends require an explicit target.
- Declarative libraries require assigning the returned styled copy.
- The current HoloViews backend determines rendering behavior.
- Optional ecosystem dependencies must be installed separately.
- Bundled fonts cover Latin and extended-Latin; unsupported glyphs use system fallbacks.
- SatyArt does not export files. Use the plotting library's native save/export API.
