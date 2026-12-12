"""Shared chart classification, inspection, and idempotency helpers."""

from __future__ import annotations

import weakref
from typing import Any


def mro_module_prefixes(obj: Any) -> tuple[str, ...]:
    """Return all base-class module paths for ``obj`` without importing packages."""
    return tuple(
        f"{cls.__module__}.{cls.__name__}"
        for cls in type(obj).__mro__
        if cls.__module__
    )


def has_mro_prefix(obj: Any, prefix: str) -> bool:
    """Return True if any class in ``obj``'s MRO belongs to module ``prefix``."""
    return any(
        entry == prefix or entry.startswith(f"{prefix}.")
        for entry in mro_module_prefixes(obj)
    )


class BeautifiedRegistry:
    """Identity-based weak registry tracking the last applied SatyArt style per object."""

    def __init__(self) -> None:
        self._styles: dict[int, tuple[weakref.ReferenceType[Any], str]] = {}

    def contains(self, obj: Any, style: str | None = None) -> bool:
        """Return True if ``obj`` was beautified (and matches ``style`` when provided)."""
        recorded = self.get_style(obj)
        if recorded is None:
            return False
        if style is None:
            return True
        return recorded == style

    def get_style(self, obj: Any) -> str | None:
        """Return the last style applied to ``obj``, or ``None`` if untracked."""
        entry = self._styles.get(id(obj))
        return entry[1] if entry is not None and entry[0]() is obj else None

    def add(self, obj: Any, style: str = "normal") -> None:
        """Record ``style`` for ``obj`` and automatically remove entry on GC."""
        oid = id(obj)

        def discard(ref: weakref.ReferenceType[Any]) -> None:
            entry = self._styles.get(oid)
            if entry is not None and entry[0] is ref:
                del self._styles[oid]

        try:
            reference = weakref.ref(obj, discard)
        except TypeError:
            return
        self._styles[oid] = (reference, style)
