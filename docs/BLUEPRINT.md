# SatyArt Technical Blueprint

## 1. Overview
SatyArt (`satyart`) is a universal, local-only Python chart beautification and export library exposing two public APIs (`satyart.beautify()` and `satyart.export()`) across Python visualization ecosystems.

## 2. Public API Design
```python
import satyart

satyart.beautify()                          # Default 'normal' (Botanical Terracotta)
satyart.export("chart.png", dpi=300)        # High-resolution PNG via active figure

satyart.beautify(style="premium")           # Free Premium Editorial style
satyart.export("chart.pdf")                 # Vector PDF
satyart.export("chart.png", transparent=True)
styled = satyart.beautify(fig, style="premium")
satyart.export("chart.svg", fig=styled)
```
- `beautify(target=None, style="normal")`:
  - Strictly validates `style` (`"normal"` or `"premium"`); raises `InvalidStyleError` for unknown style names or invalid types.
  - When `target is None`, resolves an active, non-empty Matplotlib figure via `matplotlib.pyplot` **only if Matplotlib is already imported and has at least one active figure (`plt.get_fignums()`)**; otherwise raises `NoActiveChartError`.
  - Returns the beautified visualization object (in-place for Matplotlib/Plotly/Bokeh/PyECharts; styled copy for declarative Altair/HoloViews/hvPlot/Plotnine).
- `export(path, fig=None, dpi=300, transparent=False, *, overwrite=True) -> pathlib.Path`:
  - Centralizes destination/extension validation, parent directory existence checks, overwrite policy (`overwrite=True` default), `dpi`/`transparent` compatibility validation, lazy optional exporter checks (`kaleido`, `vl-convert-python`, `pillow`, `selenium`), atomic same-directory staging (`os.replace`), and output format integrity validation (`PNG`, `JPG/JPEG`, `WEBP`, `PDF`, `SVG`, `HTML`).
  - Never auto-beautifies or mutates the caller's source chart and detects closed pyplot figures (`NoActiveChartError`) without breaking headless `Figure()` objects.

## 3. Centralized Design System (`satyart.design`)
All tokens, palettes, and typography stacks live centrally in `design/tokens.py`, `design/palette.py`, and `design/typography.py`, matching [references/DESIGN_SPEC.md](../references/DESIGN_SPEC.md):
- **`normal` (Botanical Terracotta, Default):** Warm linen `#FAF8F4` ground/surface, palette `#C85032`, `#1F6E58`, `#D99B26`, `#5C4D7D` (+4 mineral extensions), terracotta heatmap `#F6EEE3 → #AE4322`, dotted gridlines `#E6E0D6`, baseline `#8C8478`, bundled OFL `DM Sans` typography, `3.5 px/pt` directional outer bar rounding, strictly guarded bounded gauge tracks.
- **`premium` (Premium Editorial, Free):** Warm ivory paper `#F5F3ED` + crisp plate `#FFFEFB` with `#181A20` top accent rule, palette `#3C3499`, `#0E8B7A`, `#C88919`, `#CC5547` (+4 print extensions), indigo heatmap `#F3F0E8 → #3C3499`, dotted gridlines `#EAE6DC`, baseline `#8E897C`, bundled OFL `Lora` serif headings + `Inter` sans body, `1.5 px/pt` micro-radius outer bar rounding, horizontal/peak direct value labels.
- **Bundled Fonts (`src/satyart/fonts/`):** OFL-1.1 static `.ttf` fonts (`DMSans`, `Lora`, `Inter`) with license notices, registered lazily only when Matplotlib styling runs.

## 4. Adapter Architecture (`satyart.adapters`)
Every backend implements `BackendAdapter`:
- `can_handle(obj) -> bool`: fast MRO/module inspection without importing optional backends.
- `beautify(obj, style="normal") -> Any`:
  1. Resolve `SatyArtTokens` via `resolve_style_tokens(style)`.
  2. Preserve data arrays, explicit user semantic colors, axis scales, error bars, and interactive handlers.
  3. Strip stale `_satyart_added` helper artists cleanly when switching styles (`normal <-> premium`).
  4. Apply surface/figure background, typography, dotted grids, anchored zero baselines, directional outer bar corners, surface-tinted non-muddy overlapping area fills (`resolve_area_fill_spec`), non-duplicating heatmap/diverging color scales, clean borderless legends (with compact figure spacing & circular donut legend dots where supported), and bidirectional switching cleanup.
  5. Record applied `style` in `_satyart_style` / `BeautifiedRegistry` (`weakref.finalize` cleanup to guarantee zero retained figure references).

## 5. Supported Ecosystems
- `MatplotlibAdapter`: Matplotlib, Seaborn (`FacetGrid`, `PairGrid`, `JointGrid`, `ClusterGrid`), Pandas `.plot()`, GeoPandas (including detached choropleth colorbars), NetworkX, Yellowbrick, Missingno.
- `PlotlyAdapter`: Plotly Graph Objects & Plotly Express (`Bar`, `Scatter`, `Pie`, `Heatmap`, `Box`, `Violin`, `Histogram`, `Polar`, `3D`, `Treemap`, `Sunburst`, `Funnel`, `Waterfall`, `Sankey`, `Indicator`, facets).
- `AltairAdapter`: Altair / Vega-Lite charts & compound views, plus Polars `.plot` Altair figures.
- `BokehAdapter`: Bokeh `Figure` & `LayoutDOM` (`border_radius` tuple outer rounding, dotted grids, tooltips preserved).
- `PyEChartsAdapter`: PyECharts options transformation (`Bar`, `Line`, `Pie`, `Scatter`, `HeatMap`).
- `HoloViewsAdapter`: HoloViews & hvPlot objects routed to Bokeh or Matplotlib render hooks.
- `PlotnineAdapter`: Plotnine `ggplot` theme + manual discrete scales + unmapped geom defaults while preserving `Scales` in-place.

## 6. Export Pipeline (`satyart.export`)
- **Validation (`satyart.export` module):** Normalizes `str` / `pathlib.Path` destinations, rejects empty/directory/missing-parent destinations (`InvalidDestinationError`), enforces `overwrite=False` guards (`DestinationExistsError`), checks format support per adapter (`UnsupportedFormatError`), validates positive `dpi` and rejects `transparent=True` on opaque `.jpg`/`.jpeg` or `.html` (`InvalidExportOptionError`), and avoids silent auto-beautification of caller objects.
- **Atomic Writes & Output Integrity:** Exports to a temporary staged path in the target directory, verifies non-empty output and format signatures (`%PDF-`, `\x89PNG`, `\xff\xd8`, `<svg`, `RIFF` WebP, HTML), and atomically swaps via `os.replace`. Raster fallbacks (`JPG/JPEG`, `WEBP` for Altair/Bokeh) convert via lazy Pillow in `convert_png_bytes_to_raster()`.
- **Backend Export Routing:**
  - `MatplotlibAdapter` / `PlotnineAdapter`: `png`, `jpg`, `jpeg`, `svg`, `pdf`, `webp` (`svg.fonttype="path"`, `pdf.fonttype=42`, non-mutating figure facecolor/alpha restore on `transparent=True`; `PlotnineAdapter` draws via `_allow_closed=True` and closes temporary figures).
  - `PlotlyAdapter`: `png`, `jpg`, `jpeg`, `svg`, `pdf`, `webp` (lazy `kaleido`), plus standalone offline `html` (`include_plotlyjs=True`, `full_html=True`).
  - `AltairAdapter`: `png`, `svg`, `pdf`, `jpg`, `jpeg`, `webp` (lazy `vl-convert-python` + Pillow conversion), plus standalone offline `html`.
  - `BokehAdapter`: `png`, `jpg`, `jpeg`, `svg`, `webp` (lazy `selenium` + browser driver), plus standalone offline `html` (`INLINE` resources). PDF is explicitly unsupported (`UnsupportedFormatError`).
  - `PyEChartsAdapter`: standalone `html` via `render()`; static raster/vector formats raise `UnsupportedFormatError`.
  - `HoloViewsAdapter`: standalone offline `html` (`resources="inline"`), or routes Matplotlib/Bokeh rendered targets to their respective exporters (raising `UnsupportedFormatError` on Bokeh-backed PDF). See [EXPORT_COMPATIBILITY.md](EXPORT_COMPATIBILITY.md).
