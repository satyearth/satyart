# SatyArt User Guide

SatyArt beautifies charts you have already created.

## Install

```bash
pip install satyart
```

Install the plotting library you use separately. SatyArt itself has no mandatory plotting dependencies. To install all 16 supported ecosystems together, use `pip install "satyart[all]"`. Individual backend extras are listed in the compatibility guide.

```python
import satyart
```

Always import `satyart` directly without an alias.

## Quick start

```python
import matplotlib.pyplot as plt
import satyart

plt.bar(["Jan", "Feb", "Mar"], [120, 180, 150])
satyart.beautify()
plt.show()
```

Run beautify before the figure closes. In notebooks, `plt.show()` can close or detach the figure depending on backend configuration; keep the figure open while styling.

## Six primary forms

```python
satyart.beautify()
satyart.beautify(style="normal")
satyart.beautify(style="premium")
satyart.beautify(target=fig)
satyart.beautify(target=fig, style="normal")
satyart.beautify(target=fig, style="premium")
```

Positional target and style arguments are supported:

```python
satyart.beautify(fig)
satyart.beautify(fig, "premium")
```

## Styles

- `normal`: Botanical Terracotta, the default.
- `premium`: Premium Editorial.

Both are free. Repeated calls and switching styles are safe.

## Visualization ecosystems

Use an explicit target for non-Matplotlib libraries:

```python
styled = satyart.beautify(chart, style="premium")
```

For declarative libraries, keep the returned value:

- Altair and Polars plotting
- Plotnine
- HoloViews and hvPlot

Imperative libraries mutate and return their target:

- Matplotlib, Seaborn, Pandas, GeoPandas, NetworkX, Yellowbrick, Missingno
- Plotly and Plotly Express
- Bokeh
- PyECharts

## Saving charts

SatyArt does not export files. Use the native save function of your plotting library:

```python
fig.savefig("chart.png", dpi=300)
```

Plotly, Altair, Bokeh, HoloViews, and other interactive libraries provide their own native save or display methods.

## Notebooks

The public Colab notebook is available at:

https://colab.research.google.com/github/satyearth/satyart/blob/main/examples/satyart.ipynb

For separate-cell workflows, keep the figure variable and call beautify before closing or displaying it. SatyArt does not change IPython or Matplotlib figure lifecycle settings.
