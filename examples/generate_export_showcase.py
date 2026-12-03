"""Generate representative static, vector, transparent, and interactive exports via ``satyart.export()``.

Produces outputs under:
- examples/output/exports/normal/
- examples/output/exports/premium/
- examples/output/exports/interactive/
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import altair as alt
import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from bokeh.plotting import figure as bk_figure
from pyecharts.charts import Bar as PyeBar
from pyecharts import options as opts
from shapely.geometry import Polygon

import satyart
from examples.generate_reference_gallery import _plot_nine_charts
from examples.generate_all_charts_showcase import (
    _render_statistical_grid,
    _render_advanced_combined_grid,
)

EXPORT_ROOT = Path(__file__).resolve().parent / "output" / "exports"


def _export_style_suite(style: str) -> list[Path]:
    out_dir = EXPORT_ROOT / style
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    # 1. Master 9 Charts Grid (Bar, H-Bar, Line, Area, Donut, Scatter, Heatmap, Grouped, Stacked)
    fig_m9 = _plot_nine_charts(style=style)
    written.append(satyart.export(out_dir / f"master9_{style}.png", fig=fig_m9, dpi=140))
    plt.close(fig_m9)

    # 2. Statistical Charts Grid
    fig_stat = _render_statistical_grid(style=style)
    written.append(satyart.export(out_dir / f"statistical_{style}.png", fig=fig_stat, dpi=140))
    plt.close(fig_stat)

    # 3. Advanced Charts Grid (Contour, Polar, 3D, Stream, Network, Pareto, Dendrogram, Gantt) -> PDF vector
    fig_adv = _render_advanced_combined_grid(style=style)
    written.append(satyart.export(out_dir / f"advanced_subplots_{style}.pdf", fig=fig_adv))
    plt.close(fig_adv)

    # 4. Crisp Vertical Bar -> True Vector SVG
    fig_v, ax_v = plt.subplots(figsize=(5.8, 4.0))
    ax_v.bar(["Jan", "Feb", "Mar", "Apr", "May", "Jun"], [42, 68, 54, 89, 73, 96], width=0.46)
    ax_v.set_title("Monthly Active Accounts")
    ax_v.set_ylim(0, 108)
    satyart.beautify(fig_v, style=style)
    written.append(satyart.export(out_dir / f"vertical_bar_{style}.svg", fig=fig_v))
    plt.close(fig_v)

    # 5. Transparent Background Donut PNG
    fig_d, ax_d = plt.subplots(figsize=(5.0, 4.2))
    ax_d.pie([42, 29, 29], labels=None, startangle=90, counterclock=False, wedgeprops={"width": 0.32})
    ax_d.text(0, 0, "100%", ha="center", va="center", fontsize=16, fontweight="bold")
    ax_d.set_title("Revenue Mix")
    ax_d.legend(["A · 42%", "B · 29%", "C · 29%"], loc="lower center", bbox_to_anchor=(0.5, -0.18), ncol=3)
    satyart.beautify(fig_d, style=style)
    written.append(satyart.export(out_dir / f"donut_transparent_{style}.png", fig=fig_d, dpi=180, transparent=True))
    plt.close(fig_d)

    # 6. Geographical Choropleth (GeoPandas + Matplotlib)
    polys = [
        Polygon([(0, 0), (1.2, 0), (1.1, 1.0), (0, 1.0)]),
        Polygon([(1.2, 0), (2.4, 0), (2.5, 1.1), (1.1, 1.0)]),
        Polygon([(0, 1.0), (1.1, 1.0), (1.2, 2.0), (0, 2.0)]),
        Polygon([(1.1, 1.0), (2.5, 1.1), (2.3, 2.0), (1.2, 2.0)]),
    ]
    gdf = gpd.GeoDataFrame(
        {"region": ["West", "Central", "North", "East"], "index": [38, 72, 91, 56]},
        geometry=polys,
    )
    ax_geo = gdf.plot(column="index", legend=True, figsize=(5.2, 4.2))
    ax_geo.set_title("Regional Adoption Index")
    ax_geo.set_axis_off()
    satyart.beautify(ax_geo, style=style)
    written.append(satyart.export(out_dir / f"geographical_{style}.png", fig=ax_geo, dpi=160))
    plt.close(ax_geo.figure)

    # 7. Financial Candlestick (Plotly) -> High-res PNG
    fin_fig = go.Figure(
        data=[
            go.Candlestick(
                x=["Mon", "Tue", "Wed", "Thu", "Fri"],
                open=[102, 108, 106, 114, 112],
                high=[110, 113, 115, 119, 121],
                low=[100, 104, 103, 110, 111],
                close=[108, 106, 114, 112, 118],
                name="Equity OHLC",
            )
        ]
    )
    fin_fig.update_layout(title="Financial OHLC Candlestick", xaxis_rangeslider_visible=False)
    satyart.beautify(fin_fig, style=style)
    written.append(satyart.export(out_dir / f"financial_candlestick_{style}.png", fig=fin_fig, dpi=180))

    return written


def _export_interactive_suite() -> list[Path]:
    out_dir = EXPORT_ROOT / "interactive"
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    df = pd.DataFrame(
        {
            "Month": ["Jan", "Feb", "Mar", "Apr", "Jan", "Feb", "Mar", "Apr"],
            "Series": ["A", "A", "A", "A", "B", "B", "B", "B"],
            "Value": [42, 68, 54, 89, 26, 44, 38, 57],
        }
    )

    pfig = px.bar(df, x="Month", y="Value", color="Series", barmode="group", title="Plotly Grouped Bar")
    satyart.beautify(pfig, style="normal")
    written.append(satyart.export(out_dir / "plotly_grouped_normal.html", fig=pfig))

    achart = satyart.beautify(
        alt.Chart(df)
        .mark_area(line=True)
        .encode(x="Month:N", y="Value:Q", color="Series:N", tooltip=["Month", "Series", "Value"])
        .properties(title="Altair Interactive Area", width=460, height=300),
        style="premium",
    )
    written.append(satyart.export(out_dir / "altair_area_premium.html", fig=achart))

    bplot = bk_figure(title="Bokeh Interactive Scatter", width=520, height=340)
    bplot.scatter(x=[10, 25, 42, 58, 76, 91], y=[22, 38, 49, 64, 79, 88], size=10)
    satyart.beautify(bplot, style="normal")
    written.append(satyart.export(out_dir / "bokeh_scatter_normal.html", fig=bplot))

    pye = (
        PyeBar()
        .add_xaxis(["Jan", "Feb", "Mar", "Apr"])
        .add_yaxis("Volume", [42, 68, 54, 89])
        .set_global_opts(title_opts=opts.TitleOpts(title="PyECharts Monthly Volume"))
    )
    satyart.beautify(pye, style="premium")
    written.append(satyart.export(out_dir / "pyecharts_bar_premium.html", fig=pye))

    return written


def generate_all_exports() -> list[Path]:
    paths: list[Path] = []
    for style in ("normal", "premium"):
        paths.extend(_export_style_suite(style))
    paths.extend(_export_interactive_suite())
    return paths


if __name__ == "__main__":
    exported = generate_all_exports()
    print(f"Generated {len(exported)} export showcases under {EXPORT_ROOT}")
    for p in exported:
        print(f"  {p.relative_to(EXPORT_ROOT)} ({p.stat().st_size} bytes)")
