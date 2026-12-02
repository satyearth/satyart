"""Generate real before-and-after outputs for the 9 SatyArt master reference charts."""

from __future__ import annotations

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import satyart

OUT_DIR = Path(__file__).resolve().parent / "output"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _plot_nine_charts(beautify: bool) -> plt.Figure:
    fig, axes = plt.subplots(3, 3, figsize=(14.76, 11.64), dpi=120)
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
    vals_a = [40, 65, 52, 88, 72, 95]
    vals_b = [25, 42, 36, 55, 48, 60]

    # 1. Vertical bar
    ax = axes[0, 0]
    ax.bar(months, vals_a, width=0.52, label="Volume")
    ax.set_title("Vertical bar")
    ax.set_ylim(0, 105)
    ax.legend(loc="lower left", bbox_to_anchor=(0, -0.22), ncol=2)

    # 2. Horizontal bar
    ax = axes[0, 1]
    ax.barh(months[::-1], vals_a[::-1], height=0.62, label="Volume")
    ax.set_title("Horizontal bar")
    ax.set_xlim(0, 110)
    ax.legend(loc="lower left", bbox_to_anchor=(0, -0.22), ncol=2)

    # 3. Line
    ax = axes[0, 2]
    ax.plot(months, vals_a, label="Series A")
    ax.plot(months, vals_b, label="Series B")
    ax.set_title("Line")
    ax.set_ylim(0, 105)
    ax.legend(loc="lower left", bbox_to_anchor=(0, -0.22), ncol=2)

    # 4. Area
    ax = axes[1, 0]
    x = np.arange(len(months))
    ax.fill_between(x, vals_a, alpha=0.35)
    ax.plot(x, vals_a, label="Volume")
    ax.set_xticks(x)
    ax.set_xticklabels(months)
    ax.set_title("Area")
    ax.set_ylim(0, 105)
    ax.legend(loc="lower left", bbox_to_anchor=(0, -0.22), ncol=2)

    # 5. Donut
    ax = axes[1, 1]
    ax.pie(
        [42, 29, 29],
        labels=None,
        startangle=90,
        counterclock=False,
        wedgeprops={"width": 0.34},
    )
    ax.text(0, 0, "100%", ha="center", va="center", fontsize=17, fontweight="bold")
    ax.set_title("Donut")
    ax.legend(["A · 42%", "B · 29%", "C · 29%"], loc="lower center", bbox_to_anchor=(0.5, -0.18), ncol=3)

    # 6. Scatter
    ax = axes[1, 2]
    sx = np.linspace(5, 100, 16)
    sy_a = np.linspace(20, 92, 16) + np.sin(np.arange(16)) * 2.5
    sy_b = np.linspace(6, 74, 16) + np.cos(np.arange(16)) * 2.0
    ax.scatter(sx, sy_a, label="Series A")
    ax.scatter(sx, sy_b, label="Series B")
    ax.set_title("Scatter")
    ax.set_ylim(0, 105)
    ax.legend(loc="lower left", bbox_to_anchor=(0, -0.22), ncol=2)

    # 7. Heatmap
    ax = axes[2, 0]
    heat = np.array([
        [1, 3, 2, 5, 3, 1, 4],
        [3, 2, 1, 5, 4, 3, 2],
        [5, 5, 5, 5, 5, 5, 5],
        [2, 3, 4, 5, 1, 2, 3],
        [4, 2, 3, 5, 2, 4, 1],
    ])
    ax.pcolormesh(heat, cmap="viridis")
    ax.invert_yaxis()
    ax.set_xticks(np.arange(7) + 0.5)
    ax.set_xticklabels(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    ax.set_yticks(np.arange(5) + 0.5)
    ax.set_yticklabels(["1", "2", "3", "4", "5"])
    ax.set_title("Heatmap")

    # 8. Grouped bar
    ax = axes[2, 1]
    gx = np.arange(len(months))
    ax.bar(gx - 0.16, vals_a, width=0.28, label="Series A")
    ax.bar(gx + 0.16, vals_b, width=0.28, label="Series B")
    ax.set_xticks(gx)
    ax.set_xticklabels(months)
    ax.set_title("Grouped bar")
    ax.set_ylim(0, 105)
    ax.legend(loc="lower left", bbox_to_anchor=(0, -0.22), ncol=2)

    # 9. Stacked bar
    ax = axes[2, 2]
    vals_s1 = np.array(vals_a) * 0.4
    vals_s2 = np.array(vals_a) * 0.6
    ax.bar(months, vals_s1, width=0.52, label="Series A")
    ax.bar(months, vals_s2, bottom=vals_s1, width=0.52, label="Series B")
    ax.set_title("Stacked bar")
    ax.set_ylim(0, 105)
    ax.legend(loc="lower left", bbox_to_anchor=(0, -0.22), ncol=2)

    if beautify:
        satyart.beautify(fig)

    fig.tight_layout(pad=2.2)
    return fig


if __name__ == "__main__":
    before_fig = _plot_nine_charts(beautify=False)
    before_fig.savefig(OUT_DIR / "before_gallery.png", dpi=120)
    plt.close(before_fig)

    after_fig = _plot_nine_charts(beautify=True)
    after_fig.savefig(OUT_DIR / "after_gallery.png", dpi=120)
    plt.close(after_fig)
    print("Generated before_gallery.png and after_gallery.png in", OUT_DIR)
