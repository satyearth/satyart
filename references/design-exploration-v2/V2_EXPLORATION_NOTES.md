# SatyArt — Signature Design Exploration V2 Summary

> **Preservation & Scope Status:**
> - Approved **Premium Editorial** (`references/design-exploration/direction_2_premium_editorial.png`) is preserved untouched.
> - Production code (`src/satyart/`), tests, `references/DESIGN_SPEC.md`, and git history (`main`) are completely untouched.
> - All 45 charts (5 galleries × 9 master charts) and the 9×5 comparison gallery live exclusively under `references/design-exploration-v2/` and use **identical underlying datasets**.

---

## Impeccable Self-Critique & Refinements Applied Before Presentation

1. **Eliminated Dashboard-Widget Framing (`distill` / `layout`):** Removed all grey canvas containers, rounded SaaS boxes, drop shadows, and artificial KPI badges so every chart operates as a pure standalone visualization.
2. **Eliminated Palette Convergence (Pass 1 Self-Rejection):** Pass 1 revealed that three initial prototypes shared blue primary bars (`Cobalt`, `Indigo`, `Sapphire`). We separated all five primaries into five non-overlapping chromatic worlds: **Cobalt Ink**, **Ocean Cyan**, **Burnt Terracotta**, **Carbon Graphite**, and **Emerald Jade**.
3. **Resolved Legend & Axis Collisions (`audit` / `polish`):**
   - Moved right-aligned legends in Directions 1 & 4 cleanly beneath the structural header rule so multi-word titles (`Revenue composition`) never collide with 3-item legends.
   - Added `-3` left x-padding on Scatter plots in Direction 1 so `x = 0` observable micro-ticks do not touch the `y = 0` tick label.
   - Disabled internal bar luminance gradients on stacked segments in Direction 2 so tier transitions (`Core`, `Add-on`, `Services`) stay crisp and unambiguous.
   - Replaced clipped radial stubs on Direction 5's Donut with clean elbow leader lines (`Enterprise 42%`, `Growth 29%`, `Starter 29%`).
   - Unified vertical plot reserves per row so `100` gridlines and `0` baselines lock horizontally across every 3-chart row.

---

## Five Candidate Signature Systems

| # | Direction | Inspiration | Ground & Typography | Signature Palette | Distinctive Geometry |
|---|---|---|---|---|---|
| **01** | **Nordic Signal** (`direction_1_nordic_signal.png`) | Linear · Observable Plot · Swiss Precision | `#FFFFFF` · `IBM Plex Sans` 600/400 + `IBM Plex Mono` ticks | `#1E40AF`, `#0D9488`, `#D97706`, `#E11D48` (Prussian Blue heatmap) | `1px` crisp bars, header divider rule, baseline micro-ticks, diamond secondary encoding |
| **02** | **Chromatic Studio** (`direction_2_chromatic_studio.png`) | LS Graphics Charts · Apple · Stripe | `#FFFFFF` · `Plus Jakarta Sans` 700/500/400 | `#0891B2`, `#F43F5E`, `#4F46E5`, `#F59E0B` (Aqua-Teal squircle heatmap) | `7px` capsule bars with soft luminosity depth, wide Donut (`0.37`), bottom dot legend |
| **03** | **Botanical Terracotta** (`direction_3_botanical_terracotta.png`) | Flourish · Mineral Print · Storytelling | `#FAF8F4` · `DM Sans` 700/500/400 | `#C85032`, `#1F6E58`, `#D99B26`, `#5C4D7D` (Clay heatmap) | `#EFEBE2` 0–100 gauge tracks on horizontal bars, direct right-edge line labels, warm dotted rules |
| **04** | **Swiss Graphite** (`direction_4_swiss_graphite.png`) | Vignelli · Linear Light · Bauhaus Grid | `#FFFFFF` · `Space Grotesk` 700 + `Inter` 600/500/400 | `#222630`, `#E64833`, `#4A759E`, `#C8921B` (Ink monochrome heatmap) | Sharp `0px` rectangles, surgical `#E64833` peak spotlight, hollow rings, centered integer cells in heatmap |
| **05** | **Luminous Coast** (`direction_5_luminous_coast.png`) | Apple · Stripe · Flourish Daylight Clarity | `#FFFFFF` · `Manrope` 700/500/400 | `#0D9468`, `#0E74E8`, `#F06449`, `#E5A00D` (Emerald-Mint squircle heatmap) | Crisp `5px` top-rounded bars with direct top values, direct elbow-labeled Donut callouts (`42%`/`29%`/`29%`) |
