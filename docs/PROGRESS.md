# SatyArt Development Progress

## Current Status
- **Active Milestone:** Milestone 8 — Export Engine (`satyart.export()`) & `0.1.0` Release Readiness Complete (Not Published to PyPI)
- **Test Status:**
  - Python `3.12.16` (`satyart-py312` with all 16 visualization ecosystems): **54 passed, 0 skipped, 0 failed**
  - Python `3.14.10` (base environment): **48 passed, 6 skipped (optional uninstalled packages on base Py 3.14), 0 failed**; isolated Python `3.14.10` `venv` probe verified all 6 optional packages pass `tests/test_live_optional_ecosystems.py` (**8/8**)
  - Built wheel (`satyart-0.1.0-py3-none-any.whl`, `1,333,678` bytes, `46` files with PEP 639 `.dist-info/licenses/`) + source distribution (`satyart-0.1.0.tar.gz`, `1,337,826` bytes, `64` entries): `python -m build` (zero license deprecation warnings) & `twine check` **PASSED**; `pip check` & `pip-audit` (`pypi` + `osv`) clean (`0` vulnerabilities across Py 3.12 & Py 3.14); clean `--no-deps` `venv` verified `Metadata-Version: 2.4`, `License-Expression: MIT`, `5` license files, `18` font files/notices, and zero heavy imports.
- **Public API:** `satyart.beautify(target=None, style="normal")` and `satyart.export(path, fig=None, dpi=300, transparent=False, *, overwrite=True)` supporting `"normal"` (Botanical Terracotta, default) and `"premium"` (Premium Editorial, free). See [API.md](API.md) and [EXPORT_COMPATIBILITY.md](EXPORT_COMPATIBILITY.md).

## Completed Milestones
- [x] **Milestone 1–6 — Initial Dual-Batch Architecture & Cross-Ecosystem Verification:** Core detection, lazy imports, 7 adapters spanning 16 ecosystems, data integrity, idempotency, wheel verification.
- [x] **Design Explorations V1 & V2 (Impeccable Craft Upgrade):** Audited V1 galleries, preserved approved `Premium Editorial`, executed 5 standalone V2 visual directions (`references/design-exploration-v2/`), and received approval for **`normal` = Botanical Terracotta** and **`premium` = Premium Editorial**.
- [x] **Milestone 7 — Approved Dual-Style Production Implementation & Audit:**
  - Centralized `NORMAL_TOKENS` & `PREMIUM_TOKENS` in `src/satyart/design/tokens.py`, bidirectional style-aware cycle/colormap mapping in `src/satyart/design/palette.py`, and lazy cross-platform OFL-1.1 bundled font registration (`DM Sans`, `Lora`, `Inter`) in `src/satyart/design/typography.py`.
  - Upgraded `MatplotlibAdapter` with weakref-safe directional outer-corner bar clipping (eliminating baseline notches and figure memory leaks), strictly bounded 0–100/0–1 gauge tracks for `normal`, editorial `#181A20` top rules & value annotations for `premium`, `TwoSlopeNorm(vcenter=0)` diverging heatmap handling (`coolwarm`, `center=0`), and safe clean switching (`normal <-> premium`).
  - Upgraded `PlotlyAdapter`, `AltairAdapter`, `BokehAdapter`, `PyEChartsAdapter`, `HoloViewsAdapter`, and `PlotnineAdapter` for both styles, idempotency, and bidirectional switching.
  - Regenerated all before/normal/premium/comparison showcases under `examples/output/` via public `satyart.beautify()` and visually inspected all outputs, including final refinements for non-muddy overlapping area fills (`resolve_area_fill_spec` / `blend_hex`), non-duplicating continuous numerical heatmap colorbars, compact-figure legend readability/spacing, and circular donut legend markers where supported.
  - Cleaned rejected experimental artifacts, audited licensing (`THIRD_PARTY_NOTICES.md`, `OFL-*.txt`) and security, updated all project docs, and verified tests & wheel builds.

- [x] **Milestone 8 — Final Export Engine (`satyart.export()`) & Release Readiness (`0.1.0`):**
  - Implemented centralized export validation, atomic staging writes (`os.replace`), output format verification, raster conversion helpers, and actionable exceptions (`ExportError` hierarchy) in `src/satyart/export.py` and `src/satyart/exceptions.py`.
  - Implemented export support across all 7 backend adapters (`Matplotlib`, `Plotly` + offline HTML/`kaleido`, `Altair`/`Polars` + `vl-convert-python`, `Bokeh` + offline HTML/`selenium`, `PyECharts` HTML, `Plotnine`, `HoloViews`/`hvPlot`).
  - Synced detached GeoPandas choropleth colorbars with SatyArt `satyart_normal` / `satyart_premium` colormaps in `MatplotlibAdapter`.
  - Generated 18 visual export showcases (`examples/output/exports/{normal,premium,interactive}/`) across `PNG`, `PDF`, `SVG`, `HTML` (including `transparent=True`), visually verified raster outputs and file headers.
  - Updated `pyproject.toml` (PEP 639 SPDX `license = "MIT"` + `license-files`), built `dist/satyart-0.1.0-py3-none-any.whl` and `dist/satyart-0.1.0.tar.gz`, verified `twine check` (`PASSED`), ran `pip check` + `pip-audit` (`pypi` and `osv` clean across both Python `3.12.16` and `3.14.10`), verified clean-venv installations, and added [API.md](API.md), [EXPORT_COMPATIBILITY.md](EXPORT_COMPATIBILITY.md), [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md), and [CHANGELOG.md](../CHANGELOG.md).

## Release Guardrail
- Ready for tagging/publishing only when explicitly requested by the user (currently **NOT** published to PyPI or TestPyPI; repository remains private).
