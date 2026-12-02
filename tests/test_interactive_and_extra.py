"""Tests for interactive and additional visualization backends across both styles."""

from __future__ import annotations

import altair as alt
import holoviews as hv
import hvplot.pandas  # noqa: F401
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import pytest
from bokeh.layouts import column
from bokeh.models import HoverTool
from bokeh.plotting import figure as bk_figure

import satyart
from satyart.design import NORMAL_TOKENS, PREMIUM_TOKENS, resolve_style_tokens
from satyart.exceptions import EmptyChartError


def test_plotly_charts_both_styles_switching_and_interactivity() -> None:
    df = pd.DataFrame(
        {
            "Month": ["Jan", "Feb", "Mar", "Apr"],
            "A": [40, 65, 52, 88],
            "B": [25, 42, 36, 55],
        }
    )

    fig = px.bar(df, x="Month", y="A", title="Plotly Bar", hover_data=["B"])
    orig_y = list(fig.data[0].y)

    assert satyart.beautify(fig, style="normal") is fig
    assert satyart.beautify(fig, style="normal") is fig  # idempotent
    assert list(fig.data[0].y) == orig_y
    assert fig.layout.paper_bgcolor == NORMAL_TOKENS.figure_bg
    assert fig.layout.plot_bgcolor == NORMAL_TOKENS.surface
    assert list(fig.layout.colorway) == list(NORMAL_TOKENS.series_palette)
    assert fig.data[0].marker.cornerradius == NORMAL_TOKENS.bar_corner_radius_px
    assert fig.data[0].hovertemplate is not None

    # Switch normal -> premium and back
    assert satyart.beautify(fig, style="premium") is fig
    assert fig.layout.paper_bgcolor == PREMIUM_TOKENS.figure_bg
    assert fig.layout.plot_bgcolor == PREMIUM_TOKENS.surface
    assert list(fig.layout.colorway) == list(PREMIUM_TOKENS.series_palette)
    assert fig.data[0].marker.cornerradius == PREMIUM_TOKENS.bar_corner_radius_px
    assert fig.data[0].marker.color == PREMIUM_TOKENS.primary

    assert satyart.beautify(fig, style="normal") is fig
    assert fig.data[0].marker.color == NORMAL_TOKENS.primary

    # Horizontal bar suppresses y-gridlines and enables dotted x-gridlines
    hfig = px.bar(df, y="Month", x="A", orientation="h")
    satyart.beautify(hfig, style="normal")
    assert hfig.layout.yaxis.showgrid is False
    assert hfig.layout.xaxis.showgrid is True
    assert hfig.layout.xaxis.griddash == "dot"

    # Line + Area + Donut + Heatmap + Polar + Candlestick
    for style in ("normal", "premium"):
        tokens = resolve_style_tokens(style)
        lfig = go.Figure()
        lfig.add_trace(go.Scatter(x=df["Month"], y=df["A"], mode="lines", fill="tozeroy", name="A"))
        lfig.add_trace(go.Scatter(x=df["Month"], y=df["B"], mode="lines+markers", name="B"))
        satyart.beautify(lfig, style=style)
        assert lfig.data[0].line.color == tokens.primary
        assert lfig.data[1].line.color == tokens.secondary

        dfig = go.Figure(data=[go.Pie(labels=["A", "B", "C"], values=[42, 29, 29], hole=0.66)])
        satyart.beautify(dfig, style=style)
        assert list(dfig.data[0].marker.colors)[:3] == [tokens.primary, tokens.secondary, tokens.tertiary]

        hmfig = go.Figure(data=[go.Heatmap(z=[[1, 2], [3, 4]])])
        satyart.beautify(hmfig, style=style)
        assert hmfig.data[0].colorscale[-1][1] == tokens.heatmap_stops[-1]

    polfig = go.Figure(data=[go.Scatterpolar(r=[1, 2, 3], theta=["A", "B", "C"], fill="toself")])
    satyart.beautify(polfig, style="premium")
    assert polfig.layout.polar.bgcolor == PREMIUM_TOKENS.surface

    cfig = go.Figure(
        data=[go.Candlestick(x=["D1", "D2"], open=[10, 12], high=[15, 14], low=[9, 11], close=[13, 11])]
    )
    satyart.beautify(cfig)
    assert list(cfig.data[0].close) == [13, 11]

    with pytest.raises(EmptyChartError):
        satyart.beautify(go.Figure())


def test_altair_charts_both_styles_and_switching() -> None:
    df = pd.DataFrame(
        {
            "Month": ["Jan", "Feb", "Mar", "Apr"],
            "Value": [40, 65, 52, 88],
            "Group": ["A", "A", "B", "B"],
        }
    )

    chart = (
        alt.Chart(df)
        .mark_bar()
        .encode(x="Month:N", y="Value:Q", color="Group:N", tooltip=["Month", "Value"])
        .properties(title="Altair Interactive")
        .interactive()
    )
    styled_n = satyart.beautify(chart, style="normal")
    assert satyart.beautify(styled_n, style="normal") is styled_n
    spec_n = styled_n.to_dict()
    assert spec_n["config"]["background"] == NORMAL_TOKENS.figure_bg
    assert spec_n["config"]["view"]["fill"] == NORMAL_TOKENS.surface
    assert spec_n["config"]["range"]["category"] == list(NORMAL_TOKENS.series_palette)
    assert spec_n["config"]["range"]["heatmap"] == list(NORMAL_TOKENS.heatmap_stops)
    assert spec_n["config"]["axisY"]["grid"] is True
    assert "params" in spec_n
    assert spec_n["encoding"]["tooltip"]

    # Switch normal -> premium and back
    styled_p = satyart.beautify(styled_n, style="premium")
    spec_p = styled_p.to_dict()
    assert spec_p["config"]["background"] == PREMIUM_TOKENS.figure_bg
    assert spec_p["config"]["view"]["fill"] == PREMIUM_TOKENS.surface
    assert spec_p["config"]["range"]["category"] == list(PREMIUM_TOKENS.series_palette)

    styled_n2 = satyart.beautify(styled_p, style="normal")
    assert styled_n2.to_dict()["config"]["background"] == NORMAL_TOKENS.figure_bg

    hchart = alt.Chart(df).mark_bar().encode(x="Value:Q", y="Month:N")
    hspec = satyart.beautify(hchart).to_dict()
    assert hspec["config"]["axisY"]["grid"] is False


def test_bokeh_figure_layout_switching_and_hover_preservation() -> None:
    hover = HoverTool(tooltips=[("Month", "@x"), ("Val", "@top")])
    p1 = bk_figure(x_range=["Jan", "Feb", "Mar"], title="Bokeh Bar", tools=["pan", hover])
    r = p1.vbar(x=["Jan", "Feb", "Mar"], top=[40, 65, 52], width=0.5)

    p2 = bk_figure(title="Bokeh Line")
    l = p2.line(x=[1, 2, 3], y=[10, 20, 15])

    layout = column(p1, p2)
    assert satyart.beautify(layout, style="normal") is layout
    assert satyart.beautify(layout, style="normal") is layout

    assert p1.background_fill_color == NORMAL_TOKENS.surface
    assert p1.border_fill_color == NORMAL_TOKENS.figure_bg
    assert r.glyph.fill_color == NORMAL_TOKENS.primary
    assert r.glyph.border_radius == (4, 4, 0, 0)
    assert l.glyph.line_color == NORMAL_TOKENS.primary

    # Switch normal -> premium -> normal
    assert satyart.beautify(layout, style="premium") is layout
    assert p1.background_fill_color == PREMIUM_TOKENS.surface
    assert p1.border_fill_color == PREMIUM_TOKENS.figure_bg
    assert r.glyph.fill_color == PREMIUM_TOKENS.primary
    assert r.glyph.border_radius == (2, 2, 0, 0)
    assert l.glyph.line_color == PREMIUM_TOKENS.primary

    assert satyart.beautify(layout, style="normal") is layout
    assert r.glyph.fill_color == NORMAL_TOKENS.primary
    assert any(isinstance(t, HoverTool) for t in p1.tools)
    assert list(r.data_source.data["top"]) == [40, 65, 52]


def test_pyecharts_duck_typed_contract_both_styles() -> None:
    FakeBar = type("Bar", (), {})
    FakeBar.__module__ = "pyecharts.charts.basic_charts.bar"
    chart = FakeBar()
    chart.options = {
        "title": [{"text": "Sales"}],
        "legend": [{"data": ["A"]}],
        "xAxis": [{"type": "category", "data": ["Jan", "Feb"]}],
        "yAxis": [{"type": "value"}],
        "series": [{"type": "bar", "name": "A", "data": [10, 20]}],
    }

    assert satyart.beautify(chart, style="normal") is chart
    assert chart.options["backgroundColor"] == NORMAL_TOKENS.surface
    assert chart.options["color"] == list(NORMAL_TOKENS.series_palette)
    assert chart.options["series"][0]["itemStyle"]["borderRadius"] == [3.5, 3.5, 0, 0]

    assert satyart.beautify(chart, style="premium") is chart
    assert chart.options["backgroundColor"] == PREMIUM_TOKENS.surface
    assert chart.options["color"] == list(PREMIUM_TOKENS.series_palette)
    assert chart.options["series"][0]["itemStyle"]["borderRadius"] == [1.5, 1.5, 0, 0]


def test_holoviews_and_hvplot_both_styles() -> None:
    hv.extension("bokeh")
    curve = hv.Curve([(1, 10), (2, 20), (3, 15)], label="Series")
    for style in ("normal", "premium"):
        tokens = resolve_style_tokens(style)
        styled = satyart.beautify(curve, style=style)
        assert satyart.beautify(styled, style=style) is styled
        bokeh_plot = hv.render(styled, backend="bokeh")
        assert bokeh_plot.background_fill_color == tokens.surface

    df = pd.DataFrame({"cat": ["A", "B", "C"], "val": [20, 50, 35]})
    hvp = df.hvplot.bar(x="cat", y="val", title="hvPlot Test")
    styled_hvp = satyart.beautify(hvp, style="premium")
    rendered_hvp = hv.render(styled_hvp, backend="bokeh")
    assert rendered_hvp.background_fill_color == PREMIUM_TOKENS.surface


def test_plotnine_duck_typed_contract_both_styles() -> None:
    import sys
    import types

    fake_p9 = types.ModuleType("plotnine")
    fake_p9.theme = lambda **kw: ("theme", kw)
    fake_p9.element_rect = lambda **kw: ("rect", kw)
    fake_p9.element_blank = lambda: ("blank",)
    fake_p9.element_line = lambda **kw: ("line", kw)
    fake_p9.element_text = lambda **kw: ("text", kw)

    class FakeGGPlot:
        theme = None

        def __add__(self, other):
            new_obj = FakeGGPlot()
            new_obj.applied = other
            return new_obj

    FakeGGPlot.__module__ = "plotnine.ggplot"
    old = sys.modules.get("plotnine")
    sys.modules["plotnine"] = fake_p9
    try:
        gg = FakeGGPlot()
        out_n = satyart.beautify(gg, style="normal")
        assert out_n.applied[0] == "theme"
        assert out_n.applied[1]["plot_background"] == (
            "rect",
            {"fill": NORMAL_TOKENS.figure_bg, "color": "none"},
        )
        out_p = satyart.beautify(gg, style="premium")
        assert out_p.applied[1]["plot_background"] == (
            "rect",
            {"fill": PREMIUM_TOKENS.figure_bg, "color": "none"},
        )
    finally:
        if old is None:
            sys.modules.pop("plotnine", None)
        else:
            sys.modules["plotnine"] = old
