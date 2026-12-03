"""Custom exceptions for SatyArt."""

from __future__ import annotations


class SatyArtError(Exception):
    """Base exception for all SatyArt errors."""


class NoActiveChartError(SatyArtError):
    """Raised when ``satyart.beautify()`` cannot detect an active chart."""


class EmptyChartError(SatyArtError):
    """Raised when a chart object has no axes or renderable canvas."""


class UnsupportedChartError(SatyArtError):
    """Raised when the provided object is not a supported visualization."""


class BackendUnavailableError(SatyArtError):
    """Raised when a required optional visualization backend cannot be imported."""


class InvalidStyleError(SatyArtError, ValueError):
    """Raised when an unknown visual style name is supplied to ``satyart.beautify()``."""


class ExportError(SatyArtError):
    """Base exception raised when ``satyart.export()`` cannot complete safely."""


class InvalidDestinationError(ExportError, ValueError):
    """Raised when the export destination path or parent directory is invalid."""


class DestinationExistsError(ExportError, FileExistsError):
    """Raised when the export file already exists and ``overwrite=False``."""


class UnsupportedFormatError(ExportError, ValueError):
    """Raised when a requested file format is unsupported overall or by the chart backend."""


class InvalidExportOptionError(ExportError, ValueError):
    """Raised when export options such as ``dpi`` or ``transparent`` are invalid or incompatible."""


class MissingExportDependencyError(BackendUnavailableError, ExportError):
    """Raised when an optional export dependency (e.g. Kaleido, vl-convert-python) is missing."""
