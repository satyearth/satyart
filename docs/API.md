# SatyArt Public API Reference

**SatyArt — One Line. Beautiful Charts.**

Version: `0.1.0` *(in release-ready source state; not yet published on PyPI)*

SatyArt intentionally exposes **exactly two public functional APIs**:
- `satyart.beautify()`
- `satyart.export()`

Always import directly without an alias:

```python
import satyart
```

---

## 1. `satyart.beautify(target=None, style="normal")`

Transform an existing chart, figure, axes, or visualization object into one of SatyArt's two free built-in styles without altering data, scales, semantic user colors, or analytical meaning.

### Signature
```python
satyart.beautify(target: Any = None, style: Literal["normal", "premium"] = "normal") -> Any
```

### Arguments
| Parameter | Type | Default | Description |
|---|---|---|---|
| `target` | `Any \| None` | `None` | Existing chart/figure/axes object. When `None`, resolves the currently active Matplotlib figure if `matplotlib.pyplot` is imported and has an open figure. Raises `NoActiveChartError` otherwise. Imperative interactive libraries (`Plotly`, `Bokeh`, `PyECharts`) and declarative libraries (`Altair`, `HoloViews`, `hvPlot`, `Plotnine`, `Polars`) require an explicit `target`. |
| `style` | `"normal" \| "premium"` | `"normal"` | Built-in free style. `"normal"` applies **Botanical Terracotta** (warm linen `#FAF8F4`, burnt terracotta `#C85032`, pine `#1F6E58`, saffron `#D99B26`, aubergine `#5C4D7D`, bundled `DM Sans`). `"premium"` applies **Premium Editorial** (warm ivory paper `#F5F3ED` + crisp plate `#FFFEFB`, top `#181A20` accent rule, indigo `#3C3499`, teal `#0E8B7A`, gold `#C88919`, coral `#CC5547`, bundled `Lora` headings + `Inter` body). |

### Returns
- Mutates imperative figures (`Matplotlib`, `Seaborn`, `Pandas`, `NetworkX`, `GeoPandas`, `Yellowbrick`, `Missingno`, `Plotly`, `Bokeh`, `PyECharts`) in-place and returns `target`.
- Returns a styled shallow copy for declarative objects (`Altair`, `HoloViews`, `hvPlot`, `Plotnine`, `Polars`) — reassign the return value: `chart = satyart.beautify(chart)`.

### Guarantees
- **Idempotent & Reversible:** Repeated calls do not duplicate helper elements, and switching `"normal" <-> "premium"` swaps colors, fonts, top accent rules, and bounded gauge tracks cleanly.
- **Zero-Dependency Core & No Global Side Effects:** Never mutates `matplotlib.rcParams` or imports plotting libraries at `import satyart` time.

### Exceptions
- `InvalidStyleError(SatyArtError, ValueError)`: `style` is not `"normal"` or `"premium"`.
- `NoActiveChartError(SatyArtError)`: `target is None` and no active Matplotlib figure exists.
- `EmptyChartError(SatyArtError)`: Target figure has no axes or traces.
- `UnsupportedChartError(SatyArtError)`: Target object is not from a supported visualization library.

---

## 2. `satyart.export(path, fig=None, dpi=300, transparent=False, *, overwrite=True)`

Export an existing visualization cleanly to PNG, JPG/JPEG, SVG, PDF, HTML, or WebP via its underlying backend, using atomic temporary staging so failed exports never leave corrupted destination files.

### Signature
```python
satyart.export(
    path: str | os.PathLike[str],
    fig: Any = None,
    dpi: int = 300,
    transparent: bool = False,
    *,
    overwrite: bool = True,
) -> pathlib.Path
```

### Arguments
| Parameter | Type | Default | Description |
|---|---|---|---|
| `path` | `str \| os.PathLike[str]` | *(required)* | Output file path (`str` or `pathlib.Path`). Format is inferred strictly from the file extension: `.png`, `.jpg`, `.jpeg`, `.svg`, `.pdf`, `.html`, or `.webp`. Unicode filenames and Windows/macOS/Linux paths are supported. Parent directory must exist. |
| `fig` | `Any \| None` | `None` | Chart/figure object to export. When `None`, detects and exports the currently active Matplotlib figure without auto-beautifying or altering it. Explicit `fig=` is required for Plotly, Altair, Bokeh, PyECharts, HoloViews/hvPlot, Plotnine, and Polars charts. |
| `dpi` | `int` | `300` | Raster resolution in dots per inch (`1` to `2400`). Scales PNG/JPG/JPEG/WebP outputs across Matplotlib/Plotnine/Plotly/Altair. |
| `transparent` | `bool` | `False` | Export with transparent background on compatible formats (`png`, `svg`, `pdf`, `webp`). Original chart colors remain unmodified after export. Raises `InvalidExportOptionError` if used with `jpg`, `jpeg`, or `html`. |
| `overwrite` | `bool` | `True` | Overwrite policy (keyword-only). Defaults to `True` (atomic replacement via same-directory staging temp file). Set `overwrite=False` to raise `DestinationExistsError` when `path` already exists. |

### Returns
- `pathlib.Path` pointing to the exported file.

### Error Handling & Exception Hierarchy
All exceptions inherit from `satyart.exceptions.SatyArtError`:
- `InvalidDestinationError(ExportError, ValueError)`: Missing extension, empty/invalid path, existing directory target, or non-existent parent directory.
- `DestinationExistsError(ExportError, FileExistsError)`: Destination file exists and `overwrite=False`.
- `UnsupportedFormatError(ExportError, ValueError)`: Unknown extension or format unsupported by the target backend (e.g. `.html` for Matplotlib/Plotnine, `.pdf` for Bokeh/PyECharts).
- `InvalidExportOptionError(ExportError, ValueError)`: Invalid `dpi` (`<= 0`, `> 2400`, `bool`, non-finite, non-numeric), non-boolean `transparent`/`overwrite`, or `transparent=True` on `.jpg`/`.jpeg`/`.html`.
- `MissingExportDependencyError(BackendUnavailableError, ExportError)`: Required optional export package (`kaleido`, `vl-convert-python`, `selenium`, `pillow`) or local browser binary is missing, with clear install commands.
- `NoActiveChartError(SatyArtError)`: No active Matplotlib figure or supplied Matplotlib figure has already been closed.
- `EmptyChartError(SatyArtError)` / `UnsupportedChartError(SatyArtError)` / `ExportError(SatyArtError)`: Empty, unsupported, permission-denied, or failed renders (existing files remain untouched on error).

---

## 3. Executable Quick Examples

```python
import matplotlib.pyplot as plt
import satyart

# 1. Implicit Matplotlib flow
plt.bar(["Jan", "Feb", "Mar", "Apr"], [42, 68, 54, 89])
plt.title("Monthly Active Accounts")
satyart.beautify()                          # Botanical Terracotta ('normal')
satyart.export("accounts_normal.png")       # 300 DPI PNG
satyart.beautify(style="premium")           # Switch cleanly to Premium Editorial
satyart.export("accounts_premium.pdf")      # Vector PDF
satyart.export("accounts_transparent.png", transparent=True)
plt.close()

# 2. Explicit Plotly / Altair flow
import plotly.express as px

fig = px.bar(x=["A", "B", "C"], y=[20, 50, 35], title="Category Volume")
satyart.beautify(fig, style="premium")
satyart.export("category.html", fig=fig)
satyart.export("category.svg", fig=fig)     # Requires `kaleido` + Chrome/Edge/Chromium
```
