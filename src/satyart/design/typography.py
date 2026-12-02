"""Typography rules and font-stack helpers."""

from __future__ import annotations

from satyart.design.tokens import TOKENS


def matplotlib_font_list() -> list[str]:
    """Return the ordered sans-serif font fallback list for Matplotlib."""
    return list(TOKENS.font_families_mpl)


def web_font_family() -> str:
    """Return the CSS font-family stack for web/interactive renderers."""
    return TOKENS.font_family_web
