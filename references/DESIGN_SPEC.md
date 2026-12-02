# SatyArt Master Design Specification

Extracted directly from `references/satyart-reference.svg` and visually verified against `references/satyart-reference.png` (which correspond to the 9 master charts in the Figma reference gallery `SatyArt / Signature chart gallery`).

---

## 1. Color System

### 1.1 Surfaces & Chrome
| Token | Hex | Usage |
|---|---|---|
| `gallery_bg` | `#F5F6FA` | Outer showcase canvas background (reference gallery surround) |
| `surface` | `#FFFFFF` | Primary chart figure / axes background |
| `gridline` | `#E5E7EF` | Horizontal gridlines and baseline (`1 px` solid) |
| `text_primary` | `#202438` | Chart titles, donut center summary metric, high-emphasis text |
| `text_secondary` | `#596174` | Subtitles, axis tick labels, axis titles, legend labels, direct value labels |

### 1.2 Categorical Series Palette
Core 4 signature colors (from design system & master reference):
1. **Purple (Primary):** `#7959F5`
2. **Teal (Secondary):** `#19BFAE`
3. **Gold (Tertiary):** `#E9B92F`
4. **Coral (Quaternary):** `#F77E70`

Extended categorical colors (harmonized saturation/luminance for >4 series):
5. **Sky Blue:** `#4E8DF5`
6. **Orchid:** `#B565F7`
7. **Amber:** `#F2994A`
8. **Cerulean:** `#2D9CDB`

### 1.3 Area & Tint Tokens
- **Primary Area Fill:** `#E4DEFF` (equivalent to `#7959F5` at `0.20` alpha over `#FFFFFF`; general multi-series area fill alpha = `0.20`).

### 1.4 Sequential Heatmap Scale (Low → High)
5-stop purple luminance ramp extracted from Heatmap cells & legend pills:
1. `#F0EBFF` (0.00 — Low)
2. `#D8CCFF` (0.25)
3. `#B39DFF` (0.50)
4. `#9478FA` (0.75)
5. `#7959F5` (1.00 — High)

### 1.5 Semantic & Diverging Helpers (Preserved When User/Data Encodes Meaning)
- Positive / Negative semantic defaults (when diverging or explicitly needed without overriding user colors): `#19BFAE` (positive) / `#F77E70` (negative), diverging midpoint `#F5F6FA`.

---

## 2. Typography

From SVG glyph path metrics and frame bounding boxes (`460×356` card coordinates):

| Role | Size (pt / px) | Weight | Color | Cap Height (SVG) |
|---|---|---|---|---|
| **Chart Title** | `22 px` (`16.5 pt` in matplotlib / scaled cleanly for figure DPI) | Bold / SemiBold (`600`–`700`) | `#202438` | `16.0 px` |
| **Chart Subtitle** | `12 px` (`9.5–10 pt`) | Regular (`400`) | `#596174` | `8.7–9.0 px` |
| **Donut Center Metric** | `24 px` (`18 pt`) | SemiBold / Bold (`600`–`700`) | `#202438` | `17.7 px` |
| **Axis Tick Labels** | `11 px` (`9 pt`) | Regular (`400`) | `#596174` | `8.0–8.2 px` |
| **Direct Value Labels** | `11 px` (`9 pt`) | Regular (`400`) | `#596174` | `8.2 px` |
| **Legend Labels** | `12 px` (`9.5 pt`) | Regular (`400`) | `#596174` | `8.7–9.0 px` |

**Font Family Stack:**
- Web / Interactive (`Plotly`, `Altair`, `Bokeh`, `PyECharts`): `"Inter, Segoe UI, -apple-system, BlinkMacSystemFont, Helvetica Neue, Arial, sans-serif"`
- Desktop / Matplotlib (`Matplotlib`, `Seaborn`, `Pandas`, `NetworkX`, etc.): `["Inter", "Segoe UI", "DejaVu Sans", "Arial", "sans-serif"]`

---

## 3. Layout, Spacing, & Chrome

- **Card Reference Dimensions:** `460 × 356 px`, card corner radius `14 px` (`rx="14"`), internal padding `24 px`.
- **Plot Region:** `412 × 220 px` (`x: 24..436`, `y: 86..306` in card space), horizontal gridlines spanning `370 px`.
- **Spines / Axis Borders:** All 4 outer spines (`top`, `right`, `left`, `bottom`) **hidden** (`0 px`).
- **Tick Marks:** Tick marks (`ticks`) **hidden** (`length = 0`); labels only.
- **Gridlines:**
  - Vertical bar, Line, Area, Scatter, Grouped bar, Stacked bar: **5 horizontal gridlines** (`#E5E7EF`, `1 px` solid, including baseline at `0`), **no vertical gridlines**.
  - Horizontal bar: **No gridlines** (clean open canvas with direct value labels at bar tips).
  - Donut & Heatmap: **No gridlines**.
- **Legend:**
  - Placement: **Bottom-left** aligned with card content (`y = 323` in card space), or **bottom-centered** for Donut.
  - Marker: **Solid circular dot**, `9 px` diameter (`r = 4.5 px`), `6 px` gap before label text, `~35 px` horizontal spacing between items.
  - Frame/Border: **None** (`frameon = False`, transparent background).

---

## 4. Chart-Specific Geometry & Styling (The 9 Reference Charts)

1. **Vertical Bar**
   - Bar fill: `#7959F5` (or palette sequence for multi-category/series when semantic).
   - Bar width: `30 px` on `59 px` pitch (`~0.51` width ratio; target `0.52–0.62` in Matplotlib/Plotly).
   - Corner radius: `3 px` (`rx="3"`) on corners (all 4 corners rounded in reference SVG; visually crisp soft-rounded top & base).
   - Horizontal `#E5E7EF` gridlines, zero vertical gridlines.

2. **Horizontal Bar**
   - Bar fill: `#7959F5`.
   - Bar height: `18 px` on `29 px` pitch (`~0.62` height ratio).
   - Corner radius: `3 px`.
   - No gridlines; value labels (`40`, `65`, `52`, `88`, `72`, `95`) rendered `~8–10 px` to the right of each bar end in `#596174` (`11 px`).

3. **Line**
   - Line stroke: `3 px` (`~2.5–3.0 pt` in Matplotlib), `stroke-linecap="round"`, `stroke-linejoin="round"`.
   - Colors: Series A `#7959F5`, Series B `#19BFAE`.
   - Markers: Circular markers (`7 px` diameter, `r = 3.5 px`) matching series color (no edge border) on primary/discrete series.

4. **Area**
   - Fill: `#E4DEFF` (`#7959F5` at `0.20` alpha over white).
   - Top line stroke: `3 px` `#7959F5`, round cap/join.
   - Markers: Circular `r = 3.5 px` (`7 px` diameter) filled `#7959F5`.

5. **Donut**
   - Ring geometry: Center `(230, 188)` in card; middle radius `74 px`, stroke width `30 px` (`R_outer = 89 px`, `R_inner = 59 px`, inner hole ratio `~0.66`).
   - Segment caps: Rounded (`stroke-linecap="round"`) with `#7959F5`, `#19BFAE`, `#E9B92F`.
   - Center label: Summary metric (`100%`) in `24 px` bold `#202438`.
   - Legend: Bottom-centered (`A · 42%`, `B · 29%`, `C · 29%`).

6. **Scatter**
   - Markers: Solid circular dots, `8 px` diameter (`r = 4 px`, ~`45–64 pt²` area in Matplotlib), no border stroke (`edgecolors="none"`), full opacity (`0.90–1.0`).
   - Colors: Series A `#7959F5`, Series B `#19BFAE`.
   - Horizontal `#E5E7EF` gridlines only.

7. **Heatmap**
   - Cells: Rounded rectangles (`46 × 28 px`, `6 px` gaps between cells, `3 px` corner radius).
   - Color scale: 5-stop purple ramp `#F0EBFF → #D8CCFF → #B39DFF → #9478FA → #7959F5`.
   - Column labels (`Mon`–`Sun`) along **top**; row labels (`1`–`5`) along **left**; no tick marks.
   - Legend: Bottom-centered `Low` `[5 rounded pills]` `High`.

8. **Grouped Bar**
   - Paired bars per category (`16 px` width each, `4 px` gap between bars in group, `3 px` corner radius).
   - Colors: `#7959F5`, `#19BFAE`.
   - Horizontal `#E5E7EF` gridlines only.

9. **Stacked Bar**
   - Bar width: `30 px` (`~0.52` width ratio).
   - Segment corners: **Square (`r = 0 px`)** so stacked segments stack flush without corner gaps.
   - Colors: `#7959F5` (base), `#19BFAE` (top).
   - Horizontal `#E5E7EF` gridlines only.
