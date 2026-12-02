"""Base interface for SatyArt backend adapters."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BackendAdapter(ABC):
    """Abstract base class for visualization backend adapters."""

    name: str = "base"

    @abstractmethod
    def can_handle(self, target: Any) -> bool:
        """Return True if this adapter handles ``target`` without side effects."""

    @abstractmethod
    def beautify(self, target: Any) -> Any:
        """Apply SatyArt styling to ``target`` and return the styled visualization."""
