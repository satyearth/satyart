"""Regression cases for charts edited between styling passes."""

import gc
import weakref

import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.colors import to_hex

import satyart
from satyart.design import NORMAL_TOKENS
from satyart.exceptions import NoActiveChartError


@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")


@pytest.mark.parametrize("inverted", [False, True])
def test_limits_and_autoscale(inverted):
    _, ax = plt.subplots()
    ax.bar(["A", "B"], [8, 10])
    if inverted:
        ax.set_ylim(10, 2)
        ax.set_yscale("log")
    limits = ax.get_ylim()
    autoscale = ax.get_autoscaley_on()
    satyart.beautify(ax, "premium")
    assert ax.get_ylim() == limits
    assert ax.get_autoscaley_on() == autoscale


def test_edited_lines_multiple_figures_and_annotations():
    fig, first = plt.subplots()
    second_fig, second = plt.subplots()
    satyart.beautify([first, second, first])
    assert to_hex(second_fig.get_facecolor()).upper() == NORMAL_TOKENS.figure_bg
    line, = first.plot([1, 2], [3, 4])
    note = first.annotate("review", (1, 3))
    satyart.beautify(fig)
    assert line.get_color() == NORMAL_TOKENS.primary
    assert note in first.texts
    line.set_color("#123456")
    satyart.beautify(fig, "premium")
    assert line.get_color() == "#123456"


def test_closed_reused_figure_number_and_mixed_axes():
    old, ax = plt.subplots()
    number = old.number
    plt.close(old)
    live = plt.figure(number)
    active = live.subplots()
    original = live.get_facecolor()
    with pytest.raises(NoActiveChartError):
        satyart.beautify([active, ax])
    assert live.get_facecolor() == original


def test_scatter_sizes_and_categorical_point_colors():
    _, ax = plt.subplots()
    points = ax.scatter([1, 2], [3, 4], s=12, c=["#1f77b4", "#ff7f0e"])
    for style in ("normal", "premium", "normal"):
        satyart.beautify(ax, style)
        assert list(points.get_sizes()) == [12]
        assert len(set(map(to_hex, points.get_facecolor()))) == 2


def test_heatmap_normalization_and_failure_propagation(monkeypatch):
    import seaborn as sns

    _, ax = plt.subplots()
    sns.heatmap([[-1, 0], [2, 4]], cmap="RdBu", center=0, ax=ax)
    mesh = ax.collections[0]
    norm = mesh.norm
    satyart.beautify(ax)
    assert mesh.norm is norm

    _, ax = plt.subplots()
    ax.imshow([[0, 1], [2, 3]])

    def fail(*args, **kwargs):
        raise RuntimeError("colorbar failed")

    monkeypatch.setattr(ax.figure, "colorbar", fail)
    with pytest.raises(RuntimeError, match="colorbar failed"):
        satyart.beautify(ax)


def test_plotly_edits_arrays_and_custom_fills():
    import plotly.graph_objects as go

    fig = go.Figure(go.Scatter(y=[1, 2], fill="tozeroy", fillcolor="#123456"))
    satyart.beautify(fig)
    fig.add_bar(y=[3, 4])
    satyart.beautify(fig)
    assert fig.data[1].marker.color == NORMAL_TOKENS.secondary
    fig.add_scatter(y=[5, 6], mode="lines+markers", marker_color=np.array([1, 2]))
    satyart.beautify(fig, "premium")
    np.testing.assert_array_equal(fig.data[2].marker.color, [1, 2])
    assert fig.data[0].fillcolor == "#123456"


def test_bokeh_and_pyecharts_edits():
    from bokeh.plotting import figure
    from pyecharts.charts import Bar

    plot = figure()
    plot.line([0, 1], [2, 3])
    satyart.beautify(plot)
    glyph = plot.vbar(x=[1], top=[2]).glyph
    satyart.beautify(plot)
    assert glyph.fill_color in NORMAL_TOKENS.series_palette

    chart = Bar().add_xaxis(["a"]).add_yaxis("a", [1])
    satyart.beautify(chart)
    chart.add_yaxis("b", [2])
    satyart.beautify(chart)
    assert chart.options["series"][-1]["itemStyle"]["borderRadius"]
    chart.set_colors(["red", "green"])
    satyart.beautify(chart, "premium")
    assert chart.options["color"] == ["red", "green"]


def test_altair_user_configuration_survives_edits_and_switches():
    import altair as alt

    chart = (alt.Chart(alt.Data(values=[{"x": 1}])).mark_point().encode(x="x:Q")
             .configure_axis(format=".2f").configure_point(size=123)
             .configure_range(category=["red", "green"]))
    styled = satyart.beautify(chart)
    for style in ("normal", "premium", "normal"):
        styled.width = 200
        styled = satyart.beautify(styled, style)
        cfg = styled.to_dict()["config"]
        assert cfg["axis"]["format"] == ".2f"
        assert cfg["point"]["size"] == 123
        assert cfg["range"]["category"] == ["red", "green"]
        assert cfg["legend"]["orient"] == "bottom"
    assert chart.config.axis.format == ".2f"
    copied = styled.configure_axis(format=".3f")
    switched = satyart.beautify(copied, "premium").to_dict()["config"]
    assert switched["background"] == "#F5F3ED"
    assert switched["axis"]["format"] == ".3f"
    assert switched["point"]["size"] == 123


def test_holoviews_hooks_are_composed_and_original_is_untouched():
    import holoviews as hv

    hv.extension("bokeh")
    calls = []

    def hook(plot, element):
        calls.append(element)

    original = hv.Curve([1, 2]).opts(hooks=[hook], color="#123456")
    styled = original
    for style in ("normal", "normal", "premium"):
        styled = satyart.beautify(styled, style)
        hooks = styled.opts.get().kwargs["hooks"]
        assert hooks[0] is hook and len(hooks) == 2
        assert styled.opts.get().kwargs["color"] == "#123456"
        hv.render(styled)
    assert original.opts.get().kwargs["hooks"] == [hook]
    assert len(calls) == 3


def test_plotnine_edited_layers():
    import pandas as pd
    import plotnine as p9

    original = p9.ggplot(pd.DataFrame({"x": [1], "y": [2]}), p9.aes("x", "y")) + p9.geom_point()
    styled = satyart.beautify(original)
    styled += p9.geom_line()
    styled = satyart.beautify(styled)
    assert styled.layers[-1].geom.aes_params["color"] == NORMAL_TOKENS.primary
    assert len(original.layers) == 1


def test_registry_drops_dead_and_nonweak_objects():
    from satyart.styling import BeautifiedRegistry

    class Item:
        __hash__ = None

    registry = BeautifiedRegistry()
    mutable = []
    registry.add(mutable)
    assert not registry.contains(mutable)
    item = Item()
    registry.add(item)
    registry.add(item, "premium")
    ref = weakref.ref(item)
    del item
    gc.collect()
    assert ref() is None and not registry._styles


def test_edited_area_and_marker_colors():
    from bokeh.plotting import figure

    _, ax = plt.subplots()
    curve, = ax.plot([1, 2], [3, 4], color="red", marker="o", mfc="#123456", ms=3)
    ax.fill_between([1, 2, 3], [3, 4, 2])
    area = ax.fill_between([1, 2, 3], [3, 5, 1])
    satyart.beautify(ax)
    area.set_facecolor("#122334")
    for style in ("normal", "premium"):
        satyart.beautify(ax, style)
        assert curve.get_color() == "red"
        assert curve.get_markerfacecolor() == "#123456"
        assert curve.get_markersize() == 3
        assert to_hex(area.get_facecolor()[0]) == "#122334"

    plot = figure()
    plot.varea(x=[1, 2], y1=[0, 0], y2=[2, 3])
    glyph = plot.varea(x=[1, 2], y1=[0, 0], y2=[4, 5]).glyph
    satyart.beautify(plot)
    glyph.fill_color = "#123456"
    satyart.beautify(plot, "premium")
    assert glyph.fill_color == "#123456"

def test_plotly_custom_colorway_and_callbacks():
    import plotly.graph_objects as go

    fig = go.Figure(go.Bar(y=[2, 3]))
    fig.update_layout(colorway=["#112233", "#445566"], uirevision="stable")
    calls = []
    fig.data[0].on_change(lambda trace, value: calls.append(value), "name")
    for style in ("normal", "premium"):
        satyart.beautify(fig, style)
        assert list(fig.layout.colorway) == ["#112233", "#445566"]
        assert fig.data[0].marker.color is None
        assert fig.layout.uirevision == "stable"
    fig.data[0].name = "changed"
    assert calls == ["changed"]

def test_removed_heatmap_releases_and_replaces_its_generated_colorbar():
    fig, ax = plt.subplots()
    old = ax.imshow([[1, 2], [3, 4]])
    satyart.beautify(fig)
    old.remove()
    new = ax.imshow([[10, 20], [30, 40]])
    satyart.beautify(fig)
    assert len(fig.axes) == 2
    assert new.colorbar.mappable is new
    assert new.colorbar.vmax == 40
    assert old.colorbar is None
    ref = weakref.ref(old)
    del old
    gc.collect()
    assert ref() is None
    new.remove()
    satyart.beautify(fig)
    assert fig.axes == [ax]
