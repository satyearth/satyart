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
