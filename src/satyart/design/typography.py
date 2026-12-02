"""Typography rules and font-stack helpers."""

from __future__ import annotations

from satyart.design.tokens import TOKENS


def matplotlib_font_list() -> list[str]:
    """Return the ordered sans-serif font fallback list for Matplotlib."""
    return list(TOKENS.font_families_mpl)


def resolve_installed_matplotlib_font() -> list[str]:
    """Return installed font families from the SatyArt font stack to avoid findfont warnings."""
    try:
        import matplotlib.font_manager as fm

        installed = {f.name for f in fm.fontManager.ttflist}
        matched = [name for name in TOKENS.font_families_mpl if name in installed]
        if matched:
            return matched
    except Exception:
        pass
    return ["DejaVu Sans", "sans-serif"]


def web_font_family() -> str:
    """Return the CSS font-family stack for web/interactive renderers."""
    return TOKENS.font_family_web
