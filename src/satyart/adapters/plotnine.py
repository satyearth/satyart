"""Plotnine (grammar of graphics) backend adapter."""

from __future__ import annotations

from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.design.tokens import TOKENS
from satyart.design.typography import matplotlib_font_list
from satyart.styling import BeautifiedRegistry, has_mro_prefix

_BEAUTIFIED_GGPLOT = BeautifiedRegistry()


class PlotnineAdapter(BackendAdapter):
    """Adapter for Plotnine ``ggplot`` objects."""

    name = "plotnine"

    def can_handle(self, target: Any) -> bool:
        return has_mro_prefix(target, "plotnine") and hasattr(target, "theme")

    def beautify(self, target: Any) -> Any:
        if _BEAUTIFIED_GGPLOT.contains(target):
            return target

        import plotnine as p9

        font_fam = matplotlib_font_list()[0]
        satyart_theme = p9.theme(
            plot_background=p9.element_rect(fill=TOKENS.surface, color="none"),
            panel_background=p9.element_rect(fill=TOKENS.surface, color="none"),
            panel_border=p9.element_blank(),
            panel_grid_major_x=p9.element_blank(),
            panel_grid_minor=p9.element_blank(),
            panel_grid_major_y=p9.element_line(color=TOKENS.gridline, size=0.8),
            axis_ticks=p9.element_blank(),
            axis_line=p9.element_blank(),
            text=p9.element_text(family=font_fam, color=TOKENS.text_secondary),
            plot_title=p9.element_text(
                family=font_fam,
                color=TOKENS.text_primary,
                size=TOKENS.title_size_pt,
                weight="bold",
                ha="left",
            ),
            axis_text=p9.element_text(
                family=font_fam,
                color=TOKENS.text_secondary,
                size=TOKENS.tick_size_pt,
            ),
            legend_background=p9.element_rect(fill="none", color="none"),
            legend_key=p9.element_rect(fill="none", color="none"),
        )
        styled = target + satyart_theme
        _BEAUTIFIED_GGPLOT.add(styled)
        return styled
