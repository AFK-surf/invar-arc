# Arc v2 components parity (222 / 222, light and dark, `.Blue`)

Full-catalogue pixel parity verification of **all 222 Arc v2 components** (`catalog/components.json`) in **both light
and dark themes** with the default `.Blue` accent at 2× native scale (`444 / 444` rest captures, `0` missing, `444 / 444`
exact pixel dimension matches, **0 true blank renders**). All 444 component captures and metrics below were rendered
from commit `1f111eb78fbba63b976cbcccc637bfc9cf31cb64` (`1f111eb`), where **all 222 / 222 showcase previews** are unified onto a single source of
truth (`arc_showcase::preview_for_slug(slug)`), `v2_components_all.pion` has zero per-slug overrides, and CI enforces
`scripts/check_showcase_single_source.py` unconditionally (without `--catalog-only`).

## Method

- **Reference:** Live `https://uiarc.dev/components/<slug>` v2 `.Blue` captures (light and dark, 2×) under
  `components/<slug>/<theme>/rest.png`.
- **Invar:** `ARC_SHOTS_SET=v2-components-all` ([`packages/arc_shots/src/v2_components_all.pion`](../../packages/arc_shots/src/v2_components_all.pion))
  injects the bundled WebP loader via `arc_showcase::set_photo_loader` and routes **222 / 222** slugs through
  `arc_showcase::preview_for_slug(slug)`, reading `Card.stage_w` for natural stage framing. Any missing showcase entry
  hard-panics instead of emitting a blank frame.
- **Compare (whole-canvas & content-region):**
  - Whole-canvas `diff24`: half-size grayscale `|diff| > 24/255` (BILINEAR downscale to `w//2 × h//2`). All 444 pairs
    match reference pixel dimensions exactly.
  - Non-background `content_diff24`: half-size RGB `|diff| > 24` inside union non-background bbox (`bg_tol=6`,
    `blank_pct=0.3%` with tiny-icon exemption `ref_ink < 2.0% && cand_ink >= 0.2%`). On dark rounded-corner reference
    cards where corner pixel `(1,0)` samples the outer page matte `(14,14,15)` instead of the card interior
    `(30,30,31)`, `ref_ink` for the tiny-icon exemption is measured from the interior background `(16,16)`.

## Full-catalogue summary (`1f111eb`, `n = 222`, `.Blue`)

| Metric | Light (`fa3dba5` → `1f111eb`) | Dark (`fa3dba5` → `1f111eb`) |
| --- | ---: | ---: |
| paired / total | **222 / 222** | **222 / 222** |
| exact pixel size | **222 / 222** | **222 / 222** |
| `diff24` mean | 5.21% → **5.20%** (−0.01 pts) | 4.94% → **4.91%** (−0.03 pts) |
| `diff24` median | 2.84% → **2.83%** (−0.01 pts) | 2.74% → **2.71%** (−0.03 pts) |
| `diff24` p25 / p75 | **1.26% / 5.63%** | **1.17% / 5.11%** |
| `diff24` p90 | **9.53%** | **8.76%** |
| `diff24` min / max | **0.05% / 77.51%** | **0.05% / 67.97%** |
| `< 2%` / `< 4%` / `> 4%` | **84 / 139 / 83** | **89 / 142 / 80** |
| `> 10%` / `> 15%` / `> 20%` | **22 / 12 / 9** | **19 / 12 / 9** |
| `content_diff24` mean | 6.04% → **6.00%** | 5.91% → **5.84%** |
| `content_diff24` median | **3.15%** | **3.10%** |
| `content_diff24` p90 | **10.64%** | **11.59%** |
| `content_diff24` min / max | **0.05% / 81.61%** | **0.05% / 77.14%** |
| `cand_ink_pct` min | **0.280%** (`expanding-search`) | **0.281%** (`expanding-search`) |
| blank renders (`< 0.3%`, tiny-icon exempt) | **0 / 222** | **0 / 222** |

*(Tiny-icon exemption note: `expanding-search` scores `0.280%` L / `0.281%` D ink with interior reference ink `0.923%` L / `0.418%` D, and matches the reference at **`diff24 = 0.05%`** L / **`0.05%`** D. The collapsed trigger is a single centered 44 px circular search button on a `1226×1092` canvas.)*

## Single-source architecture & alignment verified at `1f111eb`

- **222 / 222 single-source previews:** `packages/arc_shots/src/v2_components_all.pion` routes 100% of components
  through `arc_showcase::preview_for_slug(slug)` with zero per-slug overrides. `packages/arc_showcase/src/photos.pion`
  exposes `set_photo_loader` / `showcase_photo` so both the interactive showcase app and the offscreen capture tool
  share identical preview code.
- **Full-width & centered preview stage fixes:** Restored full-width layout on `data-flow`, `glass-magnifier`, and
  `split-bar` (`width_ratio` / `height_ratio` >= 0.94), and centered the four previews that previously sat left-aligned:
  `wallet-stack` (`L=249 R=249 asym=0`, `10.06%` L / `12.29%` D),
  `control-center` (`L=221 R=221 asym=0`, `3.84%` L / `3.42%` D),
  `now-playing` (`L=245 R=245 asym=0`, `15.28%` L / `15.07%` D), and
  `date-range-picker` (`L=400 R=400 asym=0`, `0.70%` L / `0.69%` D).
- **Real showcase page check:** Rendered 16 representative components inside `arc_showcase::showcase_page` at
  `1440×1100` (16 / 16 ok, `asym <= 2 px`, 0 stray bleed, 0 overflow).
- **CI enforcement:** `scripts/check_showcase_single_source.py` runs unconditionally on Linux and macOS CI jobs
  (without `--catalog-only`), confirming 222 / 222 showcase entries and 222 / 222 harness routes with zero overrides.

## Top 25 differences (`1f111eb`, light & dark)

| # | Component | Light `diff24` (`content`) | Dark `diff24` (`content`) | Canvas (px) | Actual cause |
| --- | --- | ---: | ---: | --- | --- |
| 1 | `infinite-moodboard` | 77.51% (81.61%) | 67.97% (77.14%) | 1226×1644 | Bundled Apache-2.0 photo collage differs from live web photos |
| 2 | `image-compare` | 50.49% (58.82%) | 49.75% (58.34%) | 1226×1040 | Bundled `island-rock-sunset` photo differs from live yellow-car coastal photo |
| 3 | `product-gallery` | 49.18% (51.18%) | 49.28% (51.34%) | 1226×2058 | Bundled Apache-2.0 bedding photos differ from live web subjects |
| 4 | `cover-flow` | 35.14% (40.26%) | 31.63% (38.15%) | 1226×1320 | Bundled landscape photos differ from live Dolomites photo |
| 5 | `glass-magnifier` | 33.29% (37.60%) | 33.41% (37.60%) | 1226×1212 | Procedural tram scene + mode pills vs live street photograph |
| 6 | `cart-fly` | 32.28% (37.57%) | 30.02% (36.87%) | 1226×1734 | Bundled Apache-2.0 product photos differ from live web subjects |
| 7 | `card-to-article` | 30.73% (78.40%) | 24.10% (65.66%) | 2560×2000 | Bundled photography and vertical placement of the two-card stack vs the bottom-anchored reference |
| 8 | `scroll-area` | 29.11% (33.68%) | 27.43% (32.45%) | 1226×1040 | Bundled Apache-2.0 room photos differ from live web subjects |
| 9 | `carousel` | 28.95% (35.45%) | 32.82% (37.51%) | 1226×1040 | Bundled Apache-2.0 product photos differ from live web subjects |
| 10 | `card` | 19.80% (23.68%) | 18.70% (23.21%) | 1226×1040 | Bundled Apache-2.0 chair photo differs from live web subject |
| 11 | `orbit-menu` | 18.01% (20.31%) | 17.82% (20.14%) | 1226×1150 | Bundled `island-rock-sunset` photo + procedural portrait avatar vs cabin photo |
| 12 | `now-playing` | 15.28% (20.73%) | 15.07% (20.64%) | 1226×1044 | Bundled `island-rock-sunset` artwork vs abstract ref artwork |
| 13 | `provider-status` | 14.07% (15.66%) | 13.76% (14.11%) | 1226×1920 | Status bar cadence & row density |
| 14 | `chat-thread` | 13.36% (17.81%) | 13.11% (17.75%) | 1226×1292 | Bundled `island-rock-sunset` attachment photo & bubble spacing |
| 15 | `chord-diagram` | 12.12% (13.22%) | 9.69% (12.65%) | 1226×1506 | Ribbon curve alpha/overlap and Core Text arc label spacing (all 7 teams & legend table present) |
| 16 | `date-reel` | 11.46% (12.89%) | 11.14% (13.89%) | 1226×1278 | Wheel row spacing, vertical fade, and Core Text line metrics (digits `10/11/12` untruncated, `Schedule` button inside card) |
| 17 | `agent-cursor` | 11.31% (11.89%) | 10.83% (11.27%) | 1226×1040 | Simulation frame offset at frame 20 |
| 18 | `waffle-chart` | 11.16% (12.34%) | 10.32% (11.73%) | 1226×1040 | All four country pills (`DE FR UK US`) present; cell spacing, palette, and font metrics differ from the reference |
| 19 | `code-suggestion` | 11.01% (16.64%) | 8.71% (10.40%) | 1226×1596 | Reference captured mid-generation (`Reading fetch-invoice.ts`, `+0 -0`, `Stop`) vs candidate settled state |
| 20 | `expandable-text` | 10.18% (10.64%) | 9.94% (10.47%) | 1226×1040 | Paragraph line wrapping metrics |
| 21 | `activity-heatmap` | 10.10% (10.62%) | 8.76% (10.43%) | 1226×1040 | Cell fill saturation & spacing across Core Text metrics |
| 22 | `wallet-stack` | 10.06% (11.34%) | 12.29% (12.62%) | 1226×1086 | Metallic shader lighting and peeking card-edge palette/height |
| 23 | `race-bar-chart` | 9.54% (14.68%) | 7.77% (14.36%) | 1226×1152 | Showcase frame/data phase differs from live reference capture |
| 24 | `phone-input` | 9.44% (9.52%) | 9.42% (9.52%) | 1226×1092 | Vertical placement & full-width blue `Send code` button contrast |
| 25 | `keycap-keyboard` | 9.08% (9.20%) | 11.51% (11.62%) | 1226×1040 | Font metrics & colour/layout spacing delta |

## Kept differences

- **Bundled Apache-2.0 photography (37 WebP files, `assets/photos/NOTICE.md`):** Drives the largest diffs across
  `infinite-moodboard`, `image-compare`, `product-gallery`, `cover-flow`, `cart-fly`, `scroll-area`, `carousel`,
  `card`, `orbit-menu`, `now-playing`, and `chat-thread`.
- **`card-to-article` layout delta:** Two-card stack preview centered vertically inside the `2560×2000` canvas vs
  reference's taller bottom-anchored card stack, plus bundled photography (`content_diff24` `78.40%` L / `65.66%` D).
- **`code-suggestion` capture phase:** Live reference screenshot is caught mid-generation (`Reading fetch-invoice.ts`,
  `+0 -0`, `Stop` button) vs our settled suggestion state.
- **Procedural artwork / shaders:** `glass-magnifier` (procedural tram scene) and `spoiler-dust` (particle noise).
- **Iconography, copy & hygiene:** UI icons use `invar_icons` (`IconStyle::Invar`); sample emails/domains use
  RFC 2606 `.example`; model/provider names are fictional (`Atlas`, `Nimbus`, `Orbit`, `Delta`, `Harbor`,
  `Fieldnote`, `Tide`).
- **Core Text vs Chrome text metrics:** Inter renders slightly narrower under Core Text/Metal, shifting wrapped line
  breaks and table widths slightly on text-dense components (`expandable-text`, `date-reel`, `provider-status`).
