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
    """Identity-based weak registry for idempotency on unhashable/schema-strict objects."""

    def __init__(self) -> None:
        self._ids: set[int] = set()

    def contains(self, obj: Any) -> bool:
        return id(obj) in self._ids

    def add(self, obj: Any) -> None:
        oid = id(obj)
        if oid in self._ids:
            return
        self._ids.add(oid)
        try:
            weakref.finalize(obj, self._ids.discard, oid)
        except TypeError:
            pass
