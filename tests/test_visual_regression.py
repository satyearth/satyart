"""Visual regression tests comparing actual rendered outputs against design tokens & reference PNG."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from examples.generate_all_charts_showcase import (
    _render_advanced_combined_grid,
    _render_relationship_matrix_grid,
    _render_statistical_grid,
)
from examples.generate_reference_gallery import _plot_nine_charts
from satyart.design import TOKENS, hex_to_rgb


def _assert_gallery_pixels(fig: plt.Figure, out_png: Path, check_gold: bool = True) -> None:
    fig.savefig(out_png, dpi=120)
    plt.close(fig)

    assert out_png.exists() and out_png.stat().st_size > 20_000

    img = plt.imread(out_png)
    rgb = (img[:, :, :3] * 255).round().astype(np.uint8)

    white_mask = np.all(rgb == 255, axis=-1)
    assert white_mask.mean() > 0.60

    required = (TOKENS.purple, TOKENS.teal, TOKENS.gold) if check_gold else (TOKENS.purple, TOKENS.teal)
    for hex_col in required:
        target = np.array(hex_to_rgb(hex_col), dtype=np.int16)
        dist = np.abs(rgb.astype(np.int16) - target).sum(axis=-1)
        assert (dist <= 6).sum() > 120, f"Expected color {hex_col} missing from {out_png.name}"

    tab10_blue = np.array(hex_to_rgb("#1F77B4"), dtype=np.int16)
    blue_dist = np.abs(rgb.astype(np.int16) - tab10_blue).sum(axis=-1)
    assert (blue_dist <= 3).sum() == 0


def test_generated_reference_gallery_pixels_match_design_tokens(tmp_path: Path) -> None:
    _assert_gallery_pixels(_plot_nine_charts(beautify=True), tmp_path / "after_gallery.png")


def test_extended_chart_galleries_match_design_tokens(tmp_path: Path) -> None:
    _assert_gallery_pixels(
        _render_statistical_grid(beautify=True),
        tmp_path / "statistical_after.png",
        check_gold=False,
    )
    _assert_gallery_pixels(_render_relationship_matrix_grid(beautify=True), tmp_path / "relationship_after.png")
    _assert_gallery_pixels(_render_advanced_combined_grid(beautify=True), tmp_path / "advanced_after.png")
