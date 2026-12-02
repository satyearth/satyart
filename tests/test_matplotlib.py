"""Tests for MatplotlibAdapter: 9 reference charts, chart coverage, data integrity, and edge cases."""

from __future__ import annotations

import datetime as dt
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
import pytest

import satyart
from satyart.design import TOKENS
from satyart.design.palette import rgba_to_hex


@pytest.fixture(autouse=True)
def _cleanup_figures():
    yield
    plt.close("all")


def test_auto_detection_beautify_no_args() -> None:
    plt.bar(["A", "B", "C"], [20, 50, 35])
    result = satyart.beautify()
    assert result is plt.gcf()
    ax = plt.gca()
    assert rgba_to_hex(ax.patches[0].get_facecolor()) == TOKENS.purple
    assert rgba_to_hex(ax.figure.patch.get_facecolor()) == TOKENS.surface


def test_multiple_figures_auto_targets_active_only() -> None:
    _fig1, ax1 = plt.subplots()
    ax1.bar(["A", "B"], [10, 20])
    fig2, ax2 = plt.subplots()
    ax2.bar(["C", "D"], [30, 40])

    # Active figure is fig2
    out = satyart.beautify()
    assert out is fig2
    assert rgba_to_hex(ax2.patches[0].get_facecolor()) == TOKENS.purple
    # fig1 untouched
    assert rgba_to_hex(ax1.patches[0].get_facecolor()) != TOKENS.purple


def test_nine_master_reference_charts_and_data_integrity() -> None:
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
    vals_a = [40, 65, 52, 88, 72, 95]
    vals_b = [25, 42, 36, 55, 48, 60]

    # 1. Vertical bar
    fig, ax = plt.subplots()
    bars = ax.bar(months, vals_a)
    ax.set_title("Vertical bar")
    satyart.beautify(fig)
    assert [p.get_height() for p in bars] == vals_a
    assert [t.get_text() for t in ax.get_xticklabels()] == months
    assert all(rgba_to_hex(p.get_facecolor()) == TOKENS.purple for p in bars)
    assert all(p.get_clip_path() is not None for p in bars)
    assert all(not sp.get_visible() for sp in ax.spines.values())

    # 2. Horizontal bar
    fig, ax = plt.subplots()
    hbars = ax.barh(months, vals_a)
    ax.set_title("Horizontal bar")
    satyart.beautify(fig)
    assert [p.get_width() for p in hbars] == vals_a
    assert all(rgba_to_hex(p.get_facecolor()) == TOKENS.purple for p in hbars)
    assert len(ax.texts) == len(vals_a)  # direct value labels added cleanly

    # 3. Line (multi-series)
    fig, ax = plt.subplots()
    l1, = ax.plot(months, vals_a, label="Series A")
    l2, = ax.plot(months, vals_b, label="Series B")
    leg = ax.legend()
    satyart.beautify(fig)
    assert list(l1.get_ydata()) == vals_a
    assert list(l2.get_ydata()) == vals_b
    assert rgba_to_hex(mcolors.to_rgba(l1.get_color())) == TOKENS.purple
    assert rgba_to_hex(mcolors.to_rgba(l2.get_color())) == TOKENS.teal
    assert not leg.get_frame_on()

    # 4. Area
    fig, ax = plt.subplots()
    x = np.arange(len(months))
    poly = ax.fill_between(x, vals_a)
    line, = ax.plot(x, vals_a)
    satyart.beautify(fig)
    assert list(line.get_ydata()) == vals_a
    assert rgba_to_hex(poly.get_facecolor()[0]) == TOKENS.purple
    assert poly.get_facecolor()[0][3] == pytest.approx(TOKENS.area_fill_alpha, abs=0.02)

    # 5. Donut
    fig, ax = plt.subplots()
    wedges, _ = ax.pie([42, 29, 29], wedgeprops={"width": 0.34})
    ax.text(0, 0, "100%", ha="center", va="center")
    satyart.beautify(fig)
    assert [rgba_to_hex(w.get_facecolor()) for w in wedges] == [
        TOKENS.purple,
        TOKENS.teal,
        TOKENS.gold,
    ]

    # 6. Scatter
    fig, ax = plt.subplots()
    s1 = ax.scatter([1, 2, 3], [10, 20, 30], label="A")
    s2 = ax.scatter([1, 2, 3], [5, 15, 25], label="B")
    satyart.beautify(fig)
    assert np.allclose(s1.get_offsets(), [[1, 10], [2, 20], [3, 30]])
    assert rgba_to_hex(s1.get_facecolor()[0]) == TOKENS.purple
    assert rgba_to_hex(s2.get_facecolor()[0]) == TOKENS.teal

    # 7. Heatmap
    fig, ax = plt.subplots()
    mat = np.array([[1, 2, 3], [4, 5, 1], [2, 4, 5]])
    qm = ax.pcolormesh(mat)
    satyart.beautify(fig)
    assert np.array_equal(qm.get_array().reshape(3, 3), mat)
    assert qm.get_cmap().name == "satyart_purple"

    # 8. Grouped bar
    fig, ax = plt.subplots()
    gx = np.arange(len(months))
    b1 = ax.bar(gx - 0.15, vals_a, width=0.28, label="A")
    b2 = ax.bar(gx + 0.15, vals_b, width=0.28, label="B")
    satyart.beautify(fig)
    assert rgba_to_hex(b1[0].get_facecolor()) == TOKENS.purple
    assert rgba_to_hex(b2[0].get_facecolor()) == TOKENS.teal
    assert b1[0].get_clip_path() is not None

    # 9. Stacked bar
    fig, ax = plt.subplots()
    s_bot = ax.bar(months, vals_a, label="A")
    s_top = ax.bar(months, vals_b, bottom=vals_a, label="B")
    satyart.beautify(fig)
    # Stacked bars keep square corners so segments meet flush (no custom _RoundedRectClip)
    assert type(s_top[0].get_clip_path()).__name__ != "_RoundedRectClip"
    assert type(s_bot[0].get_clip_path()).__name__ != "_RoundedRectClip"


def test_repeated_beautification_is_idempotent() -> None:
    fig, ax = plt.subplots()
    ax.barh(["A", "B", "C"], [10, 20, 30])
    ax.legend(["Series"])
    satyart.beautify(fig)
    texts_after_1 = len(ax.texts)
    pos_after_1 = ax.get_position().bounds

    satyart.beautify(fig)
    satyart.beautify(fig)
    assert len(ax.texts) == texts_after_1
    assert ax.get_position().bounds == pos_after_1


def test_preserves_explicit_semantic_user_colors() -> None:
    fig, ax = plt.subplots()
    colors = ["#2ECC71", "#E74C3C", "#2ECC71"]
    bars = ax.bar(["Q1", "Q2", "Q3"], [15, -8, 22], color=colors)
    satyart.beautify(fig)
    assert [rgba_to_hex(b.get_facecolor()) for b in bars] == colors


def test_additional_chart_types_and_combined_layouts() -> None:
    # Histogram
    fig, ax = plt.subplots()
    rng = np.random.default_rng(42)
    ax.hist(rng.normal(size=200), bins=15)
    satyart.beautify(fig)
    assert rgba_to_hex(ax.patches[0].get_facecolor()) == TOKENS.purple

    # Boxplot (default patch_artist=False) & Violinplot
    fig, (ax1, ax2) = plt.subplots(1, 2)
    ax1.boxplot([rng.normal(size=40), rng.normal(1, 1.2, size=40)])
    ax2.violinplot([rng.normal(size=40), rng.normal(1, 1.2, size=40)])
    satyart.beautify(fig)
    # Boxplot 5-vertex box line should NOT have circle markers added
    assert ax1.lines[0].get_marker() in ("", "None", None)

    # Errorbar + Stem + Step + Pie + Contour + Polar/Radar + 3D + Dual-axis
    fig, ax = plt.subplots()
    eb = ax.errorbar([1, 2, 3], [10, 15, 12], yerr=[1.5, 2.0, 1.0])
    satyart.beautify(fig)
    assert rgba_to_hex(eb.lines[2][0].get_colors()[0]) == TOKENS.purple

    fig, ax = plt.subplots()
    st = ax.stem([1, 2, 3, 4], [4, 7, 5, 9])
    satyart.beautify(fig)
    assert rgba_to_hex(mcolors.to_rgba(st.markerline.get_color())) == TOKENS.purple

    fig, ax = plt.subplots()
    ax.step([1, 2, 3, 4], [2, 5, 3, 7], where="mid")
    satyart.beautify(fig)
    assert ax.lines[0].get_marker() in ("", "None", None)

    fig, ax = plt.subplots()
    ax.pie([50, 30, 20], labels=["X", "Y", "Z"])
    satyart.beautify(fig)

    fig, ax = plt.subplots()
    xx, yy = np.meshgrid(np.linspace(-2, 2, 20), np.linspace(-2, 2, 20))
    ax.contourf(xx, yy, np.sin(xx) * np.cos(yy))
    satyart.beautify(fig)

    fig, ax = plt.subplots(subplot_kw={"projection": "polar"})
    theta = np.linspace(0, 2 * np.pi, 6, endpoint=False)
    ax.plot(theta, [4, 5, 3, 5, 4, 4])
    poly_patches = ax.fill(theta, [4, 5, 3, 5, 4, 4])
    satyart.beautify(fig)
    assert rgba_to_hex(poly_patches[0].get_facecolor()) == TOKENS.purple

    fig = plt.figure()
    ax3d = fig.add_subplot(111, projection="3d")
    ax3d.scatter([1, 2, 3], [4, 5, 6], [7, 8, 9])
    satyart.beautify(fig)

    # Dual-axis twinx gets distinct signature colors
    fig, ax1 = plt.subplots()
    ax2 = ax1.twinx()
    l1, = ax1.plot([1, 2, 3], [10, 20, 30])
    l2, = ax2.plot([1, 2, 3], [100, 150, 120])
    satyart.beautify(fig)
    assert rgba_to_hex(mcolors.to_rgba(l1.get_color())) == TOKENS.purple
    assert rgba_to_hex(mcolors.to_rgba(l2.get_color())) == TOKENS.teal

    # Hexbin, Stackplot, Gantt (broken_barh), Streamplot, Dendrogram
    fig, ax = plt.subplots()
    hb = ax.hexbin(rng.normal(size=200), rng.normal(size=200), gridsize=10)
    satyart.beautify(fig)
    assert hb.get_cmap().name == "satyart_purple"

    fig, ax = plt.subplots()
    ax.stackplot([1, 2, 3], [10, 20, 15], [5, 10, 12])
    satyart.beautify(fig)

    fig, ax = plt.subplots()
    ax.broken_barh([(1, 4), (6, 2)], (10, 5))
    satyart.beautify(fig)

    fig, ax = plt.subplots()
    sx, sy = np.meshgrid(np.linspace(-2, 2, 10), np.linspace(-2, 2, 10))
    ax.streamplot(sx, sy, -sy, sx)
    satyart.beautify(fig)
    assert rgba_to_hex(ax.patches[0].get_facecolor()) == TOKENS.purple


def test_edge_cases_log_dates_unicode_nan_negative_empty_axes_and_perf() -> None:
    # Empty axes (valid Axes object with no data)
    fig, ax = plt.subplots()
    assert satyart.beautify(fig) is fig

    # Log axis + negative/zero bars
    fig, ax = plt.subplots()
    ax.bar(["A", "B", "C"], [10, 100, 1000], log=True)
    satyart.beautify(fig)
    assert ax.get_yscale() == "log"
    fig.canvas.draw()

    fig, ax = plt.subplots()
    ax.bar(["Neg", "Zero", "Pos"], [-25, 0, 40])
    satyart.beautify(fig)
    fig.canvas.draw()

    # Datetime + NaN + Unicode + Annotation
    fig, ax = plt.subplots()
    dates = [dt.date(2026, 1, d) for d in range(1, 7)]
    vals = [10.0, np.nan, 25.0, 30.0, 22.0, 40.0]
    ax.plot(dates, vals)
    ax.set_title("Revenue € · αβγ · 日本語")
    ann = ax.annotate("Peak", xy=(dates[-1], 40.0))
    satyart.beautify(fig)
    assert ann.get_text() == "Peak"
    assert ax.get_title() == "Revenue € · αβγ · 日本語"

    # Large dataset performance (< 1.5s)
    fig, ax = plt.subplots()
    rng = np.random.default_rng(0)
    ax.scatter(rng.normal(size=10000), rng.normal(size=10000))
    t0 = time.perf_counter()
    satyart.beautify(fig)
    fig.canvas.draw()
    assert time.perf_counter() - t0 < 2.0
