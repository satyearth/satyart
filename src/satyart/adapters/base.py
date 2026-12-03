"""Base interface for SatyArt backend adapters."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from satyart.design.tokens import StyleName
from satyart.exceptions import UnsupportedFormatError


class BackendAdapter(ABC):
    """Abstract base class for visualization backend adapters."""

    name: str = "base"
    export_formats: tuple[str, ...] = ()

    @abstractmethod
    def can_handle(self, target: Any) -> bool:
        """Return True if this adapter handles ``target`` without side effects."""

    @abstractmethod
    def beautify(self, target: Any, style: StyleName = "normal") -> Any:
        """Apply the specified SatyArt style to ``target`` and return it."""

    def supports_export_format(self, fmt: str) -> bool:
        """Return True if this adapter can export to normalized format ``fmt``."""
        return fmt.lower() in self.export_formats

    def export(
        self,
        target: Any,
        stage_path: Path,
        fmt: str,
        *,
        dpi: int = 300,
        transparent: bool = False,
    ) -> None:
        """Render ``target`` into ``stage_path`` using normalized format ``fmt``."""
        raise UnsupportedFormatError(
            f"Backend '{self.name}' does not support exporting to '.{fmt}'."
        )
