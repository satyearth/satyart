# SatyArt

**One Line. Beautiful Charts.**

[![Version 0.1.0](https://img.shields.io/badge/version-0.1.0-1F6E58)](https://github.com/satyearth/satyart/releases/tag/v0.1.0)
[![Python >=3.9](https://img.shields.io/badge/python-%3E%3D3.9-1F6E58)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-C85032)](LICENSE)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/satyearth/satyart/blob/main/examples/satyart.ipynb)

SatyArt transforms existing Python visualizations across 16 plotting ecosystems into cohesive, publication-ready charts with a single function call and exports them cleanly across image, vector, and interactive HTML formats — without altering your underlying data, axis scales, statistical values, or explicit semantic colors.

<table>
  <tr>
    <th width="50%">Normal — Botanical Terracotta (<a href="examples/output/normal/master_9.png">full resolution</a>)</th>
    <th width="50%">Premium — Editorial (<a href="examples/output/premium/master_9.png">full resolution</a>)</th>
  </tr>
  <tr>
    <td align="center">
      <a href="examples/output/normal/master_9.png">
        <img src="examples/output/normal/master_9.png" alt="SatyArt Normal Botanical Terracotta 9-chart showcase" width="420" />
      </a>
    </td>
    <td align="center">
      <a href="examples/output/premium/master_9.png">
        <img src="examples/output/premium/master_9.png" alt="SatyArt Premium Editorial 9-chart showcase" width="420" />
      </a>
    </td>
  </tr>
</table>

*Master 9 reference charts rendered with `satyart.beautify()` on identical datasets using [generate_reference_gallery.py](examples/generate_reference_gallery.py).*

---

## Features

- **One-line beautification:** Style active Matplotlib figures or explicit chart objects cleanly via `satyart.beautify()`.
- **Two free built-in styles:** `normal` (**Botanical Terracotta**, default) and `premium` (**Premium Editorial**), both completely free with reversible bidirectional switching and strict idempotency.
- **Data & semantic integrity:** Preserves numeric arrays, category ordering, log/custom axis scales, error bars, hover tooltips, and explicit user-supplied semantic colors.
- **Refined chart geometry:** Applies directional outer-only rounded bar caps (without baseline notches), bounded-only `0–100`/`0–1` horizontal gauge tracks (`normal`), surface-tinted non-muddy overlapping area fills, centered diverging correlation heatmaps, and borderless legends.
- **Multi-format atomic export:** Exports `.png`, `.jpg`, `.jpeg`, `.svg`, `.pdf`, `.webp`, and `.html` via `satyart.export()` using same-directory staging and atomic replacement (`os.replace`).
- **Zero mandatory dependencies & offline typography:** Core `import satyart` imports no heavy plotting backends (`dependencies = []`) and bundles static `OFL-1.1` fonts (`DM Sans`, `Lora`, `Inter`) with zero telemetry or runtime font downloads.

---

## Installation

SatyArt requires **Python 3.9 or later**. Install from [PyPI](https://pypi.org/project/satyart/):

```bash
pip install satyart
```

Optional extras install static export engines or specific plotting backends when needed:

```bash
pip install "satyart[export]"      # pillow, kaleido, vl-convert-python
pip install "satyart[all]"         # all optional plotting backends + export tools
```

---

## Quick Start

Create a chart in your plotting library as usual, then beautify and export in two lines (`import satyart` without aliases):

```python
import satyart

satyart.beautify()
satyart.export("chart.png")
```

---

## Beautify API

`satyart.beautify(target=None, style="normal")` styles an existing chart in one line:

```python
import satyart

satyart.beautify()                          # Active Matplotlib figure ('normal' style)
satyart.beautify(style="normal")            # Explicit Botanical Terracotta (default)
satyart.beautify(style="premium")           # Switch to free Premium Editorial style
satyart.beautify(fig)                       # Target explicit figure/axes/Plotly/Bokeh/PyECharts
chart = satyart.beautify(chart)             # Reassign return value for declarative backends
```

| Pattern | Target | Behavior | Backends |
| --- | --- | --- | --- |
| `satyart.beautify()` | Active figure (`None`) | Styles active `plt.gcf()` in place and returns it | Matplotlib, Seaborn, Pandas, NetworkX, GeoPandas, Missingno |
| `satyart.beautify(fig)` | Explicit handle | Styles `fig`/`ax`/grid/visualizer in place and returns it | Above + Seaborn Grids, `subplots=True` arrays, Yellowbrick, Plotly, Plotly Express, Bokeh, PyECharts |
| `chart = satyart.beautify(chart)` | Declarative chart | Returns a new styled copy; original variable stays unmodified | Altair, Polars `.plot`, Plotnine, HoloViews, hvPlot |

---

## Normal and Premium Styles

Both built-in styles are **completely free** (`premium` is a visual style name, not a paid feature):

- **`normal` (Default — Botanical Terracotta):** Warm linen canvas (`#FAF8F4`), terracotta (`#C85032`), forest pine (`#1F6E58`), honey saffron (`#D99B26`), and aubergine (`#5C4D7D`), `DM Sans` typography, dotted gridlines, `3.5 px` directional bar corners, and subtle gauge tracks for bounded `0–100`/`0–1` scales.
- **`premium` (Free Built-In — Premium Editorial):** Ivory paper (`#F5F3ED`) with crisp white plates (`#FFFEFB`), dark top accent rule (`#181A20`), indigo (`#3C3499`), teal (`#0E8B7A`), gold (`#C88919`), and coral (`#CC5547`), `Lora` serif headings with `Inter` body text, and uncluttered direct callouts.

---

## Before and After Chart Comparisons

<table>
  <tr>
    <th width="50%">Before vs. Normal (<a href="examples/output/comparisons/before_vs_normal_master9.png">full resolution</a>)</th>
    <th width="50%">Before vs. Premium (<a href="examples/output/comparisons/before_vs_premium_master9.png">full resolution</a>)</th>
  </tr>
  <tr>
    <td align="center">
      <a href="examples/output/comparisons/before_vs_normal_master9.png">
        <img src="examples/output/comparisons/before_vs_normal_master9.png" alt="Default Matplotlib vs SatyArt Normal Botanical Terracotta" width="420" />
      </a>
    </td>
    <td align="center">
      <a href="examples/output/comparisons/before_vs_premium_master9.png">
        <img src="examples/output/comparisons/before_vs_premium_master9.png" alt="Default Matplotlib vs SatyArt Premium Editorial" width="420" />
      </a>
    </td>
  </tr>
</table>

*Also view [Normal vs. Premium side-by-side](examples/output/comparisons/normal_vs_premium_master9.png).*

---

## Export API

`satyart.export(path, fig=None, dpi=300, transparent=False, *, overwrite=True)` saves existing charts across seven formats inferred from the file extension and returns a `pathlib.Path`:

```python
import satyart

satyart.export("chart.png")                         # Active figure to 300 DPI PNG
satyart.export("chart.png", dpi=300)                # Custom raster resolution (1..2400 DPI)
satyart.export("chart.png", transparent=True)       # Transparent background (non-mutating)
satyart.export("chart.png", overwrite=False)        # Raise DestinationExistsError if present
satyart.export("chart.pdf", fig=fig)                # Export an explicit figure or chart object
```

| Format | Type | `transparent=True` | Matplotlib / Plotnine | Plotly / PX | Altair / Polars | Bokeh | PyECharts | HoloViews / hvPlot |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `.png` | Raster | Supported | Built-in | `kaleido` | `vl-convert-python` | `selenium` | — | Matches backend |
| `.jpg` / `.jpeg` | Raster | Rejected | `pillow` | `kaleido` | `vl-convert` + `pillow` | `selenium` + `pillow` | — | Matches backend |
| `.webp` | Raster | Supported | `pillow` | `kaleido` | `vl-convert` + `pillow` | `selenium` + `pillow` | — | Matches backend |
| `.svg` | Vector | Supported | Built-in | `kaleido` | `vl-convert-python` | `selenium` | — | Matches backend |
| `.pdf` | Vector | Supported | Built-in | `kaleido` | `vl-convert-python` | — | — | Matplotlib only |
| `.html` | Interactive | Rejected | — | Built-in | Built-in | Built-in | Built-in | Built-in |

Unsupported backend/format pairs and invalid options raise explicit exceptions (such as `UnsupportedFormatError`, `InvalidExportOptionError`, or `MissingExportDependencyError`) without corrupting existing files. See [Export Compatibility](docs/EXPORT_COMPATIBILITY.md).

---

## Supported Libraries (16 Verified Ecosystems)

- **Matplotlib ecosystem (active or explicit, in-place):** Matplotlib, Seaborn, Pandas plotting, GeoPandas, NetworkX, Yellowbrick, Missingno
- **Interactive web backends (explicit required, in-place):** Plotly, Plotly Express, Bokeh, PyECharts
- **Grammar & declarative backends (explicit required, reassign return value):** Altair, Polars plotting, Plotnine, HoloViews, hvPlot

Full chart-level status and version matrices live in [Compatibility Matrix](docs/COMPATIBILITY.md).

---

## Google Colab Tutorial

Open [examples/satyart.ipynb](examples/satyart.ipynb) (or launch via the **Open in Colab** link/badge above) for a short interactive quick-start covering:

1. Installing with `%pip install satyart` and importing without aliases.
2. Styling an existing Matplotlib chart with `satyart.beautify()` (`normal`) and `satyart.beautify(style="premium")`.
3. Targeting explicit figure handles with `satyart.beautify(fig)`.
4. Exporting PNG, custom `dpi`, `transparent=True`, `overwrite=False`, and PDF via `satyart.export()`.
5. Summarizing integration across all 16 ecosystems.

---

## Example Chart Galleries

Generated showcases and sample vector/raster exports live under [`examples/output/`](examples/output) and are reproducible with the scripts in [`examples/`](examples):

| Category / Artifact | Generator | Normal (`Botanical Terracotta`) | Premium (`Editorial`) |
| --- | --- | --- | --- |
| Master 9 Reference Charts | [generate_reference_gallery.py](examples/generate_reference_gallery.py) | [master_9.png](examples/output/normal/master_9.png) | [master_9.png](examples/output/premium/master_9.png) |
| Statistical Charts | [generate_all_charts_showcase.py](examples/generate_all_charts_showcase.py) | [statistical.png](examples/output/normal/statistical.png) | [statistical.png](examples/output/premium/statistical.png) |
| Relationship & Matrix | [generate_all_charts_showcase.py](examples/generate_all_charts_showcase.py) | [relationship_matrix.png](examples/output/normal/relationship_matrix.png) | [relationship_matrix.png](examples/output/premium/relationship_matrix.png) |
| Advanced & Combined | [generate_all_charts_showcase.py](examples/generate_all_charts_showcase.py) | [advanced_combined.png](examples/output/normal/advanced_combined.png) | [advanced_combined.png](examples/output/premium/advanced_combined.png) |
| Sample Exports (`SVG`, `PDF`, `PNG`) | [generate_export_showcase.py](examples/generate_export_showcase.py) | [vertical_bar.svg](examples/output/exports/normal/vertical_bar_normal.svg) · [subplots.pdf](examples/output/exports/normal/advanced_subplots_normal.pdf) | [vertical_bar.svg](examples/output/exports/premium/vertical_bar_premium.svg) · [subplots.pdf](examples/output/exports/premium/advanced_subplots_premium.pdf) |

---

## Documentation

- [User Guide](docs/USAGE.md) — SatyArt beautify and export workflow grouped by ecosystem
- [Quick Reference Cheat Sheet](docs/CHEATSHEET.md) — One-page command and exception summary
- [API Reference](docs/API.md) — Exact function signatures, parameter specs, return values, and exceptions
- [Compatibility Matrix](docs/COMPATIBILITY.md) — Verified Python environments, libraries, and chart types
- [Export Compatibility](docs/EXPORT_COMPATIBILITY.md) — Format matrix, font embedding, DPI scaling, and optional exporters
- [Technical Blueprint](docs/BLUEPRINT.md) — Adapter architecture, lazy imports, and design system
- [Design Specification](references/DESIGN_SPEC.md) — Palette hex tokens, typography stacks, and geometry rules
- [Changelog](CHANGELOG.md) — Release notes for `0.1.0`

---

## Compatibility & Limitations

- **Verified test environments:** Verified on Python `3.12.16` (all 16 ecosystems, `54 passed`) and Python `3.14.10` (`48 passed, 6 skipped` where optional third-party ecosystems are absent globally; an isolated Python `3.14.10` venv verified those 6 optional packages separately). Live end-to-end execution on Linux, macOS, and hosted Colab remains unverified.
- **Optional export dependencies:** Static Plotly exports require `kaleido` plus local Chrome, Edge, or Chromium; static Altair/Polars exports require `vl-convert-python`; static Bokeh exports require `selenium` plus a matching browser webdriver; JPEG/WebP conversion uses `pillow`.
- **Backend constraints:** PyECharts exports `.html` only; Bokeh does not support `.pdf`; Matplotlib and Plotnine do not export `.html`; Yellowbrick `1.5`'s `ResidualsPlot` fails upstream under `scikit-learn >= 1.6` independently of SatyArt.
- **Typography portability:** Matplotlib/Plotnine `.svg` converts text to vector paths (`svg.fonttype = "path"`) and `.pdf` embeds Type 42 fonts offline, whereas interactive `.html` exports specify CSS font stacks that fall back to system fonts when bundled families are not installed on the viewing browser.

---

## Privacy & Security

SatyArt operates locally with zero telemetry, external analytics, or runtime font downloads. Exports validate destination paths, options, and symlink overwrite guards upfront, stage files in the destination directory, and atomically replace via `os.replace` so failed renders do not corrupt existing files; core `satyart` avoids `eval`, `exec`, and shell commands. Note that standard PyECharts `.html` output references its upstream ECharts JS script URL by default unless configured otherwise.

---

## License

SatyArt is released under the [MIT License](LICENSE). Bundled typography (`DM Sans`, `Lora`, `Inter`) in `src/satyart/fonts/` is licensed under the SIL Open Font License 1.1 (`OFL-1.1`); see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
