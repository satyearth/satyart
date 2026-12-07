# SatyArt API Reference

**Version:** `0.1.0`

SatyArt exposes two public functions (`satyart.beautify` and `satyart.export`) and `__version__`. Import directly without an alias:

```python
import satyart
```

---

## `satyart.beautify`

```python
satyart.beautify(target=None, style="normal")
```

Applies one of SatyArt's two free built-in styles (`"normal"` or `"premium"`) to an existing chart without altering underlying data, scales, or explicit semantic colors.

### Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `target` | `Any \| None` | `None` | Existing chart, figure, axes, array of axes, Seaborn grid, or Yellowbrick visualizer. When `None`, resolves the active Matplotlib figure (`plt.gcf()`) if `matplotlib.pyplot` is imported and open; raises `NoActiveChartError` otherwise. Non-Matplotlib backends require an explicit `target`. |
| `style` | `Literal["normal", "premium"]` | `"normal"` | Built-in style: `"normal"` (**Botanical Terracotta**) or `"premium"` (**Premium Editorial**). Raises `InvalidStyleError` for any other value. |

### Return Value

- **In-place backends** (`Matplotlib`, `Seaborn`, `Pandas`, `NetworkX`, `GeoPandas`, `Yellowbrick`, `Missingno`, `Plotly`, `Bokeh`, `PyECharts`): mutates and returns `target`.
- **Declarative backends** (`Altair`, `Polars`, `Plotnine`, `HoloViews`, `hvPlot`): returns a styled copy (`chart = satyart.beautify(chart)`).

### Behavior Guarantees

- **Idempotent & reversible:** Repeated calls and switching between `"normal"` and `"premium"` cleanly update colors, typography, rules, and helper elements without duplicating artists.
- **Lazy & side-effect free:** Core `import satyart` imports no plotting libraries and never mutates `matplotlib.rcParams`.

---

## `satyart.export`

```text
satyart.export(
    path,
    fig=None,
    dpi=300,
    transparent=False,
    *,
    overwrite=True,
)
```

Exports an existing chart to `.png`, `.jpg`, `.jpeg`, `.svg`, `.pdf`, `.webp`, or `.html` using same-directory temporary staging and atomic replacement (`os.replace`). Never auto-beautifies or mutates the caller's chart.

### Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `path` | `str \| os.PathLike[str]` | *(required)* | Output file path. Format is inferred from the extension (`.png`, `.jpg`, `.jpeg`, `.svg`, `.pdf`, `.webp`, `.html`). Parent directory must already exist. |
| `fig` | `Any \| None` | `None` | Existing chart object. When `None`, exports the active Matplotlib figure. Pass `fig=` explicitly for non-Matplotlib charts and headless Matplotlib figures. Export pyplot figures before closing them. |
| `dpi` | `int` | `300` | Raster resolution between `1` and `2400` DPI (accepts `int` or finite `float`, normalized to integer). |
| `transparent` | `bool` | `False` | Export with a transparent background (`png`, `webp`, `svg`, `pdf`). Raises `InvalidExportOptionError` on `jpg`, `jpeg`, and `html`. |
| `overwrite` | `bool` | `True` | Keyword-only. When `False`, raises `DestinationExistsError` if `path` exists (including symlinks). |

### Return Value

- `pathlib.Path` pointing to the written destination file.

---

## Exceptions (`satyart.exceptions`)

All SatyArt exceptions inherit from `SatyArtError`:

- `InvalidStyleError(SatyArtError, ValueError)`: `style` is not `"normal"` or `"premium"`.
- `NoActiveChartError(SatyArtError)`: No active Matplotlib figure when `target=None` / `fig=None`, or closed pyplot figure passed directly.
- `EmptyChartError(SatyArtError)`: Target figure has no axes or traces.
- `UnsupportedChartError(SatyArtError)`: Target object is not from a supported library.
- `InvalidDestinationError(ExportError, ValueError)`: Missing extension, empty/invalid path, existing directory, or missing parent directory.
- `DestinationExistsError(ExportError, FileExistsError)`: Destination file or symlink already exists with `overwrite=False`.
- `UnsupportedFormatError(ExportError, ValueError)`: Extension not supported overall or unsupported by the target backend.
- `InvalidExportOptionError(ExportError, ValueError)`: Invalid `dpi`, non-boolean option, or `transparent=True` on opaque format (`jpg`, `jpeg`, `html`).
- `MissingExportDependencyError(BackendUnavailableError, ExportError)`: Required optional exporter (`pillow`, `kaleido`, `vl-convert-python`, `selenium`) or browser runtime missing.
- `ExportError(SatyArtError)`: Filesystem permission error, backend render failure, or failed output signature check (existing files stay untouched).
