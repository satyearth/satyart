# Changelog

All notable changes to **SatyArt** (`satyart`) will be documented in this file.

## [1.0.0] — First stable release

The public API remains `satyart.beautify(target=None, style="normal")` and `satyart.__version__`. Both styles are free. The core has no mandatory dependencies.

### Fixed since 0.2.0

- Refresh new and edited artists, traces, glyphs, series and layers on repeated calls. Replace generated labels, tracks and obsolete heatmap colorbars without removing user annotations.
- Validate all figures in mixed axes collections before styling. Reject closed figures even if their number has been reused.
- Preserve limits, inverted and logarithmic axes, autoscaling, heatmap normalization, scatter sizes, point colors, custom markers and area fills.
- Respect Plotly color arrays, custom colorways, callbacks and UI state, Bokeh glyph edits and PyECharts palettes.
- Keep Altair configuration and edits across copies and style changes. Compose HoloViews hooks without duplicating them or modifying the original chart.
- Release weak style records when charts are collected, including unhashable Plotnine objects. Surface backend failures to callers.
- Handle older backend properties, including Plotnine legend spacing and Plotly versions without rounded bars.
- Include both gallery generators used by the visual tests and the example notebook in the source distribution.

### Compatibility

- The optional `all` extra covers all 16 ecosystems. CI covers Python 3.9–3.14 on Windows, Linux and macOS, with separate minimum-version checks.
- See [dependency guidance](docs/COMPATIBILITY.md#dependency-security) before using older libraries. The historical minimum test stack has known advisories.

## [0.2.0]

### Breaking change

- Removed `satyart.export()` and all export-specific implementation, adapter methods, exceptions, optional dependencies, tests, examples, and documentation.
- SatyArt now has one public functional API: `satyart.beautify(target=None, style="normal")`.
- Users should save charts with their plotting library's native functionality. Previous releases remain available for users who need the old export API.

### Changed

- Updated package metadata and documentation for a focused chart-beautification-only release.
- Preserved Normal and Premium styles, bundled fonts, 16 visualization ecosystems, idempotency, style switching, and data/axis integrity.
- Added explicit coverage for all six primary beautify usage forms, positional arguments, closed figures, and absence of the export API.

## [0.1.1]

- Simplified the README with examples for both free styles and every export option, plus before-and-after chart previews.
- Streamlined the Colab notebook at `examples/satyart.ipynb` around one sample chart, grouped commands, and a download cell.
- Used absolute public links so the chart previews and documentation work from GitHub and PyPI.

## [0.1.0]

### Added
- **Public API:**
  - `satyart.beautify(target=None, style="normal")`: One-line universal chart beautification across 16 Python visualization libraries (7 adapters) supporting `"normal"` (**Botanical Terracotta**, default) and `"premium"` (**Premium Editorial**, free built-in).
  - `satyart.export(path, fig=None, dpi=300, transparent=False, *, overwrite=True)`: Unified backend-aware chart export supporting PNG, JPG, JPEG, SVG, PDF, HTML, and WebP with atomic same-directory staging (`os.replace`), path/option validation, closed-figure detection, and non-destructive rendering.
- **Bundled Typography (`OFL-1.1`):** Offline `DM Sans`, `Lora`, and `Inter` static `.ttf` fonts + license notices under `src/satyart/fonts/`, lazily registered in Matplotlib with zero runtime downloads.
- **Ecosystem Support (`16` Libraries Verified):**
  - `MatplotlibAdapter`: Matplotlib, Seaborn, Pandas plotting, NetworkX, GeoPandas, Yellowbrick, Missingno.
  - `PlotlyAdapter`: Plotly & Plotly Express (`kaleido` static + offline `include_plotlyjs=True` HTML).
  - `AltairAdapter`: Altair & Polars `.plot` (`vl-convert-python` + offline HTML).
  - `BokehAdapter`: Bokeh `Figure`/`LayoutDOM` (offline `INLINE` HTML + optional `selenium` static export).
  - `PyEChartsAdapter`: PyECharts interactive HTML rendering.
  - `HoloViewsAdapter`: HoloViews & hvPlot routing cleanly to Matplotlib/Bokeh exporters.
  - `PlotnineAdapter`: Plotnine `ggplot` theme/scales and clean Matplotlib-delegated static/vector export.
- **Visual Craft & Safeguards:**
  - Directional outer-corner bar rounding without baseline notches, bounded-only horizontal gauge tracks (`normal`), editorial top rules and direct callouts (`premium`), `TwoSlopeNorm(vcenter=0)` diverging correlation heatmaps + synced GeoPandas colorbars, non-muddy overlapping area washes, borderless compact-figure legends, circular donut legend dots where supported, and strict data/semantic-color/rcParams/GC safety.
