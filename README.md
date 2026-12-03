# SatyArt

**One Line. Beautiful Charts.**

SatyArt (`satyart`) is a local-first Python library that transforms existing charts across 16 plotting libraries into clean, cohesive visualizations and exports them across static, vector, and interactive formats — without modifying your underlying data, axis scales, statistical meaning, or semantic colors.

---

## Visual Showcase

Side-by-side comparison generated directly with `satyart.beautify()` using identical underlying datasets:

**Default Matplotlib vs. `normal` (Botanical Terracotta)**

![Before vs Normal (Botanical Terracotta)](examples/output/comparisons/before_vs_normal_master9.png)

**Default Matplotlib vs. `premium` (Premium Editorial)**

![Before vs Premium (Premium Editorial)](examples/output/comparisons/before_vs_premium_master9.png)

Additional category galleries: Statistical ([Normal](examples/output/normal/statistical.png) | [Premium](examples/output/premium/statistical.png)), Relationship & Matrix ([Normal](examples/output/normal/relationship_matrix.png) | [Premium](examples/output/premium/relationship_matrix.png)), and Advanced & Combined ([Normal](examples/output/normal/advanced_combined.png) | [Premium](examples/output/premium/advanced_combined.png)).

---

## Features

- **One-line beautification:** Style active figures or explicit chart objects via `satyart.beautify()`.
- **Two free built-in styles:** `normal` (default) and `premium`, both completely free with no paywalls or locked themes.
- **16 verified visualization ecosystems:** Supports Matplotlib, Seaborn, Pandas, interactive web libraries, and grammar/declarative wrappers.
- **Unified export engine:** Export to PNG, JPG, JPEG, SVG, PDF, WebP, and HTML via `satyart.export()` with validation and atomic writes.
- **Local-only with zero telemetry:** Runs completely offline using bundled `OFL-1.1` fonts (`DM Sans`, `Lora`, `Inter`) with no runtime downloads.
- **Zero mandatory runtime dependencies:** Core `import satyart` loads no heavy plotting backends until a chart is styled or exported.

---

## Installation

> **PyPI Status:** SatyArt `0.1.0` is prepared in this repository and **PyPI publication is pending**. Once published, install with:

```bash
pip install satyart
```

Until PyPI publication is complete, install directly from a local clone:

```bash
pip install .
```

Optional extras only need to be installed for backends or static exporters you plan to use (for example, `pip install "satyart[export]"` for `pillow`, `kaleido`, and `vl-convert-python`, or `pip install "satyart[all]"`). Core beautification works with whatever supported plotting library you already have installed.

---

## Quick Start

```python
import matplotlib.pyplot as plt
import satyart

months = ["Jan", "Feb", "Mar", "Apr"]
revenue = [42, 68, 54, 89]

plt.bar(months, revenue)
plt.title("Monthly Revenue")

satyart.beautify()                  # Applies default 'normal' (Botanical Terracotta)
satyart.export("chart.png")         # Exports 300 DPI PNG using the active figure

satyart.beautify(style="premium")   # Switches cleanly to 'premium' (Premium Editorial)
satyart.export("chart.pdf", dpi=300, transparent=False)
```

For explicit chart objects (such as Plotly, Bokeh, or PyECharts), pass the object directly (`satyart.beautify(fig)` and `satyart.export("chart.html", fig=fig)`). For immutable declarative libraries (Altair, HoloViews, hvPlot, Plotnine, Polars), assign the returned chart (`chart = satyart.beautify(chart)`).

---

## Styles

SatyArt includes two cohesive, **completely free** built-in visual styles (`premium` is a style name, not a paid tier):

- **`normal` — Botanical Terracotta *(default)*:** Warm linen canvas (`#FAF8F4`), burnt terracotta (`#C85032`), forest pine (`#1F6E58`), honey saffron (`#D99B26`), and aubergine (`#5C4D7D`), paired with `DM Sans` typography, dotted rules, rounded outer bar caps, and bounded-only percentage tracks.
- **`premium` — Premium Editorial:** Warm ivory paper (`#F5F3ED`) with crisp white plates (`#FFFEFB`), dark top accent rules (`#181A20`), indigo (`#3C3499`), teal (`#0E8B7A`), gold (`#C88919`), and coral (`#CC5547`), paired with `Lora` serif titles, `Inter` body text, and uncluttered direct callouts.

![Normal vs Premium Style Comparison](examples/output/comparisons/normal_vs_premium_master9.png)

---

## Supported Libraries

The following 16 ecosystems have been verified against SatyArt `0.1.0` for tested chart types and versions (see [Compatibility Matrix](docs/COMPATIBILITY.md) for full details):

- **Matplotlib ecosystem:** Matplotlib, Seaborn, Pandas plotting, GeoPandas, NetworkX, Yellowbrick, Missingno
- **Interactive web backends:** Plotly, Plotly Express, Altair, Bokeh, PyECharts
- **Grammar & declarative libraries:** Plotnine, HoloViews, hvPlot, Polars plotting

**Backend limitations to keep in mind:**

- Support applies to verified chart types and library versions rather than every third-party chart plugin or arbitrary future release.
- Interactive (`Plotly`, `Bokeh`, `PyECharts`) and declarative (`Altair`, `HoloViews`, `hvPlot`, `Plotnine`, `Polars`) backends require passing the chart object explicitly (`fig` / `target`), and declarative wrappers return a new styled object that must be reassigned.
- Interactive web backends reference font families through CSS with system fallbacks when fonts are not installed locally in the viewing browser.
- `Yellowbrick 1.5`'s upstream `ResidualsPlot` fails under `scikit-learn >= 1.6` independently of SatyArt.

---

## Export Formats

`satyart.export()` supports `.png`, `.jpg`, `.jpeg`, `.svg`, `.pdf`, `.webp`, and `.html` inferred from the destination extension. Format availability depends on the backend, and unsupported combinations raise `UnsupportedFormatError` rather than silently substituting another format:

| Backend | Static / Raster (`png`, `jpg`, `jpeg`, `webp`) | Vector (`svg`, `pdf`) | Interactive (`html`) | Optional Export Dependencies |
|---|---|---|---|---|
| Matplotlib / Seaborn / Pandas / GeoPandas / NetworkX / Yellowbrick / Missingno | Yes | Yes | No | `pillow` for JPEG and WebP |
| Plotnine | Yes | Yes | No | `pillow` for JPEG and WebP |
| Plotly & Plotly Express | With `kaleido` | With `kaleido` | Yes (offline) | `kaleido` + Chrome/Edge/Chromium |
| Altair & Polars plotting | With `vl-convert-python` | With `vl-convert-python` | Yes (offline) | `vl-convert-python` (+ `pillow` for JPEG/WebP) |
| Bokeh | With `selenium` | `svg` with `selenium`; no `pdf` | Yes (offline) | `selenium` + browser webdriver (+ `pillow` for JPEG/WebP) |
| HoloViews & hvPlot | Depends on active backend | Depends on active backend | Yes (offline) | Matplotlib or Bokeh rules apply |
| PyECharts | No | No | Yes | Standard HTML references ECharts JS script URL |

Notes: `transparent=True` is supported for `png`, `webp`, `svg`, and `pdf`, and raises `InvalidExportOptionError` on `jpg`, `jpeg`, and `html`. See [Export Compatibility](docs/EXPORT_COMPATIBILITY.md) for details.

---

## Documentation & Learning

- [Complete User Guide](docs/USAGE.md) — Step-by-step guide covering installation, `beautify()`, `export()`, all 16 libraries, chart types, troubleshooting, and best practices
- [Public API Reference](docs/API.md) — Complete signatures, parameters, return values, and exception hierarchy for `satyart.beautify()` and `satyart.export()`
- [Quick Reference Cheat Sheet](docs/CHEATSHEET.md) — One-page summary of installation, API flags, supported backends, export formats, and error fixes
- [Interactive Jupyter Tutorial](examples/SatyArt_Tutorial.ipynb) — Executable Jupyter / Google Colab notebook walking through styles, exports, chart types, and all 16 ecosystems
- [Compatibility Matrix](docs/COMPATIBILITY.md) — Verified Python environments (`3.12` and `3.14`), library coverage, and chart-level status
- [Export Compatibility](docs/EXPORT_COMPATIBILITY.md) — Detailed format matrix, font embedding, DPI scaling, and optional dependencies
- [Technical Blueprint](docs/BLUEPRINT.md) — Adapter architecture, lazy imports, and design module layout
- [Design Specification](references/DESIGN_SPEC.md) — Exact color palettes, typography, and geometry rules for `normal` and `premium`
- [Changelog](CHANGELOG.md) — Release notes for `0.1.0`

---

## Contributing

```bash
git clone https://github.com/satyearth/satyart.git
cd satyart
pip install -e ".[all,dev]"
python -m pytest
```

When contributing, keep the public API strictly limited to `satyart.beautify()` and `satyart.export()`, preserve data accuracy and semantic colors, verify idempotency across `normal` and `premium` switching, and avoid runtime network requests or mandatory dependencies in core `satyart`.

---

## License

SatyArt source code is released under the **MIT License** ([LICENSE](LICENSE)).

Bundled `DM Sans`, `Lora`, and `Inter` font files in `src/satyart/fonts/` are distributed under the **SIL Open Font License 1.1 (`OFL-1.1`)**. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for attributions and license texts.
