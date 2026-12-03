# SatyArt Quick Reference Cheat Sheet (`v0.1.0`)

One-page API reference for **SatyArt**. Always import directly without aliases:

```python
import satyart
```

---

## 1. Installation

> **PyPI Status:** Pending PyPI release — install via `pip install satyart` after publication, or install locally from a source clone right now via `pip install .`.

```bash
pip install satyart                 # After PyPI publication
pip install .                       # From local repository clone
pip install -e ".[export]"          # Local dev + pillow, kaleido, vl-convert-python
pip install -e ".[all]"             # Local dev + all supported plotting & export extras
pip install -e ".[matplotlib,seaborn,plotly]"  # Pick specific backends
```

Declared optional extras in `pyproject.toml`: `matplotlib`, `seaborn`, `pandas`, `plotly`, `altair`, `bokeh`, `pyecharts`, `holoviews`, `plotnine`, `export`, `all`, `dev`.  
Additional optional ecosystems installed individually: `pip install networkx geopandas yellowbrick missingno polars selenium`.

---

## 2. Public API (Complete Surface)

SatyArt exposes strictly:
- `satyart.beautify(target=None, style="normal")`
- `satyart.export(path, fig=None, dpi=300, transparent=False, *, overwrite=True)`
- `satyart.__version__` (`"0.1.0"`)

### `satyart.beautify`

```python
satyart.beautify(target=None, style="normal")
```

| Parameter | Default | Values / Notes |
|---|---|---|
| `target` | `None` | Chart/figure/axes/grid/visualizer object. `None` detects active Matplotlib `plt.gcf()` (if `matplotlib.pyplot` is imported and open). |
| `style` | `"normal"` | `"normal"` (**Botanical Terracotta**) or `"premium"` (**Premium Editorial**). Both are free. |

- **Returns:** Same object (mutated in-place for Matplotlib/Plotly/Bokeh/PyECharts) or a styled copy (reassign for Altair, HoloViews, hvPlot, Plotnine, Polars).

### `satyart.export`

```python
satyart.export(
    path,
    fig=None,
    dpi=300,
    transparent=False,
    *,
    overwrite=True,
) -> pathlib.Path
```

| Parameter | Default | Values / Notes |
|---|---|---|
| `path` | *(required)* | `str` or `pathlib.Path`. Extension determines format (`png`, `jpg`, `jpeg`, `svg`, `pdf`, `webp`, `html`). Parent folder must exist. |
| `fig` | `None` | Chart object (`None` uses active Matplotlib figure without auto-beautifying). Required explicitly for interactive/declarative backends. |
| `dpi` | `300` | Finite number `1..2400` (raster DPI). |
| `transparent` | `False` | `True` enables alpha transparency (`png`, `webp`, `svg`, `pdf`). Rejected on `jpg`, `jpeg`, `html`. Does not mutate `fig`. |
| `overwrite` | `True` | Keyword-only. `True` swaps atomically (`os.replace`); `False` raises `DestinationExistsError` if target or symlink exists. |

---

## 3. Common Patterns

```python
# 1. Implicit Matplotlib active figure
plt.bar(["A", "B", "C"], [10, 25, 18])
satyart.beautify()                          # style="normal"
satyart.export("chart_normal.png")          # dpi=300

# 2. Switch cleanly to Premium Editorial + Vector PDF / Transparent PNG
satyart.beautify(style="premium")
satyart.export("chart_premium.pdf")
satyart.export("chart_alpha.png", transparent=True)

# 3. Explicit target (Plotly / Bokeh / PyECharts / GeoPandas / Multi-figure)
satyart.beautify(fig, style="premium")
satyart.export("chart.html", fig=fig)

# 4. Declarative libraries (REASSIGN return value!)
chart = satyart.beautify(chart, style="normal")
satyart.export("chart.svg", fig=chart)
```

---

## 4. Export Format & Backend Matrix

| Format | Matplotlib / Seaborn / Pandas / NetworkX / GeoPandas / Missingno / Yellowbrick | Plotnine | Plotly / PX | Altair / Polars | Bokeh | PyECharts | HoloViews / hvPlot | Transparent? |
|---|---|---|---|---|---|---|---|---|
| `.png` | Native | Native | `kaleido` | `vl-convert-python` | `selenium` | — | Matches backend | Yes |
| `.jpg` / `.jpeg` | `pillow` | `pillow` | `kaleido` | `vl-convert-python` + `pillow` | `selenium` + `pillow` | — | Matches backend | **No** |
| `.webp` | `pillow` | `pillow` | `kaleido` | `vl-convert-python` + `pillow` | `selenium` + `pillow` | — | Matches backend | Yes |
| `.svg` | Native | Native | `kaleido` | `vl-convert-python` | `selenium` | — | Matches backend | Yes |
| `.pdf` | Native | Native | `kaleido` | `vl-convert-python` | — | — | MPL only | Yes |
| `.html` | — | — | Native | Native | Native | Native | Native | **No** |

*(Supported entries marked `—` raise `UnsupportedFormatError` cleanly.)*

---

## 5. Quick One-Liners by Backend

| Backend | Usage | Backend | Usage |
|---|---|---|---|
| **Matplotlib** | `satyart.beautify()` | **Plotnine** | `gg = satyart.beautify(gg)` |
| **Seaborn** | `satyart.beautify(fig)` / `satyart.beautify(grid)` | **HoloViews** | `hv_obj = satyart.beautify(hv_obj)` |
| **Pandas** | `satyart.beautify(ax)` or `satyart.beautify(axes)` | **hvPlot** | `p = satyart.beautify(df.hvplot.bar(...))` |
| **Plotly / PX** | `satyart.beautify(fig)` | **NetworkX** | `satyart.beautify(ax)` |
| **Altair** | `chart = satyart.beautify(chart)` | **GeoPandas** | `satyart.beautify(ax)` |
| **Bokeh** | `satyart.beautify(plot)` | **Yellowbrick** | `satyart.beautify(visualizer)` |
| **PyECharts** | `satyart.beautify(bar)` | **Missingno** | `satyart.beautify(ax)` |
| **Polars** | `chart = satyart.beautify(df.plot.bar(...))` | | |

---

## 6. Common Exceptions & Fixes (`satyart.exceptions`)

| Exception | Fix |
|---|---|
| `NoActiveChartError` | Plot something first (`plt.bar(...)`) or pass `fig=fig` explicitly; don't pass closed figures. |
| `EmptyChartError` | Add data/traces/axes before calling `beautify()` or `export()`. |
| `InvalidStyleError` | Use lowercase `"normal"` or `"premium"` only. |
| `UnsupportedChartError` | Pass a supported chart/figure/axes object (remember `fig=` for non-Matplotlib libs). |
| `InvalidDestinationError` | Add a valid extension (`chart.png`) and ensure parent directory exists (`mkdir`). |
| `DestinationExistsError` | Remove `overwrite=False` or choose a new output filename. |
| `UnsupportedFormatError` | Pick a format supported by your backend (e.g. `.html` for PyECharts; `.png`/`.pdf` for Matplotlib). |
| `InvalidExportOptionError` | Set `1 <= dpi <= 2400` and avoid `transparent=True` on `.jpg`, `.jpeg`, or `.html`. |
| `MissingExportDependencyError` | Install the missing optional engine (`pillow`, `kaleido`, `vl-convert-python`, or `selenium` + webdriver). |

See [USAGE.md](USAGE.md), [API.md](API.md), [COMPATIBILITY.md](COMPATIBILITY.md), and [EXPORT_COMPATIBILITY.md](EXPORT_COMPATIBILITY.md) for complete documentation.
