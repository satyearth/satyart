# SatyArt 1.0.0 Quick Reference

```python
import satyart
```

## Primary commands

```python
satyart.beautify()
satyart.beautify(style="normal")
satyart.beautify(style="premium")
satyart.beautify(target=fig)
satyart.beautify(target=fig, style="normal")
satyart.beautify(target=fig, style="premium")
```

Positional support:

```python
satyart.beautify(fig)
satyart.beautify(fig, "premium")
```

## Declarative return assignment

```python
chart = satyart.beautify(chart, style="premium")
```

Use this for Altair, Polars plotting, Plotnine, HoloViews, and hvPlot.

## Native saving

Save the Matplotlib figure after styling and before `plt.show()`.

```python
fig.savefig("chart.png", dpi=300)
```

## Common errors

| Error | Fix |
|---|---|
| `NoActiveChartError` | Create an open chart or pass `target=fig`. |
| `EmptyChartError` | Add data or axes before beautifying. |
| `InvalidStyleError` | Use `"normal"` or `"premium"`. |
| `UnsupportedChartError` | Pass a supported chart object. |

## Supported ecosystems

Matplotlib, Seaborn, Pandas, Plotly, Plotly Express, Altair, Bokeh, PyECharts, Plotnine, HoloViews, hvPlot, Polars, GeoPandas, NetworkX, Yellowbrick, Missingno.
