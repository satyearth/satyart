"""Plotnine (grammar of graphics) backend adapter."""

from __future__ import annotations

from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.design.palette import SIGNATURE_PALETTE
from satyart.design.tokens import TOKENS
from satyart.design.typography import resolve_installed_matplotlib_font
from satyart.styling import BeautifiedRegistry, has_mro_prefix

_BEAUTIFIED_GGPLOT = BeautifiedRegistry()


def _is_discrete_mapping(data: Any, col: Any) -> bool:
    if not isinstance(col, str) or data is None:
        return False
    try:
        series = data[col]
    except Exception:
        return False
    dtype = getattr(series, "dtype", None)
    if dtype is None:
        return False
    dtype_str = str(dtype).lower()
    return any(tok in dtype_str for tok in ("object", "category", "string", "str", "bool"))


class PlotnineAdapter(BackendAdapter):
    """Adapter for Plotnine ``ggplot`` objects."""

    name = "plotnine"

    def can_handle(self, target: Any) -> bool:
        return has_mro_prefix(target, "plotnine") and hasattr(target, "theme")

    def beautify(self, target: Any) -> Any:
        if _BEAUTIFIED_GGPLOT.contains(target):
            return target

        import plotnine as p9

        font_fam = resolve_installed_matplotlib_font()[0]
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

        # Apply signature palette cleanly for discrete scales when no custom scale exists
        mapping = getattr(target, "mapping", {}) or {}
        data = getattr(target, "data", None)
        scales = list(getattr(target, "scales", []))
        scale_aesthetics = {
            aes for sc in scales for aes in getattr(sc, "aesthetics", ())
        }

        if "fill" in mapping and "fill" not in scale_aesthetics and _is_discrete_mapping(data, mapping["fill"]):
            if hasattr(p9, "scale_fill_manual"):
                styled = styled + p9.scale_fill_manual(values=list(SIGNATURE_PALETTE) * 4)
        if (
            ("color" in mapping or "colour" in mapping)
            and "color" not in scale_aesthetics
            and "colour" not in scale_aesthetics
        ):
            col_name = mapping.get("color") or mapping.get("colour")
            if _is_discrete_mapping(data, col_name) and hasattr(p9, "scale_color_manual"):
                styled = styled + p9.scale_color_manual(values=list(SIGNATURE_PALETTE) * 4)

        # Default unmapped geom fill/color -> SatyArt purple
        for layer in getattr(styled, "layers", []):
            geom = getattr(layer, "geom", None)
            if geom is None:
                continue
            aes_params = getattr(geom, "aes_params", None)
            lmap = getattr(layer, "mapping", {}) or {}
            if isinstance(aes_params, dict):
                gname = type(geom).__name__.lower()
                if (
                    "fill" not in mapping
                    and "fill" not in lmap
                    and "fill" not in aes_params
                    and any(k in gname for k in ("bar", "col", "histogram", "area", "ribbon", "boxplot", "violin"))
                ):
                    aes_params["fill"] = TOKENS.purple
                    if "area" in gname or "ribbon" in gname or "violin" in gname:
                        aes_params.setdefault("alpha", TOKENS.area_fill_alpha)
                if (
                    "color" not in mapping
                    and "colour" not in mapping
                    and "color" not in lmap
                    and "colour" not in lmap
                    and "color" not in aes_params
                    and "colour" not in aes_params
                    and any(k in gname for k in ("line", "point", "path", "smooth"))
                ):
                    aes_params["color"] = TOKENS.purple

        _BEAUTIFIED_GGPLOT.add(styled)
        return styled
