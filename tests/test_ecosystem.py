"""Tests for Matplotlib ecosystem libraries (Seaborn, Pandas, NetworkX, optional adapters)."""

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
from satyart.design import TOKENS
from satyart.design.palette import rgba_to_hex


@pytest.fixture(autouse=True)
def _cleanup_figures():
    yield
    plt.close("all")


def test_seaborn_plots_and_grids() -> None:
    df = pd.DataFrame(
        {
            "category": ["A", "B", "C", "A", "B", "C"] * 4,
            "group": ["G1", "G1", "G1", "G2", "G2", "G2"] * 4,
            "x": np.linspace(1, 24, 24),
            "y": np.linspace(2, 48, 24) + np.sin(np.arange(24)) * 3,
        }
    )

    # Barplot, Boxplot, Violinplot, KDE, ECDF, Histplot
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
        assert satyart.beautify(fig) is fig
        assert rgba_to_hex(fig.patch.get_facecolor()) == TOKENS.surface

    # Heatmap with annotations
    fig, ax = plt.subplots()
    corr = df[["x", "y"]].corr()
    sns.heatmap(corr, annot=True, ax=ax)
    satyart.beautify(fig)
    assert len(ax.texts) == 4

    # FacetGrid, PairGrid, JointGrid
    fg = sns.FacetGrid(df, col="group")
    fg.map_dataframe(sns.scatterplot, x="x", y="y")
    assert satyart.beautify(fg) is fg

    pg = sns.pairplot(df[["x", "y", "group"]], hue="group")
    assert satyart.beautify(pg) is pg

    jg = sns.jointplot(data=df, x="x", y="y")
    assert satyart.beautify(jg) is jg

    cg = sns.clustermap(df[["x", "y"]].corr())
    assert satyart.beautify(cg) is cg

    # Verify hue-to-legend color mapping integrity on reverse-drawn Seaborn ECDF
    df_ecdf = pd.DataFrame(
        {
            "group": ["A"] * 25 + ["B"] * 25,
            "score": np.concatenate([np.linspace(5, 15, 25), np.linspace(85, 95, 25)]),
        }
    )
    fig_ecdf, ax_ecdf = plt.subplots()
    sns.ecdfplot(data=df_ecdf, x="score", hue="group", ax=ax_ecdf)
    satyart.beautify(fig_ecdf)
    leg = ax_ecdf.get_legend()
    leg_map = {t.get_text(): h.get_color() for t, h in zip(leg.get_texts(), leg.legend_handles)}
    assert leg_map == {"A": TOKENS.purple, "B": TOKENS.teal}
    for line in ax_ecdf.lines:
        xs = line.get_xdata()[np.isfinite(line.get_xdata())]
        if xs.mean() < 50:
            assert line.get_color() == TOKENS.purple
        else:
            assert line.get_color() == TOKENS.teal


def test_pandas_plotting_single_and_subplots() -> None:
    df = pd.DataFrame(
        {"Sales": [20, 35, 50, 42], "Profit": [8, 15, 22, 18]},
        index=["Q1", "Q2", "Q3", "Q4"],
    )

    ax = df.plot(kind="bar", title="Quarterly Performance")
    assert satyart.beautify(ax) is ax
    assert rgba_to_hex(ax.containers[0].patches[0].get_facecolor()) == TOKENS.purple
    assert rgba_to_hex(ax.containers[1].patches[0].get_facecolor()) == TOKENS.teal

    axes = df.plot(subplots=True)
    assert satyart.beautify(axes) is axes
    assert all(rgba_to_hex(a.get_facecolor()) == TOKENS.surface for a in axes)

    ax_area = df.plot.area()
    assert satyart.beautify(ax_area) is ax_area


def test_networkx_graph_beautification() -> None:
    _fig, ax = plt.subplots()
    G = nx.balanced_tree(2, 3)
    pos = nx.spring_layout(G, seed=7)
    nx.draw(G, pos=pos, ax=ax, with_labels=True)
    assert satyart.beautify(ax) is ax
    assert not ax.axison
    # Node scatter faces should adopt SatyArt purple
    node_coll = next(c for c in ax.collections if hasattr(c, "get_offsets"))
    assert rgba_to_hex(node_coll.get_facecolor()[0]) == TOKENS.purple


def test_duck_typed_yellowbrick_visualizer_contract() -> None:
    # Contract test verifying Yellowbrick MRO + .fig handling without requiring yellowbrick installed
    fig, ax = plt.subplots()
    ax.bar(["Class 0", "Class 1"], [0.85, 0.91])

    FakeViz = type("FakeVisualizer", (), {})
    FakeViz.__module__ = "yellowbrick.classifier.classification_report"
    viz = FakeViz()
    viz.fig = fig
    viz.ax = ax

    assert satyart.beautify(viz) is viz
    assert rgba_to_hex(ax.patches[0].get_facecolor()) == TOKENS.purple
