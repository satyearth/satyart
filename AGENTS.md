# SatyArt Engineering Guide

## Project Identity

- Package: `satyart` (`0.2.0`) — "One Line. Beautiful Charts."
- Mission: Beautify existing charts across Python visualization ecosystems without changing data or analytical meaning.
- Public API: only `satyart.beautify(target=None, style="normal")` and `satyart.__version__`.
- `satyart.export()` was removed in 0.2.0. Users save charts with their plotting library's native functionality.
- Always use `import satyart` without aliases.
- Only two free built-in styles: `"normal"` and `"premium"`.

## Design Source of Truth

Follow `references/DESIGN_SPEC.md` and the approved previews:

- Normal (Botanical Terracotta): `#FAF8F4`, `#C85032`, `#1F6E58`, `#D99B26`, `#5C4D7D`, DM Sans.
- Premium (Premium Editorial): `#F5F3ED`, `#FFFEFB`, `#3C3499`, `#0E8B7A`, `#C88919`, `#CC5547`, Lora headings, Inter body.

## Architecture

- `src/satyart/core.py`: public `beautify` entry point.
- `src/satyart/detection.py`: safe backend and target detection.
- `src/satyart/exceptions.py`: actionable beautification exceptions.
- `src/satyart/design/`: centralized dual-style tokens, palettes, and typography.
- `src/satyart/fonts/`: bundled OFL-1.1 static fonts and notices.
- `src/satyart/adapters/`: backend adapter interface and implementations.
- `src/satyart/styling/`: chart classification and style tracking.

Core imports remain dependency-free. Plotting libraries and Matplotlib font registration are loaded lazily only when needed.

## Required Behavior

- Preserve chart data, axis scales, labels, chart types, semantic user colors, and interactivity.
- Support Matplotlib, Seaborn, Pandas, Plotly, Plotly Express, Altair, Bokeh, PyECharts, Plotnine, HoloViews, hvPlot, Polars, GeoPandas, NetworkX, Yellowbrick, and Missingno.
- Repeated beautification is idempotent.
- Normal and Premium switching removes stale helper artists and never duplicates legends, lines, tracks, or labels.
- Do not mutate global Matplotlib configuration or IPython configuration.
- Active Matplotlib detection applies only to open, registered pyplot figures.
- Explicit targets are required for non-Matplotlib backends.
- Closed figures raise `NoActiveChartError` with a beginner-friendly explanation.
- No telemetry, network calls, API keys, runtime font downloads, paid features, or additional public APIs.

## Development Workflow

1. Read `docs/BLUEPRINT.md` and `docs/COMPATIBILITY.md`.
2. Make surgical changes that preserve existing behavior.
3. Run `python -m pytest`.
4. Run the relevant lint/type checks available in the repository.
5. Update directly related documentation and changelog entries.
6. Verify package metadata, bundled fonts/licenses, clean installation, and release distributions.

## Git and Security

- Work directly on `main`; do not create unnecessary branches or pull requests.
- Never force-push or publish to PyPI unless explicitly instructed.
- Do not commit credentials, `.env` files, personal paths, virtual environments, caches, or build artifacts.
- Scan tracked files before push.
