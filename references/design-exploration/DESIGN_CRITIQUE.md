# SatyArt — Phase 1 Visual Design Critique (Impeccable Audit)

> **Scope & Provenance Note:** Impeccable's automated DOM scanner (`impeccable detect`) targets live web DOM/CSS. Because SatyArt renders Python data visualizations to static/vector figures (`matplotlib`, `plotly`, `altair`, etc.), this critique applies Impeccable's **Visual Critique, Typography (`typeset`), Color (`colorize`), Layout (`layout`), and Polish (`polish`)** rubrics directly to the inspected rendered PNG galleries:
> - Master Reference: `references/satyart-reference.png`
> - Current Production Renders: `examples/output/after_gallery.png`, `examples/output/statistical_after.png`, `examples/output/relationship_matrix_after.png`, `examples/output/advanced_combined_after.png`
> - Aesthetic Inspiration Benchmark: [LS Graphics Charts](https://www.ls.graphics/products/charts) (clean card framing, restrained geometric clarity, crisp typographic hierarchy, balanced whitespace, refined micro-geometry).

---

## Executive Visual Verdict

SatyArt's current output successfully removes generic Matplotlib/Seaborn defaults (heavy box borders, default `tab10` colors, dense grid boxes, clunky ticks) and establishes a recognizable 4-color core palette (`#7959F5`, `#19BFAE`, `#E9B92F`, `#F77E70`). However, comparing the current rendered PNGs against `satyart-reference.png` and contemporary design benchmarks exposes **geometry artifacts, weak typographic hierarchy, awkward legend framing, uneven alignment, and unpolished specialty chart details** that prevent the charts from feeling truly bespoke and publication/product-grade.

---

## Detailed Findings by Priority (`P0`–`P3`)

### P1 — High Impact Visual Defects

1. **Bar Baseline Notches (Geometry Defect)**
   - *Observed in:* `after_gallery.png` (`Vertical bar`, `Horizontal bar`, `Grouped bar`).
   - *Issue:* Applying a uniform corner radius to all 4 sides (`rx=ry`) creates visible white triangular notches where rounded bottom corners meet the `y = 0` baseline (and where rounded left corners meet the category axis in horizontal bars).
   - *Fix:* Round **only the outer/terminal ends** (top-left & top-right for positive vertical bars, bottom corners for negative bars; right corners for positive horizontal bars) so bars sit flush on a crisp baseline, matching modern chart geometry cleanly.

2. **Flat Header Hierarchy & Unanchored Alignment**
   - *Observed in:* `after_gallery.png`, `statistical_after.png`, `relationship_matrix_after.png`.
   - *Issue:* Each chart relies on a single bold title (`15pt`) placed close to the top `100` gridline (`y=1.02`) with zero subtitle/unit context or breathing room. Furthermore, in `Donut`, the title is anchored to the shrunken square axes (`x=0.0`) rather than aligned with the left grid column—making the middle chart's title visibly indented compared to `Vertical bar` and `Heatmap`.
   - *Fix:* Establish an explicit two-tier header (confident title + muted subtitle/unit/scope context), consistent left-edge optical alignment across all subplots (including Donut), subtle outer card framing or clean baseline separation, and generous header-to-plot breathing room (`more space above heading than below, and clear gap before top gridline`).

3. **Clunky Default Legend Handles & Cramped Tick Gap**
   - *Observed in:* `after_gallery.png` (`Line`, `Area`, `Donut`, `Scatter`, `Grouped bar`, `Stacked bar`), `relationship_matrix_after.png` (`Stacked area`).
   - *Issue:* Matplotlib draws wide flat rectangles for bar/donut legends and wide horizontal dashes for lines, sitting too close below the x-axis category labels (`Jan–Jun`). In `Stacked area`, the legend sits inside the upper-left plot area (`loc="upper left"`), crowding the `80` gridline and y-tick label.
   - *Fix:* Use compact circular dot swatches (or short rounded pills), consistent horizontal spacing, adequate vertical separation below x-axis ticks (or clean top-right alignment where appropriate), and avoid floating legends overlapping data/ticks.

### P2 — Medium Impact Craft & Polish Gaps

4. **Heatmap Cell Geometry, X-Axis Placement, and Color Legend**
   - *Observed in:* `after_gallery.png` (`Heatmap`), `relationship_matrix_after.png` (`Correlation matrix`, `Confusion matrix`).
   - *Issue:* `Heatmap` puts `Mon–Sun` labels at the bottom instead of the top header (as in `satyart-reference.png`), uses sharp square cells without rounded pill corners (`rx=3..4px`), and lacks a discrete/clean scale bar (`Low → High`). In `Correlation matrix`, Seaborn's diverging `coolwarm` red/blue palette clashes with SatyArt's violet/teal/coral identity.
   - *Fix:* Place day/column labels cleanly, give matrix cells soft rounded corners with crisp white gutters, harmonize diverging/sequential heatmaps with SatyArt tones, and add a clean horizontal `Low → High` pill scale bar or refined colorbar.

5. **Line, Area & Scatter Marker Refinement**
   - *Observed in:* `after_gallery.png` (`Line`, `Area`, `Scatter`).
   - *Issue:* In `Line`, Series A has solid dots while Series B is a bare line (`2.5px`) with no subtle marker cue or contrast separation; in `Area`, flat uniform fill opacity looks somewhat washed out without a vertical gradient fade or marker halo; in `Scatter`, purple (`#7959F5`) and teal (`#19BFAE`) dots blend slightly at overlap zones without crisp white stroke separation.
   - *Fix:* Add crisp white (`#FFFFFF`) stroke halos around scatter and line markers so overlapping points remain separable, add subtle multi-series distinction (secondary open/haloed dots or differentiated stroke), and use smooth vertical alpha gradients on Area fills fading toward `#FFFFFF` at the baseline.

6. **WCAG Contrast & Gold (`#E9B92F`) Legibility**
   - *Observed in:* `after_gallery.png` (`Stacked bar` / `Donut`), `statistical_after.png` (`Box`, `Violin`).
   - *Issue:* Gold (`#E9B92F`) has low luminance contrast (~1.77:1 against `#FFFFFF`), so thin strokes, text, or small markers in raw `#E9B92F` struggle visually; secondary labels in `#596174` are accessible (~6.2:1 on white), while gridlines (`#E5E7EF`) sometimes vanish or compete with zero baselines.
   - *Fix:* Differentiate **baseline (`y=0`)** slightly stronger than minor horizontal gridlines, keep fills vibrant while giving gold/warm accents crisp white borders or deeper text/stroke shades (`#B8860B` / `#C48F12`) whenever used for lines/labels, and ensure all text meets ≥4.5:1 contrast.

### P3 — Complex/Specialty Polish & Edge-Case Readiness

7. **3D Axis Spine Weight & Subplots Edge Cases**
   - *Observed in:* `advanced_combined_after.png` (`3D scatter`, `3D wireframe`, `Multi-panel`).
   - *Issue:* 3D plots retain heavy black axes against airy light panes; long category labels, negative values (divergence below zero baseline), and multi-series (>4 categories) need deliberate handling across typography, spacing, and baseline treatment.
   - *Fix:* Validate any new visual direction against realistic labels, multi-series palettes, and clean baseline hierarchy.

---

## Impeccable Visual Audit Summary (Adapted for Rendered Charts)

| Dimension | Current Score (/4) | Primary Finding |
|---|---:|---|
| Typography & Hierarchy | 2 / 4 | Single-level titles, tight header-to-grid gap, misaligned Donut title, no tabular/unit pairing |
| Color Harmony & Contrast | 3 / 4 | Signature `#7959F5`/`#19BFAE` identity works well; raw `#E9B92F` strokes lack contrast, `coolwarm` unharmonized |
| Layout, Spacing & Alignment | 2 / 4 | Tight legend-to-axis spacing, inconsistent Donut title inset, missing card/grid rhythm |
| Chart Geometry & Polish | 2 / 4 | Bottom bar corner notches, unrounded heatmap cells, plain line/scatter overlap, flat area fills |
| Visual Identity & Restraint | 3 / 4 | Recognizably clean and free of Matplotlib box clutter, ready to level up toward LS Graphics / editorial finish |

---

## Phase 2 Exploration Plan (3 Distinct Directions)

Using **identical datasets** across all 9 master charts (`Vertical bar`, `Horizontal bar`, `Line`, `Area`, `Donut`, `Scatter`, `Heatmap`, `Grouped bar`, `Stacked bar`), we will generate three contrasting visual directions under `references/design-exploration/`:

1. **Direction 1 — Refined Signature (`direction_1_refined_signature.png`)**: Elevates SatyArt's existing `#7959F5` / `#19BFAE` / `#E9B92F` / `#F77E70` identity on a subtle `#F4F6FA` canvas with crisp white (`#FFFFFF`) rounded cards, `Segoe UI` Semibold/Regular hierarchy, top-only rounded bar caps, white-haloed markers, gradient area fills, top-labeled rounded heatmap pills + `Low → High` scale, and dot-swatch bottom legends.
2. **Direction 2 — Premium Editorial (`direction_2_premium_editorial.png`)**: Publication-grade editorial aesthetic inspired by *Financial Times* / *The Economist* print-digital systems—warm alabaster paper (`#FAF9F5`) with `#FFFFFF` crisp figure plates, `Georgia Pro` editorial serif headlines paired with `Arial Nova` sans-serif tabular ticks & direct annotations, restrained deep-indigo / sage-teal / ochre / terracotta palette (`#3E389B`, `#0E8F7F`, `#C88A1E`, `#D95D4E`), micro-radius (`1.5px`) precision bars, ultra-fine horizontal rules (`#E6E3DA`) with anchored ink baseline (`#9E9B90`), and generous whitespace.
3. **Direction 3 — Modern Analytics (`direction_3_modern_analytics.png`)**: Contemporary product-analytics / LS Graphics SaaS UI aesthetic—cool slate backdrop (`#F1F5F9`) with elevated crisp cards (`#FFFFFF`, `1px` `#E2E8F0` border), `Arial Nova` geometric-grotesque typography with header KPI/unit summary pills, electric indigo-violet + cyan-emerald + amber + rose palette (`#5B4EF5`, `#06B6D4`, `#F59E0B`, `#F43F5E`), compact top-aligned dot legends, capsule/pill stacked segments, soft layered vertical area gradient, and clean center KPI Donut.
