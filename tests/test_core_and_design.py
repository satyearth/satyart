"""Unit tests for SatyArt public API, style selection, tokens, lazy imports, and error handling."""

from __future__ import annotations

import gc
import subprocess
import sys
import warnings
import weakref

import pytest

import satyart
from satyart.design import (
    DIVERGING_PALETTE,
    HEATMAP_PALETTE,
    NORMAL_TOKENS,
    PREMIUM_TOKENS,
    SIGNATURE_PALETTE,
    TOKENS,
    VALID_STYLES,
    blend_hex,
    get_palette,
    heatmap_palette,
    hex_to_css_rgba,
    hex_to_rgb,
    hex_to_rgba,
    is_default_library_color,
    palette_for,
    remap_default_library_color,
    resolve_area_fill_spec,
    resolve_style_tokens,
    rgba_to_hex,
    series_color,
)
from satyart.exceptions import (
    EmptyChartError,
    InvalidStyleError,
    NoActiveChartError,
    SatyArtError,
    UnsupportedChartError,
)


def test_public_api_surface() -> None:
    assert satyart.__version__ == "0.1.0"
    assert callable(satyart.beautify)
    assert callable(satyart.export)
    assert set(satyart.__all__) == {"beautify", "export", "__version__"}
    assert VALID_STYLES == ("normal", "premium")


def test_lazy_imports_do_not_load_plotting_backends() -> None:
    code = (
        "import sys, satyart; "
        "loaded = [m for m in ('matplotlib', 'seaborn', 'pandas', 'plotly', 'altair', 'bokeh', 'holoviews', 'plotnine', 'pyecharts', 'PIL', 'kaleido', 'vl_convert') if m in sys.modules]; "
        "assert not loaded, f'Eagerly imported: {loaded}'"
    )
    proc = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr


def test_normal_and_premium_tokens_match_approved_specs() -> None:
    # Default TOKENS is Botanical Terracotta ('normal')
    assert TOKENS is NORMAL_TOKENS
    assert NORMAL_TOKENS.name == "normal"
    assert NORMAL_TOKENS.figure_bg == "#FAF8F4"
    assert NORMAL_TOKENS.surface == "#FAF8F4"
    assert NORMAL_TOKENS.primary == "#C85032"
    assert NORMAL_TOKENS.secondary == "#1F6E58"
    assert NORMAL_TOKENS.tertiary == "#D99B26"
    assert NORMAL_TOKENS.quaternary == "#5C4D7D"
    assert NORMAL_TOKENS.heatmap_stops == ("#F6EEE3", "#F0D1AE", "#E59D70", "#D96B43", "#AE4322")
    assert SIGNATURE_PALETTE[:4] == ("#C85032", "#1F6E58", "#D99B26", "#5C4D7D")
    assert HEATMAP_PALETTE == NORMAL_TOKENS.heatmap_stops
    assert DIVERGING_PALETTE == ("#C85032", "#FAF8F4", "#1F6E58")

    # Premium Editorial ('premium')
    assert PREMIUM_TOKENS.name == "premium"
    assert PREMIUM_TOKENS.figure_bg == "#F5F3ED"
    assert PREMIUM_TOKENS.surface == "#FFFEFB"
    assert PREMIUM_TOKENS.primary == "#3C3499"
    assert PREMIUM_TOKENS.secondary == "#0E8B7A"
    assert PREMIUM_TOKENS.tertiary == "#C88919"
    assert PREMIUM_TOKENS.quaternary == "#CC5547"
    assert PREMIUM_TOKENS.heatmap_stops == ("#F3F0E8", "#D6D1EB", "#A197D1", "#6C60B5", "#3C3499")
    assert PREMIUM_TOKENS.bar_corner_radius_px == 1.5
    assert PREMIUM_TOKENS.top_accent_rule is True


def test_style_validation_and_rejection_of_invalid_names() -> None:
    assert resolve_style_tokens("normal") is NORMAL_TOKENS
    assert resolve_style_tokens("premium") is PREMIUM_TOKENS
    for bad in ("signature", "editorial", "NORMAL", "dark", "", "custom", None, 123):
        with pytest.raises(InvalidStyleError) as exc_info:
            satyart.beautify(style=bad)  # type: ignore[arg-type]
        assert isinstance(exc_info.value, SatyArtError)
        assert isinstance(exc_info.value, ValueError)
        assert "'normal' and 'premium'" in str(exc_info.value)


def test_palette_and_cross_style_remapping_helpers() -> None:
    assert series_color(0, style="normal") == "#C85032"
    assert series_color(8, style="normal") == "#C85032"
    assert series_color(0, style="premium") == "#3C3499"
    assert series_color(1, style="premium") == "#0E8B7A"
    assert len(get_palette("normal")) == 8
    assert len(get_palette("premium")) == 8
    assert set(get_palette("normal")).isdisjoint(set(get_palette("premium")))
    assert palette_for(3, style="normal") == ["#C85032", "#1F6E58", "#D99B26"]
    assert palette_for(3, style="premium") == ["#3C3499", "#0E8B7A", "#C88919"]
    assert heatmap_palette("premium")[-1] == "#3C3499"

    # Cross-style remapping preserves series indices cleanly
    assert remap_default_library_color("#C85032", style="premium") == "#3C3499"
    assert remap_default_library_color("#1F6E58", style="premium") == "#0E8B7A"
    assert remap_default_library_color("#3C3499", style="normal") == "#C85032"
    assert remap_default_library_color("#123456", style="premium") is None

    assert hex_to_rgb("#C85032") == (200, 80, 50)
    assert hex_to_rgb("#fff") == (255, 255, 255)
    r, g, b, a = hex_to_rgba("#1F6E58", 0.5)
    assert (round(r, 2), round(g, 2), round(b, 2), a) == (0.12, 0.43, 0.35, 0.5)
    assert rgba_to_hex((1.0, 0.0, 0.5, 1.0)) == "#FF0080"
    assert hex_to_css_rgba("#C85032", 0.2) == "rgba(200, 80, 50, 0.2)"
    assert is_default_library_color("#1f77b4")
    assert is_default_library_color("#3c3499")
    assert not is_default_library_color("#123456")

    # Blend & overlapping area fill specification helpers
    assert blend_hex("#000000", "#FFFFFF", 0.5) == "#808080"
    assert resolve_area_fill_spec("#C85032", "#FAF8F4", series_index=0, overlapping=True, base_alpha=0.20) == ("#C85032", 0.20)
    wash_hex, wash_alpha = resolve_area_fill_spec(
        "#1F6E58", "#FAF8F4", series_index=1, overlapping=True, base_alpha=0.20
    )
    assert wash_hex != "#1F6E58"
    assert wash_alpha == 0.85


def test_bundled_fonts_register_without_findfont_warnings() -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        for st in ("normal", "premium"):
            fig, ax = plt.subplots()
            ax.bar(["A", "B"], [10, 20])
            ax.set_title(f"Typography Check ({st})")
            satyart.beautify(fig, style=st)
            fig.canvas.draw()
            plt.close(fig)

    font_warnings = [w for w in caught if "findfont" in str(w.message).lower()]
    assert not font_warnings, f"Unexpected findfont warnings: {[str(w.message) for w in font_warnings]}"


def test_no_active_chart_error() -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.close("all")
    with pytest.raises(NoActiveChartError):
        satyart.beautify()
    with pytest.raises(NoActiveChartError):
        satyart.beautify(style="premium")


def test_empty_figure_raises_empty_chart_error() -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig = plt.figure()
    try:
        with pytest.raises(EmptyChartError):
            satyart.beautify(fig)
    finally:
        plt.close(fig)


def test_unsupported_object_raises_unsupported_chart_error() -> None:
    for bad in (123, "chart", {"a": 1}, object()):
        with pytest.raises(UnsupportedChartError):
            satyart.beautify(bad)
    assert issubclass(UnsupportedChartError, SatyArtError)


def test_no_global_rcparams_mutation_or_memory_leaks() -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    before_rc = dict(matplotlib.rcParams)

    def _make_and_clean() -> weakref.ref[plt.Figure]:
        fig, ax = plt.subplots()
        ax.bar(["X", "Y"], [5, 10])
        satyart.beautify(fig, style="normal")
        satyart.beautify(fig, style="premium")
        ref = weakref.ref(fig)
        plt.close(fig)
        return ref

    fig_ref = _make_and_clean()
    gc.collect()
    assert fig_ref() is None
    assert matplotlib.rcParams["axes.facecolor"] == before_rc["axes.facecolor"]
    assert matplotlib.rcParams["figure.facecolor"] == before_rc["figure.facecolor"]
