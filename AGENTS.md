# AGENTS.md — SatyArt Engineering Guide

## Project Identity
- **Package:** `satyart` (`0.1.0`) — *"One Line. Beautiful Charts."*
- **Mission:** Universal Python chart beautification library transforming existing charts across Python plotting ecosystems into consistent, cohesive standalone charts without altering underlying data or analytical meaning.
- **Public API (Strict):**
  - `satyart.beautify(target=None, style="normal")` — implemented (`"normal"` default; `"premium"` free built-in alternative).
  - `satyart.export(path, fig=None, dpi=300, transparent=False, *, overwrite=True)` — implemented (`png`, `jpg`, `jpeg`, `svg`, `pdf`, `html`, `webp`).
  - Always use `import satyart` (no aliases) in documentation, examples, and tests.
  - Strictly two built-in styles (`"normal"` and `"premium"`). Both are completely free. Do not expose additional styles (`signature`, `editorial`, etc.), custom theme builders, subscriptions, telemetry, cloud calls, or runtime font downloads.

## Master Design Source of Truth
- Follow [references/DESIGN_SPEC.md](references/DESIGN_SPEC.md), backed by:
  - **`normal` (default — Botanical Terracotta):** [references/design-exploration-v2/direction_3_botanical_terracotta.png](references/design-exploration-v2/direction_3_botanical_terracotta.png)
    - Ground/Surface `#FAF8F4`, Burnt Terracotta `#C85032`, Forest Pine `#1F6E58`, Honey Saffron `#D99B26`, Aubergine `#5C4D7D`, `DM Sans` typography, subtle dotted gridlines `#E6E0D6`, baseline `#8C8478`.
  - **`premium` (free — Premium Editorial):** [references/design-exploration/direction_2_premium_editorial.png](references/design-exploration/direction_2_premium_editorial.png)
    - Paper Ground `#F5F3ED`, Plate Surface `#FFFEFB`, Indigo `#3C3499`, Teal `#0E8B7A`, Gold `#C88919`, Coral `#CC5547`, `Lora` serif titles + `Inter` sans body, `#181A20` top accent rule, subtle dotted gridlines `#EAE6DC`, baseline `#8E897C`.

## Architecture Rules
- **Source Layout (`src/`):**
  - `src/satyart/core.py` — `beautify` and `export` core entry points.
  - `src/satyart/export.py` — centralized export validation, atomic staging writes (`os.replace`), integrity checks, and Raster conversion helper.
  - `src/satyart/detection.py` — safe backend & chart target detection (no blind object scanning).
  - `src/satyart/exceptions.py` — actionable exceptions (`SatyArtError`, `NoActiveChartError`, `EmptyChartError`, `UnsupportedChartError`, `BackendUnavailableError`, `InvalidStyleError`, `ExportError`, `InvalidDestinationError`, `DestinationExistsError`, `UnsupportedFormatError`, `InvalidExportOptionError`, `MissingExportDependencyError`).
  - `src/satyart/design/` — centralized dual-style definitions in `tokens.py`, `palette.py`, `typography.py`.
  - `src/satyart/fonts/` — bundled OFL-1.1 static `.ttf` fonts (`DM Sans`, `Lora`, `Inter`) + license files.
  - `src/satyart/adapters/` — shared `BackendAdapter` interface + `matplotlib.py`, `plotly.py`, `altair.py`, `bokeh.py`, `pyecharts.py`, `holoviews.py`, `plotnine.py`.
  - `src/satyart/styling/` — shared chart-classification helpers and `BeautifiedRegistry` style tracking.
- **Lazy Imports & Optional Dependencies:**
  - Core package requires **zero** heavy plotting dependencies at import time (pure Python + `typing`).
  - All visualization backends and Matplotlib bundled font registrations run lazily inside adapters when needed.
- **Idempotency & Bidirectional Style Switching:**
  - Repeated `satyart.beautify(fig, style=...)` calls MUST be idempotent.
  - Switching `normal -> premium` and `premium -> normal` cleanly updates colors, typography, rules, and helper artists without duplicating labels, lines, tracks, or legends.
- **Data Integrity:**
  - Never alter data arrays, bar heights, line coordinates, scatter points, heatmap values, category ordering, error bars, axis scales (e.g. log), or semantic user colors. Never fabricate subtitles, units, statistics, or artificial gauge tracks on unbounded scales.

## Development & Verification Workflow
1. Check [docs/BLUEPRINT.md](docs/BLUEPRINT.md) and [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md) before modifying code.
2. Run `pytest` after changes (`python -m pytest`).
3. Never claim compatibility for any library or chart type without verified tests or explicit inspection of limitations documented in `docs/COMPATIBILITY.md`.
4. Update `docs/COMPATIBILITY.md`, `docs/EXPORT_COMPATIBILITY.md`, `docs/BLUEPRINT.md`, `references/DESIGN_SPEC.md`, `README.md`, `CHANGELOG.md`, and `AGENTS.md` whenever supported behavior, tests, or APIs change.

## Git & Security Workflow
- **Branch:** Work directly on `main` (`origin`: `https://github.com/satyearth/satyart.git`). Do not create unnecessary branches or pull requests.
- **Safety:** Never force-push (`git push --force` is forbidden). Never publish to PyPI unless explicitly instructed.
- **Pre-Push Security Check:** Verify `git status` and scan tracked files to ensure zero credentials, `.env` files, personal secrets, machine paths, virtual environments, caches, or build artifacts (`dist/`, `build/`, `*.egg-info/`) are included.
