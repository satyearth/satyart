# SatyArt API Reference

**Version** `1.0.0`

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

Imperative backends update and return the target. Declarative backends can return a new chart or reuse an already styled object. Always keep the result.

```python
chart = satyart.beautify(chart, style="premium")
```

### Behavior

- Call `beautify` again after editing chart elements. Repeated calls refresh the styling and direct labels.
- Normal and Premium can be switched on the same chart.
- Chart data, axis scales, labels, chart type, semantic colors, and interactivity remain intact.
- Core import is dependency-free and performs no global Matplotlib configuration.
- Run beautify before closing a Matplotlib figure.
- Save with the plotting library's native method before display.

## Exceptions

All exceptions inherit from `SatyArtError`:

- `NoActiveChartError`: no active open Matplotlib figure or an explicitly closed figure.
- `EmptyChartError`: target has no axes or renderable chart.
- `UnsupportedChartError`: target is not supported.
- `InvalidStyleError`: style is not `"normal"` or `"premium"`.

Errors raised by a plotting library can also propagate to the caller.
