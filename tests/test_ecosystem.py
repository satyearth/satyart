"""Tests for Matplotlib ecosystem libraries across both styles."""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
import pytest
import seaborn as sns

import satyart
from satyart.adapters.matplotlib import _legend_handles
from satyart.design import NORMAL_TOKENS, PREMIUM_TOKENS, resolve_style_tokens
from satyart.design.palette import rgba_to_hex


@pytest.fixture(autouse=True)
def _cleanup_figures():
    yield
    plt.close("all")


@pytest.mark.parametrize("style", ["normal", "premium"])
def test_seaborn_plots_and_grids(style: str) -> None:
    tokens = resolve_style_tokens(style)
    df = pd.DataFrame(
        {
            "category": ["A", "B", "C", "A", "B", "C"] * 4,
            "group": ["G1", "G1", "G1", "G2", "G2", "G2"] * 4,
            "x": np.linspace(1, 24, 24),
            "y": np.linspace(2, 48, 24) + np.sin(np.arange(24)) * 3,
        }
    )

    for fn in (
        lambda ax: sns.barplot(data=df, x="category", y="y", ax=ax),
        lambda ax: sns.boxplot(data=df, x="category", y="y", ax=ax),
        lambda ax: sns.violinplot(data=df, x="category", y="y", ax=ax),
        lambda ax: sns.kdeplot(data=df, x="y", hue="group", ax=ax),
        lambda ax: sns.ecdfplot(data=df, x="y", hue="group", ax=ax),
        lambda ax: sns.histplot(data=df, x="y", bins=8, ax=ax),
    ):
        fig, ax = plt.subplots()
        fn(ax)
        assert satyart.beautify(fig, style=style) is fig
        assert rgba_to_hex(fig.patch.get_facecolor()) == tokens.figure_bg
        assert rgba_to_hex(ax.patch.get_facecolor()) == tokens.surface

    fig, ax = plt.subplots()
    rng = np.random.default_rng(7)
    corr = pd.DataFrame(rng.normal(size=(30, 3)), columns=["A", "B", "C"]).corr()
    sns.heatmap(corr, annot=True, cmap="coolwarm", center=0, ax=ax)
    satyart.beautify(fig, style=style)
    assert len(ax.texts) == 9
    assert ax.collections[0].get_cmap().name == f"satyart_{style}_diverging"

    fg = sns.FacetGrid(df, col="group")
    fg.map_dataframe(sns.scatterplot, x="x", y="y")
    assert satyart.beautify(fg, style=style) is fg

    pg = sns.pairplot(df[["x", "y", "group"]], hue="group")
    assert satyart.beautify(pg, style=style) is pg

    jg = sns.jointplot(data=df, x="x", y="y")
    assert satyart.beautify(jg, style=style) is jg

    cg = sns.clustermap(df[["x", "y"]].corr())
    assert satyart.beautify(cg, style=style) is cg

    # Hue-to-legend color correspondence on reverse-drawn ECDF
    df_ecdf = pd.DataFrame(
        {
            "group": ["A"] * 25 + ["B"] * 25,
            "score": np.concatenate([np.linspace(5, 15, 25), np.linspace(85, 95, 25)]),
        }
    )
    fig_ecdf, ax_ecdf = plt.subplots()
    sns.ecdfplot(data=df_ecdf, x="score", hue="group", ax=ax_ecdf)
    satyart.beautify(fig_ecdf, style=style)
    leg = ax_ecdf.get_legend()
    leg_map = {t.get_text(): h.get_color() for t, h in zip(leg.get_texts(), _legend_handles(leg))}
    assert leg_map == {"A": tokens.primary, "B": tokens.secondary}
    for line in ax_ecdf.lines:
        if getattr(line, "_satyart_added", False):
            continue
        xs = line.get_xdata()[np.isfinite(line.get_xdata())]
        if xs.mean() < 50:
            assert line.get_color() == tokens.primary
        else:
            assert line.get_color() == tokens.secondary


def test_pandas_plotting_and_style_switch() -> None:
    df = pd.DataFrame(
        {"Sales": [20, 35, 50, 42], "Profit": [8, 15, 22, 18]},
        index=["Q1", "Q2", "Q3", "Q4"],
    )

    ax = df.plot(kind="bar", title="Quarterly Performance")
    assert satyart.beautify(ax, style="normal") is ax
    assert rgba_to_hex(ax.containers[0].patches[0].get_facecolor()) == NORMAL_TOKENS.primary
    assert rgba_to_hex(ax.containers[1].patches[0].get_facecolor()) == NORMAL_TOKENS.secondary

    satyart.beautify(ax, style="premium")
    assert rgba_to_hex(ax.containers[0].patches[0].get_facecolor()) == PREMIUM_TOKENS.primary
    assert rgba_to_hex(ax.containers[1].patches[0].get_facecolor()) == PREMIUM_TOKENS.secondary

    axes = df.plot(subplots=True)
    assert satyart.beautify(axes, style="premium") is axes
    assert all(rgba_to_hex(a.get_facecolor()) == PREMIUM_TOKENS.surface for a in axes)

    ax_area = df.plot.area()
    assert satyart.beautify(ax_area) is ax_area


def test_networkx_graph_both_styles() -> None:
    for style in ("normal", "premium"):
        tokens = resolve_style_tokens(style)
        _fig, ax = plt.subplots()
        g = nx.balanced_tree(2, 3)
        pos = nx.spring_layout(g, seed=7)
        nx.draw(g, pos=pos, ax=ax, with_labels=True)
        assert satyart.beautify(ax, style=style) is ax
        assert not ax.axison
        node_coll = next(c for c in ax.collections if hasattr(c, "get_offsets"))
        assert rgba_to_hex(node_coll.get_facecolor()[0]) == tokens.primary


def test_duck_typed_yellowbrick_visualizer_contract() -> None:
    fig, ax = plt.subplots()
    ax.bar(["Class 0", "Class 1"], [0.85, 0.91])

    FakeViz = type("FakeVisualizer", (), {})
    FakeViz.__module__ = "yellowbrick.classifier.classification_report"
    viz = FakeViz()
    viz.fig = fig
    viz.ax = ax

    assert satyart.beautify(viz, style="normal") is viz
    assert rgba_to_hex(ax.patches[0].get_facecolor()) == NORMAL_TOKENS.primary
    assert satyart.beautify(viz, style="premium") is viz
    assert rgba_to_hex(ax.patches[0].get_facecolor()) == PREMIUM_TOKENS.primary
