# SatyArt Master Design Specification

SatyArt defines exactly **two cohesive built-in visual styles**, selectable cleanly through `satyart.beautify(target=None, style="normal")`. Both styles are completely free and offline.

---

## 1. Style Overview

| Aspect | `normal` (**Botanical Terracotta**, Default) | `premium` (**Premium Editorial**, Free Built-in) |
|---|---|---|
| **Reference Gallery** | [direction_3_botanical_terracotta.png](design-exploration-v2/direction_3_botanical_terracotta.png) | [direction_2_premium_editorial.png](design-exploration/direction_2_premium_editorial.png) |
| **Visual Voice** | Organic, standalone mineral print clarity | Publication-grade serif & ink restraint |
| **Figure Background** | `#FAF8F4` (Warm Linen) | `#F5F3ED` (Warm Ivory Paper) |
| **Axes Surface** | `#FAF8F4` (Warm Linen) | `#FFFEFB` (Crisp Editorial Plate) |
| **Top Accent Rule** | None (`top_accent_rule=False`) | `#181A20` crisp horizontal rule (`1.35 pt`) |
| **Gridlines** | `#E6E0D6`, dotted (`:`), `0.95 pt` | `#EAE6DC`, dotted (`:`), `0.95 pt` |
| **Zero Baseline** | `#8C8478` (`1.05 pt`) | `#8E897C` (`1.10 pt`) |
| **Primary / Text Ink** | `#1D1B18` (title), `#4E483F` (ticks/body), `#6B645A` (muted) | `#181A20` (title), `#524F47` (ticks/body), `#757168` (muted) |

---

## 2. Color Palettes & Heatmaps

### 2.1 `normal` — Botanical Terracotta
- **Core 4 Series:**
  1. Burnt Terracotta: `#C85032`
  2. Forest Pine: `#1F6E58`
  3. Honey Saffron: `#D99B26`
  4. Aubergine Slate: `#5C4D7D`
- **Extended Series (5–8):** `#3B6D8C`, `#B86B35`, `#5D8256`, `#A84A5C`
- **Sequential Heatmap Ramp (5 stops Low → High):** `#F6EEE3` → `#F0D1AE` → `#E59D70` → `#D96B43` → `#AE4322`
- **Diverging Palette (`center=0`):** `#C85032` ↔ `#FAF8F4` ↔ `#1F6E58`
- **Bounded Scale Track Fill (strictly bounded 0–100 / 0–1 scales only):** `#EFEBE2`
- **Area Fill Alpha:** `0.20` (`area_fill_primary = #EFE3DA`)

### 2.2 `premium` — Premium Editorial
- **Core 4 Series:**
  1. Indigo: `#3C3499`
  2. Teal: `#0E8B7A`
  3. Gold: `#C88919`
  4. Coral: `#CC5547`
- **Extended Series (5–8):** `#3D6B99`, `#7A3E65`, `#6D7D36`, `#8C5638`
- **Sequential Heatmap Ramp (5 stops Low → High):** `#F3F0E8` → `#D6D1EB` → `#A197D1` → `#6C60B5` → `#3C3499`
- **Diverging Palette (`center=0`):** `#CC5547` ↔ `#F5F3ED` ↔ `#0E8B7A`
- **Area Fill Alpha:** `0.18` (`area_fill_primary = #E6E4F2`)

---

## 3. Typography & Bundled Fonts (`OFL-1.1`)

Bundled static `.ttf` fonts under `src/satyart/fonts/` ensure identical cross-platform rendering with zero runtime network downloads and automatic Unicode fallback (`DejaVu Sans` / `DejaVu Serif`):

| Style | Title Stack (Matplotlib / Web) | Body & Tick Stack (Matplotlib / Web) | Title Weight | Sizes (pt) |
|---|---|---|---|---|
| `normal` | `DM Sans` (`DMSans-{400,500,600,700}.ttf`) + fallbacks | `DM Sans` + fallbacks | `bold` | Title `13.5`, Donut center `15.5`, Label `9.4`, Legend `8.8`, Tick `8.6` |
| `premium` | `Lora` (`Lora-{400,500,600,700}.ttf`), `Georgia Pro`, `Georgia`, `DejaVu Serif` | `Inter` (`Inter-{400,500,600,700}.ttf`), `Arial Nova`, `Segoe UI`, `DejaVu Sans` | `bold` | Title `13.5`, Donut center `15.5`, Label `9.2`, Legend `8.6`, Tick `8.5` |

---

## 4. Chart Geometry & Behavioral Rules

- **Directional Bar Corners (Zero Baseline Notches):** Non-stacked, non-histogram bars round **outer terminal corners only** (`3.5 pt` for `normal`, `1.5 pt` for `premium`): top corners on positive vertical bars, bottom corners on negative vertical bars, right corners on positive horizontal bars, left corners on negative horizontal bars.
- **Stacked Bars & Histograms:** Crisp square corners (`0 pt`) with subtle `surface` separators (`1.2–1.3 pt`) so segments stack flush and clearly.
- **Horizontal Gauge Tracks (`normal` only):** Applied only when the chart clearly encodes a bounded `0–100` or `0–1` range (explicit bounds/ticks or percentage/score/index semantics). Unbounded counts/revenue quantities never receive fabricated gauge tracks.
- **Line & Area Strokes:** `2.3 pt` (`normal`) / `2.1 pt` (`premium`), round caps/joins, surface-haloed circular dot markers on marked/discrete series (`1.4–1.5 pt` edge), exact unmodified data segments (zero artificial smoothing). Overlapping non-stacked area series use clean surface-blended washes (`blend_hex` / `0.85` shield opacity via `resolve_area_fill_spec`) with curve strokes kept above fills (`zorder >= 2.6`) so overlapping colors never turn muddy, while stacked area bands keep crisp `0.84` solid fills and `surface` separators.
- **Direct Annotations:**
  - `premium`: adds direct value labels on uncluttered horizontal bars, peak callout on uncluttered single-series vertical bars, and direct end-of-line series labels when multiple labeled curves have no explicit legend box.
  - `normal`: keeps bar tops/ends clean and supports clean non-overlapping direct end-of-line series labels when no legend box is present.
- **Scatter:** Circular points with crisp `surface`-colored halo strokes (`54 pt²` `normal`, `46 pt²` `premium`) preserving numeric color arrays when mapped.
- **Donut / Pie:** Donut ring ratio `0.31` (`normal`) / `0.27` (`premium`), separated by `2.4 pt` `surface`-colored wedge borders, with bold title-font center metrics and circular dot legend swatches (`Circle` / `symbolType="circle"` / `"circle"` icon) where supported natively.
- **Legends & Compact Figures:** Borderless legends with calibrated handle-to-text, column, row spacing, and compact-figure sizing rules (`< 5.6 in` width or `< 3.9 in` height) to avoid crowding or clipping.
- **Heatmap & Diverging Correlation:** Smooth sequential ramps (`normal` terracotta / `premium` indigo) and diverging maps with the neutral stop positioned using the existing normalization, paired with `surface`-colored cell gutters (`2.0 pt`), luminance-aware cell text contrast (`#FFFFFF` vs dark ink), and a single clean borderless colorbar on continuous numerical heatmaps without duplicating existing user/Seaborn colorbars.
