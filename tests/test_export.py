"""Comprehensive regression tests for ``satyart.export()``."""

from __future__ import annotations

import builtins
import datetime as dt
import gc
import weakref
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest
from matplotlib.figure import Figure
from PIL import Image

import satyart
from satyart.design import NORMAL_TOKENS
from satyart.exceptions import (
    DestinationExistsError,
    EmptyChartError,
    ExportError,
    InvalidDestinationError,
    InvalidExportOptionError,
    MissingExportDependencyError,
    NoActiveChartError,
    UnsupportedChartError,
    UnsupportedFormatError,
)


@pytest.fixture(autouse=True)
def _cleanup_mpl():
    yield
    plt.close("all")


def test_export_auto_detection_explicit_multi_fig_and_closed_errors(tmp_path: Path) -> None:
    # No active figure
    plt.close("all")
    with pytest.raises(NoActiveChartError):
        satyart.export(tmp_path / "missing.png")

    # Multiple open figures -> targets active plt.gcf() only
    fig1, ax1 = plt.subplots()
    ax1.bar(["A", "B"], [10, 20], color="#112233")
    fig2, ax2 = plt.subplots()
    ax2.bar(["X", "Y"], [40, 80])
    satyart.beautify(fig2, style="normal")

    out_active = satyart.export(tmp_path / "active.png")
    assert isinstance(out_active, Path)
    assert out_active == tmp_path / "active.png"
    arr_active = plt.imread(out_active)
    assert arr_active.shape[0] > 100

    # Export non-beautified fig1 explicitly without altering/beautifying it!
    out_raw = satyart.export(tmp_path / "raw_fig1.png", fig=fig1)
    assert out_raw.exists()
    assert getattr(fig1, "_satyart_style", None) is None
    assert getattr(fig1, "_satyart_beautified", False) is False

    # Export closed figure explicitly raises NoActiveChartError
    plt.close(fig1)
    with pytest.raises(NoActiveChartError):
        satyart.export(tmp_path / "closed.png", fig=fig1)

    # Headless OOP Figure works without pyplot registration
    oop_fig = Figure(figsize=(4, 3))
    oop_ax = oop_fig.add_subplot(111)
    oop_ax.plot([1, 2, 3], [5, 15, 10])
    out_oop = satyart.export(tmp_path / "oop.pdf", fig=oop_fig)
    assert out_oop.read_bytes().startswith(b"%PDF-")


def test_matplotlib_all_supported_formats_dpi_transparent_unicode_and_non_mutation(tmp_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(5.5, 4.0))
    ax.bar(["α", "β", "γ"], [42, 68, 54])
    ax.set_title("Revenue € · Unicode Chart")
    satyart.beautify(fig, style="premium")
    orig_fc = fig.patch.get_facecolor()

    for ext in ("png", "jpg", "jpeg", "svg", "pdf", "webp"):
        out = satyart.export(tmp_path / f"chart_αβγ.{ext}", fig=fig)
        assert out.exists() and out.stat().st_size > 1_000

    # Validate SVG true vector & PDF header
    svg_txt = (tmp_path / "chart_αβγ.svg").read_text(encoding="utf-8")
    assert "<svg" in svg_txt and "<path" in svg_txt
    assert (tmp_path / "chart_αβγ.pdf").read_bytes().startswith(b"%PDF-")

    # Matplotlib rejects HTML cleanly without format substitution
    with pytest.raises(UnsupportedFormatError):
        satyart.export(tmp_path / "chart.html", fig=fig)

    # High-res DPI scaling check (300 dpi noticeably larger than 75 dpi)
    lo = satyart.export(tmp_path / "dpi_75.png", fig=fig, dpi=75)
    hi = satyart.export(tmp_path / "dpi_300.png", fig=fig, dpi=300)
    with Image.open(lo) as im_lo, Image.open(hi) as im_hi:
        assert im_hi.size[0] > im_lo.size[0] * 3.0
        assert im_hi.size[1] > im_lo.size[1] * 3.0

    # Transparency check (PNG & WebP have alpha=0 outer pixels; original fig unmutated!)
    tp_png = satyart.export(tmp_path / "transparent.png", fig=fig, transparent=True, dpi=150)
    tp_webp = satyart.export(tmp_path / "transparent.webp", fig=fig, transparent=True, dpi=150)
    with Image.open(tp_png) as im_tp:
        assert im_tp.mode == "RGBA"
        assert im_tp.getpixel((0, 0))[3] == 0
    with Image.open(tp_webp) as im_wp:
        assert im_wp.mode == "RGBA"
        assert im_wp.getpixel((0, 0))[3] == 0
    assert fig.patch.get_facecolor() == orig_fc


def test_destination_options_overwrite_atomic_cleanup_and_permissions(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fig, ax = plt.subplots()
    ax.plot([1, 2, 3], [2, 4, 6])

    # Invalid paths, missing extensions, missing parents, unsupported extensions
    for bad_path in ("", "   ", "chart_no_ext", tmp_path, str(tmp_path) + "/", 123, None, True):
        with pytest.raises(InvalidDestinationError):
            satyart.export(bad_path, fig=fig)  # type: ignore[arg-type]

    with pytest.raises(InvalidDestinationError):
        satyart.export(tmp_path / "missing_subdir" / "chart.png", fig=fig)

    with pytest.raises(UnsupportedFormatError):
        satyart.export(tmp_path / "chart.xyz", fig=fig)

    # Invalid DPI / option values
    for bad_dpi in (0, -100, True, "300", float("nan"), float("inf"), 5000):
        with pytest.raises(InvalidExportOptionError):
            satyart.export(tmp_path / "bad_dpi.png", fig=fig, dpi=bad_dpi)  # type: ignore[arg-type]

    with pytest.raises(InvalidExportOptionError):
        satyart.export(tmp_path / "bad_trans.jpg", fig=fig, transparent=True)
    with pytest.raises(InvalidExportOptionError):
        satyart.export(tmp_path / "bad_trans.jpeg", fig=fig, transparent=True)
    with pytest.raises(InvalidExportOptionError):
        satyart.export(tmp_path / "bad_trans.html", fig=fig, transparent=True)

    # Empty & unsupported chart errors
    empty_fig = plt.figure()
    with pytest.raises(EmptyChartError):
        satyart.export(tmp_path / "empty.png", fig=empty_fig)
    with pytest.raises(UnsupportedChartError):
        satyart.export(tmp_path / "obj.png", fig={"not": "a chart"})

    # Overwrite policy (default True, explicit False raises DestinationExistsError)
    target = tmp_path / "policy.png"
    satyart.export(target, fig=fig)
    assert target.exists()
    satyart.export(target, fig=fig, dpi=120)  # overwrite=True default succeeds
    with pytest.raises(DestinationExistsError):
        satyart.export(target, fig=fig, overwrite=False)

    # overwrite=False also rejects existing/broken symlink targets cleanly
    symlink_like = tmp_path / "broken_link.png"
    orig_is_symlink = Path.is_symlink

    def _fake_is_symlink(self: Path) -> bool:
        return True if self == symlink_like else orig_is_symlink(self)

    monkeypatch.setattr(Path, "is_symlink", _fake_is_symlink)
    with pytest.raises(DestinationExistsError):
        satyart.export(symlink_like, fig=fig, overwrite=False)
    monkeypatch.undo()

    # Atomic failure protection: existing file untouched & zero tmp leftovers if backend raises
    sentinel = tmp_path / "protected.png"
    satyart.export(sentinel, fig=fig, dpi=100)
    orig_bytes = sentinel.read_bytes()

    def _boom(*args, **kwargs):
        raise RuntimeError("simulated render failure")

    monkeypatch.setattr(fig, "savefig", _boom)
    with pytest.raises(ExportError, match="simulated render failure"):
        satyart.export(sentinel, fig=fig)
    assert sentinel.read_bytes() == orig_bytes
    assert not list(tmp_path.glob(".satyart_tmp_*"))

    # Permission error surfaced cleanly
    def _deny(src, dst):
        raise PermissionError("access denied")

    monkeypatch.setattr("os.replace", _deny)
    fig2, ax2 = plt.subplots()
    ax2.bar(["A", "B"], [5, 10])
    with pytest.raises(ExportError, match="Permission denied"):
        satyart.export(tmp_path / "perm_denied.png", fig=fig2)
    assert not list(tmp_path.glob(".satyart_tmp_*"))


def test_complex_subplots_large_scatter_dates_log_and_memory_isolation(tmp_path: Path) -> None:
    before_rc = dict(matplotlib.rcParams)
    rng = np.random.default_rng(12)

    fig, axs = plt.subplots(2, 2, figsize=(10, 7))
    axs[0, 0].bar(["Neg", "Zero", "Pos"], [-15, 0, 35])
    dates = [dt.date(2026, 2, d) for d in range(1, 7)]
    axs[0, 1].plot(dates, [10.0, np.nan, 25.0, 30.0, 22.0, 40.0])
    axs[1, 0].bar(["A", "B", "C"], [10, 100, 1000], log=True)
    axs[1, 1].scatter(rng.normal(size=10000), rng.normal(size=10000), s=8)

    satyart.beautify(fig, style="normal")
    for fmt in ("png", "svg", "pdf"):
        out = satyart.export(tmp_path / f"complex.{fmt}", fig=fig, dpi=150)
        assert out.stat().st_size > 2_000
    assert axs[1, 0].get_yscale() == "log"

    # Memory leak check after repeated exports
    def _export_and_release() -> weakref.ref[plt.Figure]:
        f, a = plt.subplots()
        a.plot([1, 2, 3], [4, 5, 6])
        satyart.beautify(f, style="premium")
        for _ in range(3):
            satyart.export(tmp_path / "repeat.png", fig=f, dpi=120)
        ref = weakref.ref(f)
        plt.close(f)
        return ref

    fref = _export_and_release()
    gc.collect()
    assert fref() is None
    assert matplotlib.rcParams["axes.facecolor"] == before_rc["axes.facecolor"]


def test_ecosystem_wrappers_and_interactive_exports(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import altair as alt
    import holoviews as hv
    import hvplot.pandas  # noqa: F401
    import networkx as nx
    import plotly.express as px
    import seaborn as sns
    from bokeh.plotting import figure as bk_figure

    df = pd.DataFrame({"Month": ["Jan", "Feb", "Mar"], "A": [40, 65, 52], "B": [25, 42, 36]})

    # Seaborn, Pandas, NetworkX all export cleanly via Matplotlib backend
    fig_sns, ax_sns = plt.subplots()
    sns.barplot(data=df, x="Month", y="A", ax=ax_sns)
    satyart.beautify(fig_sns, style="normal")
    assert satyart.export(tmp_path / "sns.png", fig=fig_sns, dpi=150).exists()

    ax_pd = df.plot(kind="bar")
    satyart.beautify(ax_pd, style="premium")
    assert satyart.export(tmp_path / "pandas.svg", fig=ax_pd).exists()

    _fg_nx, ax_nx = plt.subplots()
    g = nx.path_graph(4)
    nx.draw(g, ax=ax_nx)
    satyart.beautify(ax_nx)
    assert satyart.export(tmp_path / "nx.pdf", fig=ax_nx).read_bytes().startswith(b"%PDF-")

    # Plotly HTML (offline bundled JS) + static export formats
    pfig = px.bar(df, x="Month", y="A", title="Plotly Offline")
    satyart.beautify(pfig, style="normal")
    p_html = satyart.export(tmp_path / "plotly.html", fig=pfig)
    html_text = p_html.read_text(encoding="utf-8")
    assert len(html_text) > 100_000 and "Plotly.newPlot" in html_text
    assert pfig.layout.paper_bgcolor == NORMAL_TOKENS.figure_bg

    import importlib.util

    if importlib.util.find_spec("kaleido") is not None:
        for ext in ("png", "svg", "pdf", "jpg", "webp"):
            p_static = satyart.export(tmp_path / f"plotly.{ext}", fig=pfig, dpi=150)
            assert p_static.stat().st_size > 1_000
        p_tp = satyart.export(tmp_path / "plotly_tp.png", fig=pfig, transparent=True, dpi=150)
        with Image.open(p_tp) as im_p:
            assert im_p.mode == "RGBA" and im_p.getpixel((0, 0))[3] == 0
        # Original Plotly figure remains unmutated
        assert pfig.layout.paper_bgcolor == NORMAL_TOKENS.figure_bg

    # Altair offline HTML + vl-convert-python raster/vector
    achart = satyart.beautify(
        alt.Chart(df).mark_bar().encode(x="Month:N", y="A:Q").properties(title="Altair"),
        style="premium",
    )
    a_html = satyart.export(tmp_path / "altair.html", fig=achart)
    assert "<div" in a_html.read_text(encoding="utf-8")
    if importlib.util.find_spec("vl_convert") is not None:
        for ext in ("png", "svg", "pdf", "jpg", "webp"):
            a_out = satyart.export(tmp_path / f"altair.{ext}", fig=achart, dpi=150)
            assert a_out.stat().st_size > 500
        a_tp = satyart.export(tmp_path / "altair_tp.png", fig=achart, transparent=True, dpi=150)
        with Image.open(a_tp) as im_a:
            assert im_a.mode == "RGBA" and im_a.getpixel((0, 0))[3] == 0

    # Bokeh offline HTML (inline JS), unsupported PDF, missing selenium error check
    bfig = satyart.beautify(bk_figure(x_range=["Jan", "Feb", "Mar"], title="Bokeh"), style="normal")
    bfig.vbar(x=["Jan", "Feb", "Mar"], top=[40, 65, 52], width=0.5)
    b_html = satyart.export(tmp_path / "bokeh.html", fig=bfig)
    assert "Bokeh" in b_html.read_text(encoding="utf-8")
    with pytest.raises(UnsupportedFormatError):
        satyart.export(tmp_path / "bokeh.pdf", fig=bfig)

    # HoloViews & hvPlot export (both HTML and Matplotlib PNG/PDF without pyplot figure leak)
    hv.extension("bokeh")
    hvc = satyart.beautify(df.hvplot.bar(x="Month", y="A", title="hvPlot"), style="premium")
    assert satyart.export(tmp_path / "hv.html", fig=hvc).exists()
    with pytest.raises(UnsupportedFormatError):
        satyart.export(tmp_path / "hv_bokeh.pdf", fig=hvc)

    hv.extension("matplotlib")
    plt_count_before = len(plt.get_fignums())
    hvm = satyart.beautify(hv.Curve([(1, 10), (2, 20), (3, 15)]), style="normal")
    assert satyart.export(tmp_path / "hvm.png", fig=hvm, dpi=150).exists()
    assert satyart.export(tmp_path / "hvm.pdf", fig=hvm).read_bytes().startswith(b"%PDF-")
    assert len(plt.get_fignums()) == plt_count_before

    # Simulated missing optional export dependency yields actionable MissingExportDependencyError
    real_import = builtins.__import__

    def _block_export_deps(name, *args, **kwargs):
        if name.startswith(("kaleido", "vl_convert", "selenium")):
            raise ImportError(f"Simulated missing {name}")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", _block_export_deps)
    with pytest.raises(MissingExportDependencyError, match="kaleido"):
        satyart.export(tmp_path / "missing_kaleido.png", fig=pfig)
    with pytest.raises(MissingExportDependencyError, match="vl-convert-python"):
        satyart.export(tmp_path / "missing_vlc.png", fig=achart)
    with pytest.raises(MissingExportDependencyError, match="selenium"):
        satyart.export(tmp_path / "missing_sel.png", fig=bfig)


def test_optional_live_ecosystem_exports(tmp_path: Path) -> None:
    # PyECharts HTML + clear UnsupportedFormatError on static PNG
    try:
        from pyecharts.charts import Bar
    except ImportError:
        Bar = None
    if Bar is not None:
        bar = satyart.beautify(
            Bar().add_xaxis(["A", "B"]).add_yaxis("S", [10, 20]),
            style="normal",
        )
        pye_html = satyart.export(tmp_path / "pyecharts.html", fig=bar)
        assert "echarts" in pye_html.read_text(encoding="utf-8").lower()
        with pytest.raises(UnsupportedFormatError):
            satyart.export(tmp_path / "pyecharts.png", fig=bar)

    # Plotnine -> PNG, SVG, PDF without pyplot leak
    try:
        import plotnine as p9
    except ImportError:
        p9 = None
    if p9 is not None:
        df_p9 = pd.DataFrame({"x": ["A", "B", "C"], "y": [20, 50, 35]})
        gg = satyart.beautify(
            p9.ggplot(df_p9, p9.aes("x", "y")) + p9.geom_col() + p9.labs(title="Plotnine"),
            style="normal",
        )
        n_before = len(plt.get_fignums())
        for ext in ("png", "svg", "pdf", "jpg", "webp"):
            out_p9 = satyart.export(tmp_path / f"p9.{ext}", fig=gg, dpi=150)
            assert out_p9.stat().st_size > 800
        assert len(plt.get_fignums()) == n_before

    # Polars Altair plotting -> PNG, SVG, HTML
    try:
        import polars as pl
    except ImportError:
        pl = None
    if pl is not None:
        import importlib.util

        pl_df = pl.DataFrame({"Month": ["Jan", "Feb", "Mar"], "Val": [15, 35, 25]})
        pl_chart = satyart.beautify(pl_df.plot.bar(x="Month", y="Val"), style="premium")
        assert satyart.export(tmp_path / "polars.html", fig=pl_chart).exists()
        if importlib.util.find_spec("vl_convert") is not None:
            assert satyart.export(tmp_path / "polars.png", fig=pl_chart, dpi=150).exists()
            assert satyart.export(tmp_path / "polars.svg", fig=pl_chart).exists()

    # GeoPandas, Yellowbrick, Missingno exports (Matplotlib-backed)
    try:
        import geopandas as gpd
        from shapely.geometry import Polygon
    except ImportError:
        gpd = None
    if gpd is not None:
        gdf = gpd.GeoDataFrame(
            {"val": [10, 50]},
            geometry=[
                Polygon([(0, 0), (1, 0), (1, 1), (0, 1)]),
                Polygon([(1, 0), (2, 0), (2, 1), (1, 1)]),
            ],
        )
        ax_geo = satyart.beautify(gdf.plot(column="val", legend=True), style="normal")
        assert satyart.export(tmp_path / "geo.png", fig=ax_geo, dpi=150).exists()
        assert satyart.export(tmp_path / "geo.svg", fig=ax_geo).exists()

    try:
        from yellowbrick.features import Rank2D
    except ImportError:
        Rank2D = None
    if Rank2D is not None:
        rng = np.random.default_rng(7)
        viz = Rank2D(algorithm="pearson")
        viz.fit_transform(rng.normal(size=(30, 4)), rng.integers(0, 2, size=30))
        viz.finalize()
        satyart.beautify(viz, style="premium")
        assert satyart.export(tmp_path / "yb.png", fig=viz, dpi=150).exists()
        plt.close(viz.fig)

    try:
        import missingno as msno
    except ImportError:
        msno = None
    if msno is not None:
        plt.close("all")
        df_ms = pd.DataFrame({"A": [1, np.nan, 3], "B": [4, 5, np.nan]})
        ax_ms = satyart.beautify(msno.bar(df_ms), style="normal")
        assert satyart.export(tmp_path / "msno.pdf", fig=ax_ms).read_bytes().startswith(b"%PDF-")
