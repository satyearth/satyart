"""Centralized export validation, format checks, atomic writes, and orchestration."""

from __future__ import annotations

import math
import os
import tempfile
from pathlib import Path
from typing import Any, Callable, Final

from satyart.adapters import get_adapters
from satyart.detection import resolve_active_chart, select_adapter
from satyart.exceptions import (
    DestinationExistsError,
    ExportError,
    InvalidDestinationError,
    InvalidExportOptionError,
    MissingExportDependencyError,
    SatyArtError,
    UnsupportedFormatError,
)

SUPPORTED_EXPORT_FORMATS: Final[tuple[str, ...]] = (
    "png",
    "jpg",
    "jpeg",
    "svg",
    "pdf",
    "html",
    "webp",
)

TRANSPARENT_INCOMPATIBLE_FORMATS: Final[frozenset[str]] = frozenset(
    {"jpg", "jpeg", "html"}
)


def validate_destination(
    path: str | os.PathLike[str],
    *,
    overwrite: bool = True,
) -> tuple[Path, str]:
    """Validate export destination path and return ``(Path, normalized_format)``."""
    if isinstance(path, bool) or not isinstance(path, (str, os.PathLike)):
        raise InvalidDestinationError(
            "Export path must be a string or pathlib.Path instance."
        )

    raw = os.fspath(path)
    if not isinstance(raw, str) or not raw.strip() or "\x00" in raw:
        raise InvalidDestinationError("Export path cannot be empty or contain null characters.")

    if raw.endswith(("/", "\\")):
        raise InvalidDestinationError(
            f"Export path must point to a file, not a directory: {raw!r}."
        )

    dest = Path(raw)
    if dest.exists() and dest.is_dir():
        raise InvalidDestinationError(
            f"Export destination is an existing directory: '{dest}'."
        )

    suffix = dest.suffix
    if not suffix:
        raise InvalidDestinationError(
            f"Export path '{dest}' is missing a file extension. "
            f"Supported extensions: {', '.join('.' + f for f in SUPPORTED_EXPORT_FORMATS)}."
        )

    fmt = suffix.lstrip(".").lower()
    if fmt not in SUPPORTED_EXPORT_FORMATS:
        raise UnsupportedFormatError(
            f"Unsupported export format '.{fmt}'. "
            f"Supported formats are: {', '.join(SUPPORTED_EXPORT_FORMATS)}."
        )

    parent = dest.parent if str(dest.parent) not in ("", ".") else Path(".")
    if not parent.exists():
        raise InvalidDestinationError(
            f"Parent directory does not exist: '{dest.parent}'. "
            "Create the directory before exporting."
        )
    if not parent.is_dir():
        raise InvalidDestinationError(
            f"Export parent path is not a directory: '{dest.parent}'."
        )

    if not overwrite and (dest.exists() or dest.is_symlink()):
        raise DestinationExistsError(
            f"Destination file already exists: '{dest}'. Pass overwrite=True to replace it."
        )

    return dest, fmt


def validate_export_options(
    fmt: str,
    *,
    dpi: float = 300,
    transparent: bool = False,
    overwrite: bool = True,
) -> tuple[int, bool, bool]:
    """Validate ``dpi``, ``transparent``, and ``overwrite`` for ``fmt``."""
    if not isinstance(overwrite, bool):
        raise InvalidExportOptionError("`overwrite` must be a boolean (True or False).")
    if not isinstance(transparent, bool):
        raise InvalidExportOptionError("`transparent` must be a boolean (True or False).")

    if (
        isinstance(dpi, bool)
        or not isinstance(dpi, (int, float))
        or not math.isfinite(dpi)
        or dpi < 1
        or dpi > 2400
    ):
        raise InvalidExportOptionError(
            f"Invalid `dpi` value {dpi!r}. `dpi` must be a finite number between 1 and 2400."
        )

    if transparent and fmt in TRANSPARENT_INCOMPATIBLE_FORMATS:
        raise InvalidExportOptionError(
            f"Format '.{fmt}' does not support `transparent=True`. "
            "Use '.png', '.webp', '.svg', or '.pdf' for transparent backgrounds."
        )

    clean_dpi = round(dpi)
    return clean_dpi, transparent, overwrite


def validate_exported_file(stage_path: Path, fmt: str) -> None:
    """Verify the rendered staging file exists, is non-empty, and matches ``fmt``."""
    if not stage_path.exists():
        raise ExportError(f"Backend did not produce an output file for format '.{fmt}'.")
    size = stage_path.stat().st_size
    if size <= 0:
        raise ExportError(f"Exported '.{fmt}' file is empty.")

    with stage_path.open("rb") as fh:
        head = fh.read(4096)

    if fmt == "png":
        valid = head.startswith(b"\x89PNG\r\n\x1a\n")
    elif fmt in ("jpg", "jpeg"):
        valid = head.startswith(b"\xff\xd8")
    elif fmt == "webp":
        valid = len(head) >= 12 and head[:4] == b"RIFF" and head[8:12] == b"WEBP"
    elif fmt == "pdf":
        valid = head.lstrip().startswith(b"%PDF-")
    elif fmt == "svg":
        txt = head.decode("utf-8", errors="ignore").lower()
        valid = "<svg" in txt
        if not valid:
            # SVG with large XML prolog/comments
            full_head = stage_path.read_text(encoding="utf-8", errors="ignore")[:16384].lower()
            valid = "<svg" in full_head
    elif fmt == "html":
        txt = head.decode("utf-8", errors="ignore").lower()
        valid = any(tok in txt for tok in ("<html", "<!doctype", "<div", "<script"))
    else:
        valid = True

    if not valid:
        raise ExportError(
            f"Rendered output for '.{fmt}' failed format integrity verification."
        )


def atomic_export_write(
    dest: Path,
    fmt: str,
    writer: Callable[[Path], None],
) -> Path:
    """Execute ``writer`` against a same-directory temp file and atomically replace ``dest``."""
    parent = dest.parent if str(dest.parent) not in ("", ".") else Path(".")
    tmp_path = _create_stage_path(parent, fmt)
    return _write_and_swap(tmp_path, dest, fmt, writer)


def _create_stage_path(parent: Path, fmt: str) -> Path:
    try:
        with tempfile.NamedTemporaryFile(
            dir=parent,
            prefix=".satyart_tmp_",
            suffix=f".{fmt}",
            delete=False,
        ) as handle:
            return Path(handle.name)
    except PermissionError as exc:
        raise ExportError(f"Permission denied while writing to '{parent}'.") from exc
    except OSError as exc:
        raise ExportError(f"Cannot create temporary file in '{parent}': {exc}") from exc


def _write_and_swap(
    tmp_path: Path,
    dest: Path,
    fmt: str,
    writer: Callable[[Path], None],
) -> Path:
    try:
        writer(tmp_path)
        validate_exported_file(tmp_path, fmt)
        os.replace(tmp_path, dest)
        return dest
    except SatyArtError:
        raise
    except PermissionError as exc:
        raise ExportError(
            f"Permission denied while exporting to '{dest}'."
        ) from exc
    except OSError as exc:
        raise ExportError(f"Filesystem error exporting to '{dest}': {exc}") from exc
    except Exception as exc:
        raise ExportError(f"Failed to export chart to '{dest}': {exc}") from exc
    finally:
        try:
            if tmp_path.exists():
                tmp_path.unlink()
        except OSError:
            pass


def convert_png_bytes_to_raster(
    png_bytes: bytes,
    stage_path: Path,
    fmt: str,
    *,
    dpi: int = 300,
    transparent: bool = False,
    fallback_bg: str = "#FFFFFF",
) -> None:
    """Convert PNG bytes to JPG/JPEG/WebP cleanly using lazy-imported Pillow."""
    try:
        from PIL import Image
    except ImportError as exc:
        raise MissingExportDependencyError(
            f"Exporting to '.{fmt}' requires optional `pillow`. Install via: pip install pillow"
        ) from exc

    import io

    with Image.open(io.BytesIO(png_bytes)) as img:
        if fmt in ("jpg", "jpeg"):
            if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
                rgba = img.convert("RGBA")
                bg_col = fallback_bg if fallback_bg and fallback_bg != "transparent" else "#FFFFFF"
                bg = Image.new("RGB", rgba.size, bg_col)
                bg.paste(rgba, mask=rgba.split()[3])
                out_img = bg
            else:
                out_img = img.convert("RGB")
            out_img.save(stage_path, format="JPEG", dpi=(dpi, dpi), quality=95)
        elif fmt == "webp":
            out_img = img.convert("RGBA" if transparent else "RGB")
            out_img.save(stage_path, format="WEBP", quality=95, method=4)
        else:
            img.save(stage_path, format=fmt.upper(), dpi=(dpi, dpi))


def export(
    path: str | os.PathLike[str],
    fig: Any = None,
    dpi: int = 300,
    transparent: bool = False,
    *,
    overwrite: bool = True,
) -> Path:
    """Export an existing visualization to an image, vector document, or HTML file.

    Does not automatically alter, restyle, or beautify ``fig``.

    Parameters
    ----------
    path:
        Destination file path (``str`` or ``pathlib.Path``). The output format is
        inferred from the file extension (e.g. ``.png``, ``.jpg``, ``.jpeg``,
        ``.svg``, ``.pdf``, ``.html``, ``.webp``).
    fig:
        Optional chart, figure, axes, or visualization object from a supported
        library. When ``None``, exports the active Matplotlib figure if one exists.
    dpi:
        Raster resolution in dots per inch (default ``300``, valid ``1..2400``).
    transparent:
        When ``True``, export with a transparent background for compatible formats
        (``png``, ``svg``, ``pdf``, ``webp``). Rejected for ``jpg``/``jpeg``/``html``.
    overwrite:
        Whether an existing file at ``path`` may be overwritten (default ``True``).

    Returns
    -------
    pathlib.Path
        The exported file path.
    """
    if not isinstance(overwrite, bool):
        raise InvalidExportOptionError("`overwrite` must be a boolean (True or False).")

    dest, fmt = validate_destination(path, overwrite=overwrite)
    clean_dpi, clean_transparent, _ = validate_export_options(
        fmt, dpi=dpi, transparent=transparent, overwrite=overwrite
    )

    resolved = resolve_active_chart() if fig is None else fig
    adapter = select_adapter(resolved, get_adapters())

    if not adapter.supports_export_format(fmt):
        raise UnsupportedFormatError(
            f"Backend '{adapter.name}' does not support exporting to '.{fmt}'. "
            f"Supported formats for '{adapter.name}': "
            f"{', '.join(adapter.export_formats) or 'none'}."
        )

    def _run_adapter_export(stage_path: Path) -> None:
        adapter.export(
            resolved,
            stage_path,
            fmt,
            dpi=clean_dpi,
            transparent=clean_transparent,
        )

    return atomic_export_write(dest, fmt, _run_adapter_export)
