"""Visual regression tests comparing actual rendered outputs against normal and premium tokens."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pytest

from examples.generate_all_charts_showcase import (
    _render_advanced_combined_grid,
    _render_relationship_matrix_grid,
    _render_statistical_grid,
)
from examples.generate_reference_gallery import _plot_nine_charts
from satyart.design import hex_to_rgb, resolve_style_tokens


def _assert_gallery_pixels(
    fig: plt.Figure,
    out_png: Path,
    *,
    style: str,
    check_tertiary: bool = True,
) -> None:
    tokens = resolve_style_tokens(style)
    fig.savefig(out_png, dpi=120, facecolor=fig.get_facecolor())
    plt.close(fig)

    assert out_png.exists() and out_png.stat().st_size > 20_000

    img = plt.imread(out_png)
    rgb = (img[:, :, :3] * 255).round().astype(np.uint8)

    # Background ground tone present cleanly
    bg_target = np.array(hex_to_rgb(tokens.figure_bg), dtype=np.int16)
    bg_dist = np.abs(rgb.astype(np.int16) - bg_target).sum(axis=-1)
    assert (bg_dist <= 4).mean() > 0.20, f"Background {tokens.figure_bg} missing in {out_png.name}"

    surface_target = np.array(hex_to_rgb(tokens.surface), dtype=np.int16)
    surface_dist = np.abs(rgb.astype(np.int16) - surface_target).sum(axis=-1)
    assert (surface_dist <= 4).mean() > 0.22, f"Surface {tokens.surface} missing in {out_png.name}"

    required = (
        (tokens.primary, tokens.secondary, tokens.tertiary)
        if check_tertiary
        else (tokens.primary, tokens.secondary)
    )
    for hex_col in required:
        target = np.array(hex_to_rgb(hex_col), dtype=np.int16)
        dist = np.abs(rgb.astype(np.int16) - target).sum(axis=-1)
        assert (dist <= 6).sum() > 120, f"Expected color {hex_col} missing from {out_png.name}"

    # Verify default Matplotlib tab10 blue has been replaced cleanly
    tab10_blue = np.array(hex_to_rgb("#1F77B4"), dtype=np.int16)
    blue_dist = np.abs(rgb.astype(np.int16) - tab10_blue).sum(axis=-1)
    assert (blue_dist <= 3).sum() == 0


@pytest.mark.parametrize("style", ["normal", "premium"])
def test_generated_reference_gallery_pixels_match_style_tokens(tmp_path: Path, style: str) -> None:
    _assert_gallery_pixels(
        _plot_nine_charts(style=style),
        tmp_path / f"{style}_master9.png",
        style=style,
    )


@pytest.mark.parametrize("style", ["normal", "premium"])
def test_extended_chart_galleries_match_style_tokens(tmp_path: Path, style: str) -> None:
    _assert_gallery_pixels(
        _render_statistical_grid(style=style),
        tmp_path / f"{style}_statistical.png",
        style=style,
        check_tertiary=False,
    )
    _assert_gallery_pixels(
        _render_relationship_matrix_grid(style=style),
        tmp_path / f"{style}_relationship.png",
        style=style,
    )
    _assert_gallery_pixels(
        _render_advanced_combined_grid(style=style),
        tmp_path / f"{style}_advanced.png",
        style=style,
    )
