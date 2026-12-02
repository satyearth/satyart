"""Generate production visual showcases and comparisons using ``satyart.beautify()``.

Produces:
- examples/output/before/master_9.png
- examples/output/normal/master_9.png      (via satyart.beautify(fig))
- examples/output/premium/master_9.png     (via satyart.beautify(fig, style="premium"))
- examples/output/comparisons/before_vs_normal_master9.png
- examples/output/comparisons/before_vs_premium_master9.png
- examples/output/comparisons/normal_vs_premium_master9.png
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import satyart
from satyart.design import NORMAL_TOKENS, PREMIUM_TOKENS

OUT_DIR = Path(__file__).resolve().parent / "output"
FONTS_DIR = Path(__file__).resolve().parent.parent / "src" / "satyart" / "fonts"


def _plot_nine_charts(style: str | None = None) -> plt.Figure:
    """Build the 9 master reference charts and optionally apply a SatyArt style."""
    fig, axes = plt.subplots(3, 3, figsize=(15.4, 12.2), dpi=130)
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
    vals_a = [42, 68, 54, 89, 73, 96]
    vals_b = [26, 44, 38, 57, 49, 64]

    # 1. Vertical bar
    ax = axes[0, 0]
    ax.bar(months, vals_a, width=0.46, label="Volume")
    ax.set_title("Vertical bar")
    ax.set_ylim(0, 108)
    ax.set_yticks([0, 25, 50, 75, 100])

    # 2. Horizontal bar (bounded 0-100 index)
    ax = axes[0, 1]
    h_cats = ["Enterprise", "Mid-Market", "Self-Serve", "Partners", "Referral", "Organic"]
    h_vals = [94, 78, 66, 52, 41, 28]
    ax.barh(h_cats[::-1], h_vals[::-1], height=0.50, label="Retention score")
    ax.set_title("Horizontal bar")
    ax.set_xlabel("Channel retention score (0-100)")
    ax.set_xlim(0, 106)
    ax.set_xticks([0, 25, 50, 75, 100])

    # 3. Line (multi-series)
    ax = axes[0, 2]
    ax.plot(months, vals_a, label="Series A")
    ax.plot(months, vals_b, label="Series B")
    ax.set_title("Line")
    ax.set_ylim(0, 108)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, -0.24), ncol=2)

    # 4. Area
    ax = axes[1, 0]
    x = np.arange(len(months))
    ax.fill_between(x, vals_a, alpha=0.35)
    ax.plot(x, vals_a, label="Series A")
    ax.fill_between(x, vals_b, alpha=0.25)
    ax.plot(x, vals_b, label="Series B")
    ax.set_xticks(x)
    ax.set_xticklabels(months)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_title("Area")
    ax.set_ylim(0, 108)
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, -0.24), ncol=2)

    # 5. Donut
    ax = axes[1, 1]
    ax.pie(
        [42, 29, 29],
        labels=None,
        startangle=90,
        counterclock=False,
        wedgeprops={"width": 0.32},
    )
    ax.text(0, 0, "100%", ha="center", va="center", fontsize=16, fontweight="bold")
    ax.set_title("Donut")
    ax.legend(
        ["A · 42%", "B · 29%", "C · 29%"],
        loc="lower center",
        bbox_to_anchor=(0.5, -0.20),
        ncol=3,
    )

    # 6. Scatter
    ax = axes[1, 2]
    idx = np.arange(18, dtype=float)
    sx = np.linspace(8, 96, 18)
    sy_a = np.clip(np.linspace(22, 92, 18) + np.sin(idx * 0.95) * 4.5, 6, 97)
    sy_b = np.clip(np.linspace(8, 72, 18) + np.cos(idx * 0.85) * 4.0, 5, 86)
    ax.scatter(sx, sy_a, label="Cohort A")
    ax.scatter(sx, sy_b, label="Cohort B")
    ax.set_title("Scatter")
    ax.set_xlim(0, 104)
    ax.set_ylim(0, 108)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, -0.24), ncol=2)

    # 7. Heatmap
    ax = axes[2, 0]
    heat = np.array(
        [
            [18, 34, 48, 62, 55, 29, 14],
            [26, 45, 71, 86, 68, 38, 22],
            [32, 58, 82, 94, 79, 44, 27],
            [29, 51, 66, 77, 88, 52, 31],
            [41, 64, 75, 91, 84, 47, 25],
        ],
        dtype=float,
    )
    ax.pcolormesh(heat, cmap="viridis")
    ax.invert_yaxis()
    ax.set_xticks(np.arange(7) + 0.5)
    ax.set_xticklabels(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    ax.set_yticks(np.arange(5) + 0.5)
    ax.set_yticklabels(["W1", "W2", "W3", "W4", "W5"])
    ax.set_title("Heatmap")

    # 8. Grouped bar
    ax = axes[2, 1]
    gx = np.arange(len(months))
    ax.bar(gx - 0.16, vals_a, width=0.28, label="Pipeline")
    ax.bar(gx + 0.16, vals_b, width=0.28, label="Closed-Won")
    ax.set_xticks(gx)
    ax.set_xticklabels(months)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_title("Grouped bar")
    ax.set_ylim(0, 108)
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, -0.24), ncol=2)

    # 9. Stacked bar
    ax = axes[2, 2]
    s1 = np.array([14, 22, 18, 29, 24, 31], dtype=float)
    s2 = np.array([16, 26, 21, 34, 28, 37], dtype=float)
    s3 = np.array([12, 20, 15, 26, 21, 28], dtype=float)
    ax.bar(months, s1, width=0.45, label="Core")
    ax.bar(months, s2, bottom=s1, width=0.45, label="Add-on")
    ax.bar(months, s3, bottom=s1 + s2, width=0.45, label="Services")
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_title("Stacked bar")
    ax.set_ylim(0, 108)
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, -0.24), ncol=3)

    if style == "normal":
        satyart.beautify(fig)
    elif style == "premium":
        satyart.beautify(fig, style="premium")

    fig.tight_layout(pad=2.2)
    return fig


def _save_side_by_side(
    left_path: Path,
    right_path: Path,
    out_path: Path,
    left_label: str,
    right_label: str,
    accent_left: str = "#6B7280",
    accent_right: str = NORMAL_TOKENS.primary,
) -> None:
    img_l = Image.open(left_path).convert("RGB")
    img_r = Image.open(right_path).convert("RGB")
    pad = 48
    banner_h = 84
    gap = 48
    w = pad * 2 + img_l.width + gap + img_r.width
    h = pad + banner_h + max(img_l.height, img_r.height) + pad

    canvas = Image.new("RGB", (w, h), "#FFFFFF")
    draw = ImageDraw.Draw(canvas)
    font_path = FONTS_DIR / "DMSans-700.ttf"
    font = ImageFont.truetype(str(font_path), 36) if font_path.exists() else ImageFont.load_default()

    draw.text((pad, pad + 8), left_label, fill=accent_left, font=font)
    draw.text((pad + img_l.width + gap, pad + 8), right_label, fill=accent_right, font=font)
    draw.line([(pad + img_l.width + gap // 2, pad), (pad + img_l.width + gap // 2, h - pad)], fill="#E2E8F0", width=3)

    canvas.paste(img_l, (pad, pad + banner_h))
    canvas.paste(img_r, (pad + img_l.width + gap, pad + banner_h))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)


def generate_all_reference_outputs() -> None:
    for sub in ("before", "normal", "premium", "comparisons"):
        (OUT_DIR / sub).mkdir(parents=True, exist_ok=True)

    paths: dict[str, Path] = {}
    for key, style_arg in (("before", None), ("normal", "normal"), ("premium", "premium")):
        fig = _plot_nine_charts(style=style_arg)
        out_png = OUT_DIR / key / "master_9.png"
        fig.savefig(out_png, dpi=130, facecolor=fig.get_facecolor())
        plt.close(fig)
        paths[key] = out_png

    _save_side_by_side(
        paths["before"],
        paths["normal"],
        OUT_DIR / "comparisons" / "before_vs_normal_master9.png",
        "Before (Matplotlib Default)",
        "Normal (Botanical Terracotta — satyart.beautify())",
        accent_left="#475569",
        accent_right=NORMAL_TOKENS.primary,
    )
    _save_side_by_side(
        paths["before"],
        paths["premium"],
        OUT_DIR / "comparisons" / "before_vs_premium_master9.png",
        "Before (Matplotlib Default)",
        "Premium (Premium Editorial — satyart.beautify(style='premium'))",
        accent_left="#475569",
        accent_right=PREMIUM_TOKENS.primary,
    )
    _save_side_by_side(
        paths["normal"],
        paths["premium"],
        OUT_DIR / "comparisons" / "normal_vs_premium_master9.png",
        "Normal (Botanical Terracotta)",
        "Premium (Premium Editorial)",
        accent_left=NORMAL_TOKENS.primary,
        accent_right=PREMIUM_TOKENS.primary,
    )


if __name__ == "__main__":
    generate_all_reference_outputs()
    print("Generated master_9 showcases and comparisons under", OUT_DIR)
