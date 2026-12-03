# SatyArt Export Compatibility Matrix & Font Portability

**SatyArt — One Line. Beautiful Charts.**

> **Verification Policy:** Support claims reflect real file exports verified by byte-header, image dimension/alpha, SVG XML, PDF header, and interactive HTML assertions. Unsupported combinations raise clear actionable exceptions (`UnsupportedFormatError` or `MissingExportDependencyError`) without silently substituting formats or auto-installing packages/browsers.

---

## 1. Backend-by-Format Support Matrix

| Library / Wrapper | Adapter | Auto `fig=None`? | `png` | `jpg` / `jpeg` | `svg` | `pdf` | `webp` | `html` | Optional Export Dependencies |
|---|---|---|---|---|---|---|---|---|---|
| **Matplotlib** (`3.11.2`) | `MatplotlibAdapter` | **Yes** | **Native** | **Native** *(Pillow)* | **Native Vector** | **Native Vector** | **Native** *(Pillow)* | Unsupported | Built-in (`pillow` for JPEG/WebP) |
| **Seaborn** (`0.13.2`) | `MatplotlibAdapter` | **Yes** *(Axes/gcf)*; Explicit for `Grid` | **Native** | **Native** *(Pillow)* | **Native Vector** | **Native Vector** | **Native** *(Pillow)* | Unsupported | Same as Matplotlib |
| **Pandas plotting** (`3.1.x`) | `MatplotlibAdapter` | **Yes** *(Axes/gcf)*; Explicit for `subplots=True` | **Native** | **Native** *(Pillow)* | **Native Vector** | **Native Vector** | **Native** *(Pillow)* | Unsupported | Same as Matplotlib |
| **NetworkX / GeoPandas / Yellowbrick / Missingno** | `MatplotlibAdapter` | **Yes** *(Axes)*; Explicit for Yellowbrick viz | **Native** | **Native** *(Pillow)* | **Native Vector** | **Native Vector** | **Native** *(Pillow)* | Unsupported | Same as Matplotlib |
| **Plotnine** (`0.15.9`) | `PlotnineAdapter` | Explicit `fig=` | **Native** *(via MPL)* | **Native** *(via MPL+Pillow)* | **Native Vector** | **Native Vector** | **Native** *(via MPL+Pillow)* | Unsupported | `plotnine` (`pillow` for JPEG/WebP) |
| **Plotly & Plotly Express** (`7.x`) | `PlotlyAdapter` | Explicit `fig=` | **`kaleido`** | **`kaleido`** | **`kaleido` Vector** | **`kaleido` Vector** | **`kaleido`** | **Native Offline** | `kaleido` + Chromium/Chrome/Edge for static |
| **Altair & Polars `.plot`** (`6.3.0` / `2.2.0`) | `AltairAdapter` | Explicit `fig=` | **`vl-convert`** | **`vl-convert` + Pillow** | **`vl-convert` Vector** | **`vl-convert` Vector** | **`vl-convert` + Pillow** | **Native Offline** | `vl-convert-python` (+ `pillow` for JPEG/WebP) |
| **Bokeh** (`3.10.2`) | `BokehAdapter` | Explicit `fig=` | *Optional* `selenium` | *Optional* `selenium` + `Pillow` | *Optional* `selenium` Vector | Unsupported | *Optional* `selenium` + `Pillow` | **Native Offline** | `selenium` + browser webdriver for static |
| **HoloViews & hvPlot** (`1.23.2` / `0.13.0`) | `HoloViewsAdapter` | Explicit `fig=` | **MPL:** Native; **Bokeh:** `selenium` | Same | Same | **MPL:** Vector; **Bokeh:** Unsupported | Same | **Native Interactive** | Follows active HoloViews backend |
| **PyECharts** (`2.1.0`) | `PyEChartsAdapter` | Explicit `fig=` | Unsupported | Unsupported | Unsupported | Unsupported | Unsupported | **Native** | External ECharts CDN unless locally hosted |

---

## 2. Format Guarantees, DPI & Transparency

| Format | Type | `dpi` Behavior | `transparent=True` | Overwrite Default | Validation Performed |
|---|---|---|---|---|---|
| **`.png`** | Raster (`RGBA` / `RGB`) | Controls pixel dimensions cleanly (Matplotlib `dpi=`, Plotly `scale=dpi/96`, Altair `ppi=dpi`) | **Supported** (true `RGBA` alpha=0 outer pixels) | `True` (atomic replace) | PNG signature (`\x89PNG`), dimensions, alpha verification |
| **`.jpg` / `.jpeg`** | Raster (`RGB`) | Controls pixel dimensions cleanly | **Rejected** (`InvalidExportOptionError`) | `True` | JPEG SOI marker (`0xFF 0xD8`), non-empty |
| **`.webp`** | Raster (`RGBA` / `RGB`) | Controls pixel dimensions cleanly (Pillow/Kaleido) | **Supported** (true `RGBA` alpha=0 on Matplotlib/Altair/Kaleido) | `True` | `RIFF....WEBP` signature |
| **`.svg`** | True Vector XML | Vector geometry scales infinitely; layout ratio preserved | **Supported** (`none` / `transparent` backdrop) | `True` | `<svg` root tag & vector primitives verified (no raster wrapping) |
| **`.pdf`** | True Vector PDF | Native PDF document (Embedded Type 42 fonts on Matplotlib) | **Supported** | `True` | `%PDF-` header signature verified |
| **`.html`** | Interactive HTML | Ignored for HTML DOM layout | **Rejected** (`InvalidExportOptionError`) | `True` | HTML document tags & interactive runtime script verified |

---

## 3. Offline Assets, External Dependencies & Font Portability

1. **Matplotlib & Plotnine Offline Font Fidelity (`100%` Offline):**
   - SatyArt bundles OFL-1.1 static `.ttf` fonts (`DM Sans`, `Lora`, `Inter`) under `src/satyart/fonts/` and registers them lazily in Matplotlib without runtime network requests.
   - During `.svg` export, Matplotlib uses `svg.fonttype = "path"` via transient `rc_context` so text renders with exact `DM Sans` / `Lora` / `Inter` glyph shapes in every SVG viewer/browser regardless of system font installation.
   - During `.pdf` export, Matplotlib uses `pdf.fonttype = 42` via transient `rc_context` so TrueType fonts embed cleanly inside PDFs.
2. **Interactive HTML Exports (`Plotly`, `Altair`, `Bokeh`, `HoloViews`, `PyECharts`):**
   - **Plotly:** `write_html(..., include_plotlyjs=True, full_html=True)` embeds the full Plotly.js bundle inside the HTML (~4.8 MB) for zero-network offline interactivity.
   - **Altair:** Uses `inline=True` when supported (~0.9 MB offline Vega-Lite HTML without jsdelivr CDN requests), falling back gracefully to standard HTML when `vl-convert-python` is not installed.
   - **Bokeh:** Uses `bokeh.resources.INLINE` (~1.4 MB) for 100% offline BokehJS execution.
   - **HoloViews:** Uses `hv.save(..., fmt="html", resources="inline")` cleanly.
   - **PyECharts:** Generates standard ECharts HTML via `chart.render(...)` (~5–8 KB), which loads `echarts.min.js` from ECharts' default script host when opened in a browser unless configured otherwise.
   - **Web Font Portability in HTML/Web Renders:** Interactive HTML files specify bundled CSS font families (`DM Sans`, `Lora`, `Inter`) with standard system/web fallbacks; machines without those fonts installed display clean system geometric/editorial fallbacks rather than failing or calling external font CDNs.

---

## 4. Documented Limitations

1. **Bokeh static exports (`.png`, `.svg`, `.jpg`, `.webp`)** require optional `selenium` and an installed browser webdriver (`chromedriver`/`geckodriver`). Bokeh has no native vector `.pdf` exporter.
2. **Plotly static exports (`.png`, `.jpg`, `.svg`, `.pdf`, `.webp`)** require `kaleido` (for Kaleido `1.x+`, Chrome, Edge, or Chromium must exist locally on the machine).
3. **PyECharts static exports** are not supported without third-party headless snapshot extensions and raise `UnsupportedFormatError`.
4. **Auto-detection (`fig=None`)** applies only to stateful Matplotlib `pyplot` figures (`plt.gcf()`). Always pass `fig=...` explicitly for Plotly, Altair, Bokeh, PyECharts, HoloViews, hvPlot, Plotnine, and Polars.
