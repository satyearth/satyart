# AGENTS.md — SatyArt Engineering Guide

## Project Identity
- **Package:** `satyart` (`0.1.0`) — *"One Line. Beautiful Charts."*
- **Mission:** Universal Python chart beautification library transforming existing charts across Python plotting ecosystems into one consistent signature visual style without altering underlying data or analytical meaning.
- **Public API (Strict):**
  - `satyart.beautify(target=None)` — currently implemented.
  - `satyart.export(...)` — **DO NOT implement yet** (future milestone).
  - Always use `import satyart` (no aliases) in documentation, examples, and tests.
  - No multiple themes, theme selectors, global telemetry, cloud calls, or external APIs.

## Master Design Source of Truth
- Always follow [references/DESIGN_SPEC.md](references/DESIGN_SPEC.md), extracted from `references/satyart-reference.svg` and `references/satyart-reference.png`.
- Core palette: `#7959F5` (Purple), `#19BFAE` (Teal), `#E9B92F` (Gold), `#F77E70` (Coral).
- Surfaces: `#FFFFFF` chart surface, `#E5E7EF` subtle horizontal gridlines, `#202438` primary text, `#596174` secondary text.

## Architecture Rules
- **Source Layout (`src/`):**
  - `src/satyart/core.py` — `beautify()` public entry point and orchestration pipeline.
  - `src/satyart/detection.py` — safe backend & chart target detection (no blind object scanning).
  - `src/satyart/exceptions.py` — clear, actionable exception hierarchy (`SatyArtError`, `NoActiveChartError`, `UnsupportedChartError`, etc.).
  - `src/satyart/design/` — `tokens.py`, `palette.py`, `typography.py`.
  - `src/satyart/adapters/` — `base.py` + backend-specific adapters (`matplotlib.py`, `plotly.py`, `altair.py`, `bokeh.py`, `pyecharts.py`, `holoviews.py`, `plotnine.py`).
  - `src/satyart/styling/` — shared chart-classification and color-mapping helpers.
- **Lazy Imports & Optional Dependencies:**
  - Core package requires **zero** heavy plotting dependencies at import time (pure Python + `typing`).
  - All visualization backends are imported lazily inside detection/adapters when needed.
- **Idempotency:**
  - Repeated calls to `satyart.beautify(fig)` MUST be idempotent: tag beautified objects (e.g., `_satyart_beautified`) and never progressively shrink padding, duplicate elements, or distort geometry/colors.
- **Data Integrity:**
  - Never alter data arrays, bar heights, line coordinates, scatter points, heatmap values, category ordering, error bars, axis scales (e.g. log), or explicit semantic user colors (like positive/negative encodings or explicit colormaps when semantically bound unless default styling applies).

## Development & Verification Workflow
1. Check `docs/PROGRESS.md` and `docs/BLUEPRINT.md` before modifying code.
2. Run `pytest` after every milestone (`python -m pytest`).
3. Never claim compatibility for any library or chart type without verified tests or explicit inspection of limitations documented in `docs/COMPATIBILITY.md`.
4. Update `docs/PROGRESS.md`, `docs/COMPATIBILITY.md`, `docs/BLUEPRINT.md`, and `AGENTS.md` whenever milestones, tests, or supported backends change.

## Git & Security Workflow
- **Branch:** Work directly on `main` (`origin`: `https://github.com/satyearth/satyart.git`). Do not create unnecessary branches or pull requests.
- **Safety:** Never force-push (`git push --force` is forbidden). Never publish to PyPI unless explicitly instructed.
- **Pre-Push Security Check:** Before every push, verify `git status` and scan staged files to ensure zero credentials, `.env` files, API keys, private keys, virtual environments, caches, or build artifacts (`dist/`, `build/`, `*.egg-info/`) are included.
- **Repository Visibility:** Keep the repository private.
