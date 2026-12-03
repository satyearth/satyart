"""Plotnine (grammar of graphics) backend adapter."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

from satyart.adapters.base import BackendAdapter
from satyart.design.palette import is_default_library_color, remap_default_library_color
from satyart.design.tokens import StyleName, resolve_style_tokens
from satyart.design.typography import resolve_installed_matplotlib_font
from satyart.exceptions import ExportError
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
    export_formats = ("png", "jpg", "jpeg", "svg", "pdf", "webp")

    def can_handle(self, target: Any) -> bool:
        return has_mro_prefix(target, "plotnine") and hasattr(target, "theme")

    def export(
        self,
        target: Any,
        stage_path: Path,
        fmt: str,
        *,
        dpi: int = 300,
        transparent: bool = False,
    ) -> None:
        import matplotlib.pyplot as plt
        from satyart.adapters.matplotlib import MatplotlibAdapter

        fig = None
        try:
            fig = target.draw()
            MatplotlibAdapter().export(
                fig, stage_path, fmt, dpi=dpi, transparent=transparent, _allow_closed=True
            )
        except Exception as exc:
            if isinstance(exc, ExportError):
                raise
            raise ExportError(f"Plotnine export to '.{fmt}' failed: {exc}") from exc
        finally:
            if fig is not None:
                plt.close(fig)

    def beautify(self, target: Any, style: StyleName = "normal") -> Any:
        tokens = resolve_style_tokens(style)
        if _BEAUTIFIED_GGPLOT.contains(target, style=tokens.name):
            return target

        import plotnine as p9

        title_font = resolve_installed_matplotlib_font(style=tokens.name, role="title")[0]
        body_font = resolve_installed_matplotlib_font(style=tokens.name, role="body")[0]

        satyart_theme = p9.theme(
            plot_background=p9.element_rect(fill=tokens.figure_bg, color="none"),
            panel_background=p9.element_rect(fill=tokens.surface, color="none"),
            panel_border=p9.element_blank(),
            panel_grid_major_x=p9.element_blank(),
            panel_grid_minor=p9.element_blank(),
            panel_grid_major_y=p9.element_line(
                color=tokens.gridline, size=0.85, linetype="dotted"
            ),
            axis_ticks=p9.element_blank(),
            axis_line_x=p9.element_line(color=tokens.baseline_color, size=0.8),
            axis_line_y=p9.element_blank(),
            text=p9.element_text(family=body_font, color=tokens.text_secondary),
            plot_title=p9.element_text(
                family=title_font,
                color=tokens.text_primary,
                size=tokens.title_size_pt,
                weight=tokens.title_weight,
                ha="left",
            ),
            axis_text=p9.element_text(
                family=body_font,
                color=tokens.text_secondary,
                size=tokens.tick_size_pt,
            ),
            legend_background=p9.element_rect(fill="none", color="none"),
            legend_key=p9.element_rect(fill="none", color="none"),
            legend_key_size=11,
            legend_key_spacing_x=10,
            legend_key_spacing_y=5,
            legend_title=p9.element_text(
                family=body_font,
                color=tokens.text_primary,
                size=tokens.legend_size_pt,
                weight="bold",
            ),
            legend_text=p9.element_text(
                family=body_font,
                color=tokens.text_secondary,
                size=tokens.legend_size_pt,
            ),
        )
        styled = copy.deepcopy(target)
        # Drop previously injected SatyArt manual scales in-place to preserve Plotnine's Scales object
        existing_scales = getattr(styled, "scales", None)
        if existing_scales is not None and hasattr(existing_scales, "__len__"):
            for idx in range(len(existing_scales) - 1, -1, -1):
                if getattr(existing_scales[idx], "_satyart_added", False):
                    del existing_scales[idx]

        styled = styled + satyart_theme

        mapping = getattr(styled, "mapping", {}) or {}
        data = getattr(styled, "data", None)
        scales = list(getattr(styled, "scales", []))
        scale_aesthetics = {
            aes for sc in scales for aes in getattr(sc, "aesthetics", ())
        }

        if "fill" in mapping and "fill" not in scale_aesthetics and _is_discrete_mapping(data, mapping["fill"]):
            if hasattr(p9, "scale_fill_manual"):
                sc_fill = p9.scale_fill_manual(values=list(tokens.series_palette) * 4)
                setattr(sc_fill, "_satyart_added", True)
                styled = styled + sc_fill
        if (
            ("color" in mapping or "colour" in mapping)
            and "color" not in scale_aesthetics
            and "colour" not in scale_aesthetics
        ):
            col_name = mapping.get("color") or mapping.get("colour")
            if _is_discrete_mapping(data, col_name) and hasattr(p9, "scale_color_manual"):
                sc_col = p9.scale_color_manual(values=list(tokens.series_palette) * 4)
                setattr(sc_col, "_satyart_added", True)
                styled = styled + sc_col

        for layer in getattr(styled, "layers", []):
            geom = getattr(layer, "geom", None)
            if geom is None:
                continue
            aes_params = getattr(geom, "aes_params", None)
            lmap = getattr(layer, "mapping", {}) or {}
            if isinstance(aes_params, dict):
                gname = type(geom).__name__.lower()
                if (
                    ("fill" in mapping or "fill" in lmap)
                    and any(k in gname for k in ("area", "ribbon", "density"))
                    and "alpha" not in aes_params
                ):
                    aes_params["alpha"] = min(tokens.area_fill_alpha, 0.16)
                if (
                    "fill" not in mapping
                    and "fill" not in lmap
                    and any(k in gname for k in ("bar", "col", "histogram", "area", "ribbon", "boxplot", "violin"))
                ):
                    cur_fill = aes_params.get("fill")
                    if cur_fill is None or (isinstance(cur_fill, str) and is_default_library_color(cur_fill)):
                        aes_params["fill"] = (
                            remap_default_library_color(cur_fill, style=tokens.name)
                            if isinstance(cur_fill, str)
                            else tokens.primary
                        ) or tokens.primary
                        if "area" in gname or "ribbon" in gname or "violin" in gname:
                            aes_params["alpha"] = tokens.area_fill_alpha
                if (
                    "color" not in mapping
                    and "colour" not in mapping
                    and "color" not in lmap
                    and "colour" not in lmap
                    and any(k in gname for k in ("line", "point", "path", "smooth"))
                ):
                    cur_col = aes_params.get("color")
                    if cur_col is None or (isinstance(cur_col, str) and is_default_library_color(cur_col)):
                        aes_params["color"] = (
                            remap_default_library_color(cur_col, style=tokens.name)
                            if isinstance(cur_col, str)
                            else tokens.primary
                        ) or tokens.primary

        _BEAUTIFIED_GGPLOT.add(styled, style=tokens.name)
        return styled
