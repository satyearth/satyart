"""Tests for interactive and additional visualization backends."""

from __future__ import annotations

import altair as alt
import holoviews as hv
import hvplot.pandas  # noqa: F401
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import pytest
from bokeh.layouts import column
from bokeh.models import HoverTool
from bokeh.plotting import figure as bk_figure

import satyart
from satyart.design import HEATMAP_PALETTE, SIGNATURE_PALETTE, TOKENS
from satyart.exceptions import EmptyChartError


def test_plotly_charts_data_integrity_and_interactivity() -> None:
    df = pd.DataFrame(
        {
            "Month": ["Jan", "Feb", "Mar", "Apr"],
            "A": [40, 65, 52, 88],
            "B": [25, 42, 36, 55],
        }
    )

    # Bar + rounded corners + hover preserved
    fig = px.bar(df, x="Month", y="A", title="Plotly Bar", hover_data=["B"])
    orig_y = list(fig.data[0].y)
    assert satyart.beautify(fig) is fig
    assert satyart.beautify(fig) is fig  # idempotent
    assert list(fig.data[0].y) == orig_y
    assert fig.layout.paper_bgcolor == TOKENS.surface
    assert fig.layout.plot_bgcolor == TOKENS.surface
    assert list(fig.layout.colorway) == list(SIGNATURE_PALETTE)
    assert fig.data[0].marker.cornerradius == TOKENS.bar_corner_radius_px
    assert fig.data[0].hovertemplate is not None

    # Horizontal bar suppresses y-gridlines
    hfig = px.bar(df, y="Month", x="A", orientation="h")
    satyart.beautify(hfig)
    assert hfig.layout.yaxis.showgrid is False

    # Line + Area + Donut + Scatter + Heatmap
    lfig = go.Figure()
    lfig.add_trace(go.Scatter(x=df["Month"], y=df["A"], mode="lines", fill="tozeroy", name="A"))
    lfig.add_trace(go.Scatter(x=df["Month"], y=df["B"], mode="lines+markers", name="B"))
    satyart.beautify(lfig)
    assert lfig.data[0].line.color == TOKENS.purple
    assert lfig.data[0].fillcolor == "rgba(121, 89, 245, 0.2)"
    assert lfig.data[1].line.color == TOKENS.teal

    dfig = go.Figure(data=[go.Pie(labels=["A", "B", "C"], values=[42, 29, 29], hole=0.66)])
    satyart.beautify(dfig)
    assert list(dfig.data[0].marker.colors)[:3] == [TOKENS.purple, TOKENS.teal, TOKENS.gold]

    hmfig = go.Figure(data=[go.Heatmap(z=[[1, 2], [3, 4]])])
    satyart.beautify(hmfig)
    assert hmfig.data[0].colorscale[-1][1] == TOKENS.purple

    # Polar & Candlestick (financial semantics preserved)
    polfig = go.Figure(data=[go.Scatterpolar(r=[1, 2, 3], theta=["A", "B", "C"], fill="toself")])
    satyart.beautify(polfig)
    assert polfig.layout.polar.bgcolor == TOKENS.surface

    cfig = go.Figure(
        data=[go.Candlestick(x=["D1", "D2"], open=[10, 12], high=[15, 14], low=[9, 11], close=[13, 11])]
    )
    satyart.beautify(cfig)
    assert list(cfig.data[0].close) == [13, 11]

    # Empty Plotly figure raises EmptyChartError
    with pytest.raises(EmptyChartError):
        satyart.beautify(go.Figure())


def test_altair_charts_and_interactive_preservation() -> None:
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
    styled = satyart.beautify(chart)
    assert satyart.beautify(styled) is styled  # idempotent

    spec = styled.to_dict()
    assert spec["config"]["background"] == TOKENS.surface
    assert spec["config"]["range"]["category"] == list(SIGNATURE_PALETTE)
    assert spec["config"]["range"]["heatmap"] == list(HEATMAP_PALETTE)
    assert spec["config"]["axisY"]["grid"] is True
    assert "params" in spec  # .interactive() preserved
    assert spec["encoding"]["tooltip"]

    # Horizontal bar turns off axisY grid
    hchart = alt.Chart(df).mark_bar().encode(x="Value:Q", y="Month:N")
    hspec = satyart.beautify(hchart).to_dict()
    assert hspec["config"]["axisY"]["grid"] is False

    # Compound layered chart
    layered = alt.Chart(df).mark_line().encode(x="Month:N", y="Value:Q") + alt.Chart(df).mark_point().encode(x="Month:N", y="Value:Q")
    lspec = satyart.beautify(layered).to_dict()
    assert lspec["config"]["background"] == TOKENS.surface


def test_bokeh_figure_layout_and_hover_preservation() -> None:
    hover = HoverTool(tooltips=[("Month", "@x"), ("Val", "@top")])
    p1 = bk_figure(x_range=["Jan", "Feb", "Mar"], title="Bokeh Bar", tools=["pan", hover])
    r = p1.vbar(x=["Jan", "Feb", "Mar"], top=[40, 65, 52], width=0.5)

    p2 = bk_figure(title="Bokeh Line")
    l = p2.line(x=[1, 2, 3], y=[10, 20, 15])

    layout = column(p1, p2)
    assert satyart.beautify(layout) is layout
    assert satyart.beautify(layout) is layout  # idempotent

    assert p1.background_fill_color == TOKENS.surface
    assert p1.outline_line_color is None
    assert r.glyph.fill_color == TOKENS.purple
    assert r.glyph.border_radius == TOKENS.bar_corner_radius_px
    assert l.glyph.line_color == TOKENS.purple
    assert l.glyph.line_width == TOKENS.line_width_px
    assert any(isinstance(t, HoverTool) for t in p1.tools)
    assert list(r.data_source.data["top"]) == [40, 65, 52]


def test_pyecharts_duck_typed_contract() -> None:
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

    assert satyart.beautify(chart) is chart
    assert chart.options["backgroundColor"] == TOKENS.surface
    assert chart.options["color"] == list(SIGNATURE_PALETTE)
    assert chart.options["series"][0]["itemStyle"]["borderRadius"] == TOKENS.bar_corner_radius_px
    assert chart.options["yAxis"][0]["splitLine"]["lineStyle"]["color"] == TOKENS.gridline


def test_holoviews_and_hvplot_bokeh_and_mpl() -> None:
    hv.extension("bokeh")
    curve = hv.Curve([(1, 10), (2, 20), (3, 15)], label="Series")
    styled_curve = satyart.beautify(curve)
    assert satyart.beautify(styled_curve) is styled_curve
    bokeh_plot = hv.render(styled_curve, backend="bokeh")
    assert bokeh_plot.background_fill_color == TOKENS.surface

    df = pd.DataFrame({"cat": ["A", "B", "C"], "val": [20, 50, 35]})
    hvp = df.hvplot.bar(x="cat", y="val", title="hvPlot Test")
    styled_hvp = satyart.beautify(hvp)
    rendered_hvp = hv.render(styled_hvp, backend="bokeh")
    assert rendered_hvp.background_fill_color == TOKENS.surface


def test_plotnine_duck_typed_contract() -> None:
    import sys
    import types

    # Provide lightweight fake plotnine module only during this contract test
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
        out = satyart.beautify(gg)
        assert out.applied[0] == "theme"
        assert out.applied[1]["plot_background"] == ("rect", {"fill": TOKENS.surface, "color": "none"})
    finally:
        if old is None:
            sys.modules.pop("plotnine", None)
        else:
            sys.modules["plotnine"] = old
