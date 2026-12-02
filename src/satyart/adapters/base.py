"""Base interface for SatyArt backend adapters."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from satyart.design.tokens import StyleName


class BackendAdapter(ABC):
    """Abstract base class for visualization backend adapters."""

    name: str = "base"

    @abstractmethod
    def can_handle(self, target: Any) -> bool:
        """Return True if this adapter handles ``target`` without side effects."""

    @abstractmethod
    def beautify(self, target: Any, style: StyleName = "normal") -> Any:
        """Apply the specified SatyArt style to ``target`` and return it."""
