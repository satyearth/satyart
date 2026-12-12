# SatyArt API Reference

**Version:** `0.2.0`

SatyArt has one public functional API:

```python
import satyart

satyart.beautify(target=None, style="normal")
```

The package also exposes `satyart.__version__`.

## `satyart.beautify`

Applies `"normal"` (Botanical Terracotta) or `"premium"` (Premium Editorial) to an existing chart.

### Parameters

| Parameter | Default | Description |
|---|---|---|
| `target` | `None` | Existing chart, figure, axes, grid, or visualization object. When omitted, SatyArt detects the active open Matplotlib figure. |
| `style` | `"normal"` | `"normal"` or `"premium"`. Invalid values raise `InvalidStyleError`. |

### Supported forms

```python
satyart.beautify()
satyart.beautify(style="normal")
satyart.beautify(style="premium")
satyart.beautify(target=fig)
satyart.beautify(target=fig, style="normal")
satyart.beautify(target=fig, style="premium")
```

Positional arguments are supported:

```python
satyart.beautify(fig)
satyart.beautify(fig, "premium")
```

### Return value

The beautified target is returned. Imperative backends mutate and return the target. Declarative backends return a styled copy, so assign the result:

```python
chart = satyart.beautify(chart, style="premium")
```

### Behavior

- Call `beautify` again after editing chart elements. Repeated calls refresh the styling and direct labels.
- Normal and Premium can be switched on the same chart.
- Chart data, axis scales, labels, chart type, semantic colors, and interactivity remain intact.
- Core import is dependency-free and performs no global Matplotlib configuration.
- Run beautify before closing a Matplotlib figure.
- Save charts using the plotting library's native save/export function.

## Exceptions

All exceptions inherit from `SatyArtError`:

- `NoActiveChartError`: no active open Matplotlib figure or an explicitly closed figure.
- `EmptyChartError`: target has no axes or renderable chart.
- `UnsupportedChartError`: target is not supported.
- `BackendUnavailableError`: required optional visualization backend is unavailable.
- `InvalidStyleError`: style is not `"normal"` or `"premium"`.

`satyart.export()` is intentionally not part of SatyArt 0.2.0. It was removed as a breaking change.
