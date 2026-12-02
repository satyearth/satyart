"""Unit tests for SatyArt public API, lazy imports, design tokens, and error handling."""

from __future__ import annotations

import subprocess
import sys

import pytest

import satyart
from satyart.design import (
    HEATMAP_PALETTE,
    SIGNATURE_PALETTE,
    TOKENS,
    hex_to_css_rgba,
    hex_to_rgb,
    hex_to_rgba,
    is_default_library_color,
    palette_for,
    rgba_to_hex,
    series_color,
)
from satyart.exceptions import (
    EmptyChartError,
    NoActiveChartError,
    SatyArtError,
    UnsupportedChartError,
)


def test_public_api_surface() -> None:
    assert satyart.__version__ == "0.1.0"
    assert callable(satyart.beautify)
    assert set(satyart.__all__) == {"beautify", "__version__"}
    assert not hasattr(satyart, "export")


def test_lazy_imports_do_not_load_plotting_backends() -> None:
    code = (
        "import sys, satyart; "
        "loaded = [m for m in ('matplotlib', 'seaborn', 'pandas', 'plotly', 'altair', 'bokeh', 'holoviews') if m in sys.modules]; "
        "assert not loaded, f'Eagerly imported: {loaded}'"
    )
    proc = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr


def test_design_tokens_match_spec() -> None:
    assert TOKENS.purple == "#7959F5"
    assert TOKENS.teal == "#19BFAE"
    assert TOKENS.gold == "#E9B92F"
    assert TOKENS.coral == "#F77E70"
    assert TOKENS.surface == "#FFFFFF"
    assert TOKENS.gridline == "#E5E7EF"
    assert TOKENS.text_primary == "#202438"
    assert TOKENS.text_secondary == "#596174"
    assert TOKENS.area_fill_primary == "#E4DEFF"
    assert HEATMAP_PALETTE == ("#F0EBFF", "#D8CCFF", "#B39DFF", "#9478FA", "#7959F5")
    assert SIGNATURE_PALETTE[:4] == ("#7959F5", "#19BFAE", "#E9B92F", "#F77E70")


def test_palette_helpers() -> None:
    assert series_color(0) == "#7959F5"
    assert series_color(8) == "#7959F5"
    assert palette_for(3) == ["#7959F5", "#19BFAE", "#E9B92F"]
    assert hex_to_rgb("#7959F5") == (121, 89, 245)
    assert hex_to_rgb("#fff") == (255, 255, 255)
    r, g, b, a = hex_to_rgba("#19BFAE", 0.5)
    assert (round(r, 2), round(g, 2), round(b, 2), a) == (0.1, 0.75, 0.68, 0.5)
    assert rgba_to_hex((1.0, 0.0, 0.5, 1.0)) == "#FF0080"
    assert hex_to_css_rgba("#7959F5", 0.2) == "rgba(121, 89, 245, 0.2)"
    assert is_default_library_color("#1f77b4")
    assert not is_default_library_color("#123456")


def test_no_active_chart_error() -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.close("all")
    with pytest.raises(NoActiveChartError):
        satyart.beautify()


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
