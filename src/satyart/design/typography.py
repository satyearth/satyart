"""Typography helpers and lazy local font registration for SatyArt."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from satyart.design.tokens import resolve_style_tokens

FontRole = Literal["title", "body"]

_FONTS_DIR = Path(__file__).resolve().parent.parent / "fonts"
_REGISTERED_MANAGER_ID: int | None = None


def _ensure_bundled_fonts_registered() -> None:
    """Lazily register bundled OFL TTF fonts with Matplotlib's fontManager."""
    global _REGISTERED_MANAGER_ID
    import matplotlib.font_manager as fm

    fm_id = id(fm.fontManager)
    if _REGISTERED_MANAGER_ID == fm_id:
        return

    if _FONTS_DIR.is_dir():
        existing_paths = {Path(entry.fname).resolve() for entry in fm.fontManager.ttflist}
        for ttf_path in sorted(_FONTS_DIR.glob("*.ttf")):
            resolved = ttf_path.resolve()
            if resolved not in existing_paths:
                fm.fontManager.addfont(str(resolved))

    _REGISTERED_MANAGER_ID = fm_id


def matplotlib_font_list(style: str = "normal", role: FontRole = "body") -> list[str]:
    """Return the ordered Matplotlib font stack for ``style`` and typography ``role``."""
    tokens = resolve_style_tokens(style)
    return list(
        tokens.title_font_families_mpl if role == "title" else tokens.body_font_families_mpl
    )


def resolve_installed_matplotlib_font(
    style: str = "normal",
    role: FontRole = "body",
) -> list[str]:
    """Return installed font families from ``style``'s font stack plus Unicode fallbacks.

    Preserves trailing fallback families (such as ``DejaVu Sans`` / ``DejaVu Serif``)
    so mathematical, currency, or Greek symbols absent from primary display fonts still
    render without missing-glyph boxes or findfont warnings.
    """
    desired = matplotlib_font_list(style=style, role=role)
    fallback_tail = ["DejaVu Serif", "serif"] if role == "title" and style == "premium" else ["DejaVu Sans", "sans-serif"]
    try:
        import matplotlib.font_manager as fm

        _ensure_bundled_fonts_registered()
        installed = {f.name for f in fm.fontManager.ttflist}
        matched = [name for name in desired if name in installed]
        for tail in fallback_tail:
            if tail not in matched and (tail in ("serif", "sans-serif") or tail in installed):
                matched.append(tail)
        if matched:
            return matched
    except Exception:
        pass
    return fallback_tail


def web_font_family(style: str = "normal", role: FontRole = "body") -> str:
    """Return the CSS font-family stack for web/interactive renderers."""
    tokens = resolve_style_tokens(style)
    return tokens.title_font_web if role == "title" else tokens.body_font_web
