"""Live integration tests for optional ecosystems across normal and premium styles."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np
import pandas as pd
import plotly.express as px
import pytest

import satyart
from satyart.design import NORMAL_TOKENS, PREMIUM_TOKENS, resolve_style_tokens


@pytest.fixture(autouse=True)
def _cleanup_figures():
    import matplotlib.pyplot as plt

    yield
    plt.close("all")


@pytest.mark.parametrize("style", ["normal", "premium"])
def test_plotly_express_comprehensive(style: str) -> None:
    tokens = resolve_style_tokens(style)
    df = pd.DataFrame(
        {
            "Month": ["Jan", "Feb", "Mar", "Apr", "Jan", "Feb", "Mar", "Apr"],
            "Group": ["A", "A", "A", "A", "B", "B", "B", "B"],
            "Value": [40, 65, 52, 88, 25, 42, 36, 55],
            "Size": [10, 20, 15, 30, 8, 14, 12, 22],
        }
    )

    figs = [
        px.bar(df, x="Month", y="Value", color="Group", barmode="group", title="PX Grouped"),
        px.bar(df, y="Month", x="Value", orientation="h", title="PX Horiz"),
        px.line(df, x="Month", y="Value", color="Group", title="PX Line"),
        px.area(df, x="Month", y="Value", color="Group", title="PX Area"),
        px.scatter(df, x="Value", y="Size", color="Group", size="Size", title="PX Bubble"),
        px.pie(df.iloc[:4], names="Month", values="Value", hole=0.6, title="PX Donut"),
        px.histogram(df, x="Value", title="PX Hist"),
        px.box(df, x="Group", y="Value", title="PX Box"),
        px.violin(df, x="Group", y="Value", title="PX Violin"),
        px.imshow([[1, 2, 3], [4, 5, 6]], title="PX Imshow"),
        px.line_polar(df.iloc[:4], r="Value", theta="Month", line_close=True, title="PX Polar"),
        px.scatter_3d(df, x="Value", y="Size", z="Value", color="Group", title="PX 3D"),
        px.treemap(df.iloc[:4], path=["Month"], values="Value", title="PX Treemap"),
        px.sunburst(df.iloc[:4], path=["Month"], values="Value", title="PX Sunburst"),
        px.funnel(df.iloc[:4], x="Value", y="Month", title="PX Funnel"),
        px.bar(df, x="Month", y="Value", facet_col="Group", title="PX Facet"),
    ]

    for fig in figs:
        out = satyart.beautify(fig, style=style)
        assert out is fig
        assert satyart.beautify(out, style=style) is fig
        assert fig.layout.paper_bgcolor == tokens.figure_bg
        assert fig.layout.plot_bgcolor == tokens.surface
        assert list(fig.layout.colorway) == list(tokens.series_palette)


def test_geopandas_live_both_styles() -> None:
    gpd = pytest.importorskip("geopandas")
    from shapely.geometry import Polygon

    polys = [
        Polygon([(0, 0), (1, 0), (1, 1), (0, 1)]),
        Polygon([(1, 0), (2, 0), (2, 1), (1, 1)]),
        Polygon([(0, 1), (1, 1), (1, 2), (0, 2)]),
    ]
    gdf = gpd.GeoDataFrame({"region": ["R1", "R2", "R3"], "val": [10, 50, 90]}, geometry=polys)
    ax1 = gdf.plot(column="val", legend=True)
    assert satyart.beautify(ax1, style="normal") is ax1
    assert ax1.collections[0].get_cmap().name == "satyart_normal"
    assert ax1.figure.axes[1].collections[0].get_cmap().name == "satyart_normal"
    assert satyart.beautify(ax1, style="premium") is ax1
    assert ax1.collections[0].get_cmap().name == "satyart_premium"
    assert ax1.figure.axes[1].collections[0].get_cmap().name == "satyart_premium"

    ax2 = gdf.plot()
    assert satyart.beautify(ax2, style="premium") is ax2


def test_yellowbrick_live_both_styles() -> None:
    pytest.importorskip("yellowbrick")
    from yellowbrick.features import PCA as YBPCA
    from yellowbrick.features import Rank2D

    rng = np.random.default_rng(42)
    X = rng.normal(size=(40, 4))
    y = rng.integers(0, 2, size=40)

    viz1 = YBPCA(classes=["A", "B"])
    viz1.fit_transform(X, y)
    viz1.finalize()
    assert satyart.beautify(viz1, style="normal") is viz1
    assert satyart.beautify(viz1, style="premium") is viz1

    viz2 = Rank2D(algorithm="pearson")
    viz2.fit_transform(X, y)
    viz2.finalize()
    assert satyart.beautify(viz2, style="premium") is viz2


def test_missingno_live_both_styles() -> None:
    msno = pytest.importorskip("missingno")

    df = pd.DataFrame(
        {
            "A": [1, 2, np.nan, 4, 5],
            "B": [np.nan, 2, 3, np.nan, 5],
            "C": [1, 2, 3, 4, 5],
        }
    )
    for style in ("normal", "premium"):
        for fn in (msno.bar, msno.matrix, msno.heatmap):
            ax = fn(df)
            assert satyart.beautify(ax, style=style) is ax


def test_pyecharts_live_both_styles() -> None:
    pytest.importorskip("pyecharts")
    from pyecharts import options as opts
    from pyecharts.charts import Bar, HeatMap, Line, Pie, Scatter

    bar = (
        Bar()
        .add_xaxis(["Jan", "Feb", "Mar"])
        .add_yaxis("Volume", [40, 65, 52])
        .set_global_opts(title_opts=opts.TitleOpts(title="PyECharts Bar"))
    )
    assert satyart.beautify(bar, style="normal") is bar
    assert NORMAL_TOKENS.primary in bar.render_embed()
    assert satyart.beautify(bar, style="premium") is bar
    assert PREMIUM_TOKENS.primary in bar.render_embed()

    line = Line().add_xaxis(["Jan", "Feb", "Mar"]).add_yaxis("A", [40, 65, 52]).add_yaxis("B", [25, 42, 36])
    assert satyart.beautify(line, style="normal") is line
    assert NORMAL_TOKENS.secondary in line.render_embed()

    pie = Pie().add("", [("A", 42), ("B", 29), ("C", 29)], radius=["45%", "70%"])
    assert satyart.beautify(pie, style="premium") is pie

    scat = Scatter().add_xaxis(["Jan", "Feb", "Mar"]).add_yaxis("A", [10, 20, 30])
    assert satyart.beautify(scat) is scat

    hm = (
        HeatMap()
        .add_xaxis(["Mon", "Tue"])
        .add_yaxis("W1", ["1", "2"], [[0, 0, 5], [1, 1, 2]])
        .set_global_opts(visualmap_opts=opts.VisualMapOpts())
    )
    assert satyart.beautify(hm, style="normal") is hm
    assert satyart.beautify(hm, style="premium") is hm


def test_plotnine_live_both_styles(tmp_path: Path) -> None:
    p9 = pytest.importorskip("plotnine")

    df = pd.DataFrame({"x": ["Jan", "Feb", "Mar"], "y": [40, 65, 52], "g": ["A", "B", "A"]})
    gg1 = p9.ggplot(df, p9.aes(x="x", y="y")) + p9.geom_col() + p9.labs(title="Plotnine Single")
    styled_n = satyart.beautify(gg1, style="normal")
    assert satyart.beautify(styled_n, style="normal") is styled_n
    styled_p = satyart.beautify(styled_n, style="premium")
    assert styled_p is not styled_n

    out_n = tmp_path / "p9_normal.png"
    out_p = tmp_path / "p9_premium.png"
    styled_n.save(out_n, verbose=False)
    styled_p.save(out_p, verbose=False)
    assert out_n.exists() and out_n.stat().st_size > 5_000
    assert out_p.exists() and out_p.stat().st_size > 5_000

    gg2 = p9.ggplot(df, p9.aes(x="x", y="y", fill="g")) + p9.geom_col() + p9.labs(title="Plotnine Grouped")
    styled2 = satyart.beautify(gg2, style="premium")
    out2 = tmp_path / "p9_grouped.png"
    styled2.save(out2, verbose=False)
    assert out2.exists() and out2.stat().st_size > 5_000


def test_polars_plotting_live_both_styles() -> None:
    pl = pytest.importorskip("polars")

    pl_df = pl.DataFrame({"Month": ["Jan", "Feb", "Mar"], "Volume": [40, 65, 52]})
    for style in ("normal", "premium"):
        tokens = resolve_style_tokens(style)
        for chart in (
            pl_df.plot.bar(x="Month", y="Volume"),
            pl_df.plot.line(x="Month", y="Volume"),
            pl_df.plot.scatter(x="Month", y="Volume"),
        ):
            styled = satyart.beautify(chart, style=style)
            assert satyart.beautify(styled, style=style) is styled
            assert styled.to_dict()["config"]["background"] == tokens.figure_bg
            assert styled.to_dict()["config"]["view"]["fill"] == tokens.surface
