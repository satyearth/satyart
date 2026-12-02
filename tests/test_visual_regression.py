"""Visual regression tests comparing actual rendered outputs against design tokens & reference PNG."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from examples.generate_reference_gallery import _plot_nine_charts
from satyart.design import TOKENS, hex_to_rgb


def test_generated_reference_gallery_pixels_match_design_tokens(tmp_path: Path) -> None:
    fig = _plot_nine_charts(beautify=True)
    out_png = tmp_path / "after_gallery.png"
    fig.savefig(out_png, dpi=120)
    plt.close(fig)

    assert out_png.exists() and out_png.stat().st_size > 20_000

    # Read rendered RGBA pixels directly and verify signature palette presence
    img = plt.imread(out_png)
    rgb = (img[:, :, :3] * 255).round().astype(np.uint8)

    # Background must be predominantly white (#FFFFFF)
    white_mask = np.all(rgb == 255, axis=-1)
    assert white_mask.mean() > 0.65

    # Core signature colors must appear in the rendered image
    for hex_col in (TOKENS.purple, TOKENS.teal, TOKENS.gold):
        target = np.array(hex_to_rgb(hex_col), dtype=np.int16)
        dist = np.abs(rgb.astype(np.int16) - target).sum(axis=-1)
        assert (dist <= 6).sum() > 200, f"Expected color {hex_col} missing from rendered output"

    # Default Matplotlib tab10 blue (#1F77B4) must NOT remain anywhere
    tab10_blue = np.array(hex_to_rgb("#1F77B4"), dtype=np.int16)
    blue_dist = np.abs(rgb.astype(np.int16) - tab10_blue).sum(axis=-1)
    assert (blue_dist <= 3).sum() == 0
