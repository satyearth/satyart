"""Tests for MatplotlibAdapter: both styles, switching, chart coverage, data integrity, edge cases."""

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
from satyart.design import NORMAL_TOKENS, PREMIUM_TOKENS, resolve_style_tokens
from satyart.design.palette import rgba_to_hex


@pytest.fixture(autouse=True)
def _cleanup_figures():
    yield
    plt.close("all")


@pytest.mark.parametrize("style", ["normal", "premium"])
def test_auto_detection_default_and_explicit_styles(style: str) -> None:
    tokens = resolve_style_tokens(style)
    plt.bar(["A", "B", "C"], [20, 50, 35])
    result = satyart.beautify() if style == "normal" else satyart.beautify(style=style)
    assert result is plt.gcf()
    ax = plt.gca()
    assert rgba_to_hex(ax.patches[0].get_facecolor()) == tokens.primary
    assert rgba_to_hex(ax.figure.patch.get_facecolor()) == tokens.figure_bg
    assert rgba_to_hex(ax.patch.get_facecolor()) == tokens.surface


def test_multiple_figures_auto_targets_active_only() -> None:
    _fig1, ax1 = plt.subplots()
    ax1.bar(["A", "B"], [10, 20])
    fig2, ax2 = plt.subplots()
    ax2.bar(["C", "D"], [30, 40])

    out = satyart.beautify()
    assert out is fig2
    assert rgba_to_hex(ax2.patches[0].get_facecolor()) == NORMAL_TOKENS.primary
    # fig1 untouched
    assert rgba_to_hex(ax1.patches[0].get_facecolor()) != NORMAL_TOKENS.primary


@pytest.mark.parametrize("style", ["normal", "premium"])
def test_nine_master_reference_charts_and_data_integrity(style: str) -> None:
    tokens = resolve_style_tokens(style)
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
    vals_a = [42, 68, 54, 89, 73, 96]
    vals_b = [26, 44, 38, 57, 49, 64]

    # 1. Vertical bar
    fig, ax = plt.subplots()
    bars = ax.bar(months, vals_a)
    ax.set_title("Vertical bar")
    satyart.beautify(fig, style=style)
    assert [p.get_height() for p in bars] == vals_a
    assert [t.get_text() for t in ax.get_xticklabels()] == months
    assert all(rgba_to_hex(p.get_facecolor()) == tokens.primary for p in bars)
    assert all(p.get_clip_path() is not None for p in bars)
    assert not ax.spines["bottom"].get_visible()
    assert ax.spines["top"].get_visible() is tokens.top_accent_rule

    # 2. Horizontal bar (bounded 0-100 score)
    fig, ax = plt.subplots()
    hbars = ax.barh(months, vals_a)
    ax.set_title("Channel retention score (0-100)")
    ax.set_xlim(0, 106)
    ax.set_xticks([0, 25, 50, 75, 100])
    satyart.beautify(fig, style=style)
    assert [p.get_width() for p in hbars] == vals_a
    assert all(rgba_to_hex(p.get_facecolor()) == tokens.primary for p in hbars)
    if style == "premium":
        assert len(ax.texts) == len(vals_a)
    else:
        tracks = [p for p in ax.patches if getattr(p, "_satyart_added", False)]
        assert len(tracks) == len(vals_a)

    # 3. Line (multi-series)
    fig, ax = plt.subplots()
    l1, = ax.plot(months, vals_a, label="Series A")
    l2, = ax.plot(months, vals_b, label="Series B")
    leg = ax.legend()
    satyart.beautify(fig, style=style)
    assert list(l1.get_ydata()) == vals_a
    assert list(l2.get_ydata()) == vals_b
    assert rgba_to_hex(mcolors.to_rgba(l1.get_color())) == tokens.primary
    assert rgba_to_hex(mcolors.to_rgba(l2.get_color())) == tokens.secondary
    assert not leg.get_frame_on()

    # 4. Area
    fig, ax = plt.subplots()
    x = np.arange(len(months))
    poly = ax.fill_between(x, vals_a)
    line, = ax.plot(x, vals_a)
    satyart.beautify(fig, style=style)
    assert list(line.get_ydata()) == vals_a
    assert rgba_to_hex(poly.get_facecolor()[0]) == tokens.primary
    assert poly.get_facecolor()[0][3] == pytest.approx(tokens.area_fill_alpha, abs=0.02)

    # 5. Donut
    fig, ax = plt.subplots()
    wedges, _ = ax.pie([42, 29, 29], wedgeprops={"width": 0.34})
    ax.text(0, 0, "100%", ha="center", va="center")
    satyart.beautify(fig, style=style)
    assert [rgba_to_hex(w.get_facecolor()) for w in wedges] == [
        tokens.primary,
        tokens.secondary,
        tokens.tertiary,
    ]

    # 6. Scatter
    fig, ax = plt.subplots()
    s1 = ax.scatter([1, 2, 3], [10, 20, 30], label="A")
    s2 = ax.scatter([1, 2, 3], [5, 15, 25], label="B")
    satyart.beautify(fig, style=style)
    assert np.allclose(s1.get_offsets(), [[1, 10], [2, 20], [3, 30]])
    assert rgba_to_hex(s1.get_facecolor()[0]) == tokens.primary
    assert rgba_to_hex(s2.get_facecolor()[0]) == tokens.secondary

    # 7. Heatmap
    fig, ax = plt.subplots()
    mat = np.array([[1, 2, 3], [4, 5, 1], [2, 4, 5]])
    qm = ax.pcolormesh(mat)
    satyart.beautify(fig, style=style)
    assert np.array_equal(qm.get_array().reshape(3, 3), mat)
    assert qm.get_cmap().name == f"satyart_{style}"

    # 8. Grouped bar
    fig, ax = plt.subplots()
    gx = np.arange(len(months))
    b1 = ax.bar(gx - 0.15, vals_a, width=0.28, label="A")
    b2 = ax.bar(gx + 0.15, vals_b, width=0.28, label="B")
    satyart.beautify(fig, style=style)
    assert rgba_to_hex(b1[0].get_facecolor()) == tokens.primary
    assert rgba_to_hex(b2[0].get_facecolor()) == tokens.secondary
    assert b1[0].get_clip_path() is not None

    # 9. Stacked bar
    fig, ax = plt.subplots()
    s_bot = ax.bar(months, vals_a, label="A")
    s_top = ax.bar(months, vals_b, bottom=vals_a, label="B")
    satyart.beautify(fig, style=style)
    assert type(s_top[0].get_clip_path()).__name__ != "_DirectionalRoundedClip"
    assert type(s_bot[0].get_clip_path()).__name__ != "_DirectionalRoundedClip"


def test_unbounded_horizontal_bar_does_not_fabricate_gauge_tracks() -> None:
    fig, ax = plt.subplots()
    ax.barh(["Region X", "Region Y", "Region Z"], [1250, 3400, 890])
    ax.set_title("Units Sold")
    satyart.beautify(fig, style="normal")
    added_tracks = [p for p in ax.patches if getattr(p, "_satyart_added", False)]
    assert added_tracks == []


def test_bidirectional_style_switching_and_idempotency() -> None:
    fig, ax = plt.subplots()
    bars = ax.barh(["Enterprise", "Mid-Market", "Starter"], [94, 72, 48])
    ax.set_title("Retention Index (0-100)")
    ax.set_xlim(0, 105)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.legend(["Score"])

    # Repeat normal -> strictly idempotent
    satyart.beautify(fig, style="normal")
    normal_tracks_1 = len([p for p in ax.patches if getattr(p, "_satyart_added", False)])
    normal_lines_1 = len([l for l in ax.lines if getattr(l, "_satyart_added", False)])
    satyart.beautify(fig, style="normal")
    assert len([p for p in ax.patches if getattr(p, "_satyart_added", False)]) == normal_tracks_1
    assert len([l for l in ax.lines if getattr(l, "_satyart_added", False)]) == normal_lines_1
    assert rgba_to_hex(bars[0].get_facecolor()) == NORMAL_TOKENS.primary

    # Switch normal -> premium cleanly (no stale normal tracks, no duplicate lines)
    satyart.beautify(fig, style="premium")
    assert rgba_to_hex(bars[0].get_facecolor()) == PREMIUM_TOKENS.primary
    assert rgba_to_hex(fig.patch.get_facecolor()) == PREMIUM_TOKENS.figure_bg
    assert rgba_to_hex(ax.patch.get_facecolor()) == PREMIUM_TOKENS.surface
    assert [p for p in ax.patches if getattr(p, "_satyart_added", False)] == []
    assert len([t for t in ax.texts if getattr(t, "_satyart_added", False)]) == 3
    assert ax.spines["top"].get_visible() is True

    # Repeat premium -> strictly idempotent
    satyart.beautify(fig, style="premium")
    assert len([t for t in ax.texts if getattr(t, "_satyart_added", False)]) == 3

    # Switch premium -> normal cleanly (no stale value texts, no stale top rule)
    satyart.beautify(fig, style="normal")
    assert rgba_to_hex(bars[0].get_facecolor()) == NORMAL_TOKENS.primary
    assert rgba_to_hex(fig.patch.get_facecolor()) == NORMAL_TOKENS.figure_bg
    assert [t for t in ax.texts if getattr(t, "_satyart_added", False)] == []
    assert len([p for p in ax.patches if getattr(p, "_satyart_added", False)]) == 3
    assert ax.spines["top"].get_visible() is False


def test_preserves_explicit_semantic_user_colors_across_style_switches() -> None:
    fig, ax = plt.subplots()
    colors = ["#2ECC71", "#E74C3C", "#2ECC71"]
    bars = ax.bar(["Q1", "Q2", "Q3"], [15, -8, 22], color=colors)
    satyart.beautify(fig, style="normal")
    assert [rgba_to_hex(b.get_facecolor()) for b in bars] == colors
    satyart.beautify(fig, style="premium")
    assert [rgba_to_hex(b.get_facecolor()) for b in bars] == colors


def test_additional_chart_types_and_combined_layouts() -> None:
    rng = np.random.default_rng(42)
    for style in ("normal", "premium"):
        tokens = resolve_style_tokens(style)

        fig, ax = plt.subplots()
        ax.hist(rng.normal(size=200), bins=15)
        satyart.beautify(fig, style=style)
        assert rgba_to_hex(ax.patches[0].get_facecolor()) == tokens.primary

        fig, (ax1, ax2) = plt.subplots(1, 2)
        ax1.boxplot([rng.normal(size=40), rng.normal(1, 1.2, size=40)])
        ax2.violinplot([rng.normal(size=40), rng.normal(1, 1.2, size=40)])
        satyart.beautify(fig, style=style)
        assert ax1.lines[0].get_marker() in ("", "None", None)

        fig, ax = plt.subplots()
        eb = ax.errorbar([1, 2, 3], [10, 15, 12], yerr=[1.5, 2.0, 1.0])
        satyart.beautify(fig, style=style)
        assert rgba_to_hex(eb.lines[2][0].get_colors()[0]) == tokens.primary

        fig, ax = plt.subplots()
        st = ax.stem([1, 2, 3, 4], [4, 7, 5, 9])
        satyart.beautify(fig, style=style)
        assert rgba_to_hex(mcolors.to_rgba(st.markerline.get_color())) == tokens.primary

        fig, ax = plt.subplots()
        hb = ax.hexbin(rng.normal(size=200), rng.normal(size=200), gridsize=10)
        satyart.beautify(fig, style=style)
        assert hb.get_cmap().name == f"satyart_{style}"

        fig, ax1 = plt.subplots()
        ax2 = ax1.twinx()
        l1, = ax1.plot([1, 2, 3], [10, 20, 30])
        l2, = ax2.plot([1, 2, 3], [100, 150, 120])
        satyart.beautify(fig, style=style)
        assert rgba_to_hex(mcolors.to_rgba(l1.get_color())) == tokens.primary
        assert rgba_to_hex(mcolors.to_rgba(l2.get_color())) == tokens.secondary


def test_edge_cases_long_labels_log_dates_nan_negative_unicode_and_perf() -> None:
    # Long category labels & complex 2x2 subplot grid
    fig, axs = plt.subplots(2, 2, figsize=(10, 8))
    long_cats = [
        "Enterprise Annual Contract",
        "Self-Serve Monthly Cohort",
        "Channel Partner Reseller",
    ]
    axs[0, 0].barh(long_cats, [88, 64, 52])
    axs[0, 1].bar(["Neg", "Zero", "Pos"], [-25, 0, 40])
    dates = [dt.date(2026, 1, d) for d in range(1, 7)]
    vals = [10.0, np.nan, 25.0, 30.0, 22.0, 40.0]
    axs[1, 0].plot(dates, vals, label="Revenue")
    axs[1, 1].bar(["A", "B", "C"], [10, 100, 1000], log=True)
    satyart.beautify(fig, style="normal")
    assert axs[1, 1].get_yscale() == "log"
    fig.canvas.draw()
    satyart.beautify(fig, style="premium")
    assert axs[1, 1].get_yscale() == "log"
    fig.canvas.draw()

    # Unicode & explicit annotation preserved
    fig_u, ax_u = plt.subplots()
    ax_u.plot([1, 2, 3], [5, 10, 15])
    ax_u.set_title("Revenue € · αβγ")
    ann = ax_u.annotate("Peak", xy=(3, 15))
    satyart.beautify(fig_u, style="premium")
    assert ann.get_text() == "Peak"
    assert ax_u.get_title() == "Revenue € · αβγ"

    # Performance on 10k-point scatter (< 1.5s)
    fig_big, ax_big = plt.subplots()
    rng = np.random.default_rng(0)
    ax_big.scatter(rng.normal(size=10000), rng.normal(size=10000))
    t0 = time.perf_counter()
    satyart.beautify(fig_big, style="normal")
    fig_big.canvas.draw()
    assert time.perf_counter() - t0 < 1.5
