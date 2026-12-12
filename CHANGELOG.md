# Changelog

All notable changes to **SatyArt** (`satyart`) will be documented in this file.

## [0.2.1]

- Reapply styles after chart edits and validate each figure in mixed axes collections.
- Preserve axis limits, inversion, autoscaling, heatmap normalization, user palettes, marker sizes, Altair configuration and HoloViews hooks.
- Propagate backend styling errors and release identity-tracking entries when charts are collected.
- Support older backend property names and run cross-platform CI for Python 3.9 through 3.14.
- Include all 16 ecosystems in the optional `all` extra.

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
