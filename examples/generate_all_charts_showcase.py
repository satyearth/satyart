"""Generate real before-and-after outputs across all supported chart categories."""

from __future__ import annotations

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats
from scipy.cluster.hierarchy import dendrogram, linkage
import satyart

OUT_DIR = Path(__file__).resolve().parent / "output"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _render_statistical_grid(beautify: bool) -> plt.Figure:
    rng = np.random.default_rng(42)
    fig, axes = plt.subplots(3, 3, figsize=(14.76, 11.64), dpi=120)
    d1 = rng.normal(50, 12, size=180)
    d2 = rng.normal(64, 10, size=180)
    df = pd.DataFrame(
        {
            "group": ["A"] * 90 + ["B"] * 90,
            "score": np.concatenate([d1[:90], d2[:90]]),
            "cat": (["X", "Y", "Z"] * 60),
        }
    )

    # 1. Histogram
    ax = axes[0, 0]
    ax.hist(d1, bins=16)
    ax.set_title("Histogram")

    # 2. Box Plot
    ax = axes[0, 1]
    ax.boxplot([d1[:60], d2[:60], rng.normal(58, 8, size=60)], tick_labels=["G1", "G2", "G3"])
    ax.set_title("Box plot")

    # 3. Violin Plot
    ax = axes[0, 2]
    ax.violinplot([d1[:80], d2[:80], rng.normal(55, 9, size=80)])
    ax.set_xticks([1, 2, 3])
    ax.set_xticklabels(["G1", "G2", "G3"])
    ax.set_title("Violin plot")

    # 4. KDE Plot
    ax = axes[1, 0]
    sns.kdeplot(data=df, x="score", hue="group", fill=True, ax=ax)
    ax.set_title("KDE plot")

    # 5. ECDF Plot
    ax = axes[1, 1]
    sns.ecdfplot(data=df, x="score", hue="group", ax=ax)
    ax.set_title("ECDF plot")

    # 6. Q-Q Plot
    ax = axes[1, 2]
    stats.probplot(d1, dist="norm", plot=ax)
    ax.set_title("Q-Q plot")

    # 7. Strip Plot
    ax = axes[2, 0]
    sns.stripplot(data=df.iloc[:90], x="cat", y="score", ax=ax)
    ax.set_title("Strip plot")

    # 8. Error Bar
    ax = axes[2, 1]
    ex = ["Q1", "Q2", "Q3", "Q4"]
    ey = [32, 48, 44, 61]
    ax.errorbar(ex, ey, yerr=[4, 6, 5, 4], marker="o", capsize=4)
    ax.set_ylim(0, 80)
    ax.set_title("Error bar")

    # 9. Rug + Density
    ax = axes[2, 2]
    sns.kdeplot(x=d1, ax=ax)
    sns.rugplot(x=d1, ax=ax, height=0.08)
    ax.set_title("Rug plot")

    if beautify:
        satyart.beautify(fig)
    fig.tight_layout(pad=2.0)
    return fig


def _render_relationship_matrix_grid(beautify: bool) -> plt.Figure:
    rng = np.random.default_rng(7)
    fig, axes = plt.subplots(3, 3, figsize=(14.76, 11.64), dpi=120)

    # 1. Bubble Chart
    ax = axes[0, 0]
    bx = rng.uniform(10, 90, 22)
    by = bx * 0.8 + rng.normal(0, 8, 22)
    bsizes = rng.uniform(40, 320, 22)
    ax.scatter(bx, by, s=bsizes, alpha=0.65)
    ax.set_title("Bubble chart")

    # 2. Regression Plot
    ax = axes[0, 1]
    rx = np.linspace(1, 20, 35)
    ry = 2.4 * rx + rng.normal(0, 5, 35)
    sns.regplot(x=rx, y=ry, ax=ax)
    ax.set_title("Regression plot")

    # 3. Hexbin Plot
    ax = axes[0, 2]
    hx = rng.normal(size=1200)
    hy = hx * 0.6 + rng.normal(scale=0.8, size=1200)
    ax.hexbin(hx, hy, gridsize=16)
    ax.set_title("Hexbin plot")

    # 4. Correlation Matrix
    ax = axes[1, 0]
    corr_df = pd.DataFrame(rng.normal(size=(40, 4)), columns=["A", "B", "C", "D"]).corr()
    sns.heatmap(corr_df, annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=ax)
    ax.set_title("Correlation matrix")

    # 5. Confusion Matrix
    ax = axes[1, 1]
    cm = np.array([[42, 4, 2], [3, 38, 5], [1, 4, 45]])
    sns.heatmap(cm, annot=True, fmt="d", ax=ax)
    ax.set_title("Confusion matrix")

    # 6. Stem / Lollipop
    ax = axes[1, 2]
    lx = np.arange(1, 7)
    ly = [28, 52, 41, 74, 63, 86]
    ax.stem(lx, ly)
    ax.set_ylim(0, 100)
    ax.set_title("Stem / Lollipop")

    # 7. Step Chart
    ax = axes[2, 0]
    ax.step(["Jan", "Feb", "Mar", "Apr", "May"], [20, 45, 38, 72, 65], where="mid")
    ax.set_ylim(0, 90)
    ax.set_title("Step chart")

    # 8. Stacked Area
    ax = axes[2, 1]
    sx = np.arange(6)
    ax.stackplot(sx, [15, 22, 18, 28, 25, 32], [12, 18, 20, 24, 22, 26], [8, 10, 14, 16, 18, 20], labels=["A", "B", "C"])
    ax.legend(loc="upper left")
    ax.set_title("Stacked area")

    # 9. Pie Chart
    ax = axes[2, 2]
    ax.pie([45, 30, 15, 10], labels=["North", "South", "East", "West"])
    ax.set_title("Pie chart")

    if beautify:
        satyart.beautify(fig)
    fig.tight_layout(pad=2.0)
    return fig


def _render_advanced_combined_grid(beautify: bool) -> plt.Figure:
    rng = np.random.default_rng(11)
    fig = plt.figure(figsize=(14.76, 11.64), dpi=120)

    # 1. Filled Contour
    ax1 = fig.add_subplot(3, 3, 1)
    xx, yy = np.meshgrid(np.linspace(-2, 2, 30), np.linspace(-2, 2, 30))
    ax1.contourf(xx, yy, np.exp(-(xx**2 + yy**2)))
    ax1.set_title("Filled contour")

    # 2. Polar / Radar
    ax2 = fig.add_subplot(3, 3, 2, projection="polar")
    theta = np.linspace(0, 2 * np.pi, 6, endpoint=False)
    vals = [4, 5, 3, 5, 4, 4]
    ax2.plot(np.append(theta, theta[0]), np.append(vals, vals[0]))
    ax2.fill(theta, vals)
    ax2.set_title("Radar / Polar")

    # 3. 3D Scatter
    ax3 = fig.add_subplot(3, 3, 3, projection="3d")
    ax3.scatter(rng.normal(size=40), rng.normal(size=40), rng.normal(size=40))
    ax3.set_title("3D scatter")

    # 4. Stream Plot
    ax4 = fig.add_subplot(3, 3, 4)
    sx, sy = np.meshgrid(np.linspace(-2, 2, 16), np.linspace(-2, 2, 16))
    ax4.streamplot(sx, sy, -sy, sx)
    ax4.set_title("Stream plot")

    # 5. Network Graph
    ax5 = fig.add_subplot(3, 3, 5)
    G = nx.karate_club_graph()
    nx.draw(G, pos=nx.spring_layout(G, seed=5), ax=ax5, node_size=120)
    ax5.set_title("Network graph")

    # 6. Dual-Axis (Pareto-style)
    ax6 = fig.add_subplot(3, 3, 6)
    cats = ["A", "B", "C", "D"]
    counts = [50, 30, 15, 5]
    cum = np.cumsum(counts)
    ax6.bar(cats, counts, width=0.52)
    ax6_t = ax6.twinx()
    ax6_t.plot(cats, cum)
    ax6.set_title("Dual-axis Pareto")

    # 7. Dendrogram
    ax7 = fig.add_subplot(3, 3, 7)
    Z = linkage(rng.normal(size=(10, 3)), "ward")
    dendrogram(Z, ax=ax7, no_labels=True)
    ax7.set_title("Dendrogram")

    # 8. Gantt (broken_barh)
    ax8 = fig.add_subplot(3, 3, 8)
    ax8.broken_barh([(1, 4), (7, 3)], (10, 6))
    ax8.broken_barh([(3, 5)], (20, 6))
    ax8.set_yticks([13, 23])
    ax8.set_yticklabels(["Task A", "Task B"])
    ax8.set_title("Gantt")

    # 9. 3D Wireframe
    ax9 = fig.add_subplot(3, 3, 9, projection="3d")
    ax9.plot_wireframe(xx[::3, ::3], yy[::3, ::3], np.sin(xx[::3, ::3]) * np.cos(yy[::3, ::3]))
    ax9.set_title("3D wireframe")

    if beautify:
        satyart.beautify(fig)
    fig.tight_layout(pad=2.0)
    return fig


if __name__ == "__main__":
    for name, fn in (
        ("statistical", _render_statistical_grid),
        ("relationship_matrix", _render_relationship_matrix_grid),
        ("advanced_combined", _render_advanced_combined_grid),
    ):
        f_before = fn(beautify=False)
        f_before.savefig(OUT_DIR / f"{name}_before.png", dpi=120)
        plt.close(f_before)

        f_after = fn(beautify=True)
        f_after.savefig(OUT_DIR / f"{name}_after.png", dpi=120)
        plt.close(f_after)
    print("Generated all extended before/after galleries in", OUT_DIR)
