# Arc v2 blocks and screens parity

Full-catalogue comparison of all 125 Arc v2 blocks and screens (110 blocks + 15 screens) against the live
<https://uiarc.dev> previews, covering all 250 rest captures (light and dark, `.Blue` accent, 2× scale) plus
250 `act1_mid` and 250 `act1_settled` interaction frames (750 PNGs total from `v2-blocks-1`..`v2-blocks-4`, zero
`sizes_steady` panics). All captures, content-region metrics, and re-recorded interaction videos below were rendered
from commit `1f111eb78fbba63b976cbcccc637bfc9cf31cb64` (`1f111eb`).

- **Reference:** Headless Chrome captures (2×) of the published Arc v2 previews with the `.Blue` accent
  (`static/<slug>/<theme>/rest.png`), stored outside the repository together with each preview's exact pixel dimensions
  and interaction step metadata.
- **Invar:** `ARC_SHOTS_SET=v2-blocks-1`..`v2-blocks-4` renders every slug light and dark at its target point size
  (`scale = 2.0`, `accent = .Blue`) via Invar's native renderer (Metal on macOS). Harness:
  [`packages/arc_shots/src/v2_blocks.pion`](../../packages/arc_shots/src/v2_blocks.pion).
- **Compare (whole-canvas & content-region):**
  - Whole-canvas `diff24`: half-scale grayscale `|diff| > 24/255` (BILINEAR downscale to `w//2 × h//2`, cropped to
    `(min(rw, cw), min(rh, ch))` when dimensions differ).
  - Non-background `content_diff24`: half-size RGB `|diff| > 24` inside union non-background bbox (`bg_tol=6`,
    `blank_pct=0.3%` with tiny-icon exemption `ref_ink < 2.0% && cand_ink >= 0.2%`). On dark rounded-corner reference
    frames where corner pixel `(1,0)` samples the outer matte rather than the card interior, `ref_ink` for the
    tiny-icon exemption is measured from the interior background `(16,16)`.
  - Never commit `shots/parity/*.png`.

## Coverage and distribution (`1f111eb`)

**250 / 250 pairs covered**, **0 / 250 missing**, **0 blank renders** (`cand_ink_pct` min **`1.544%`**, on
`command-palette (light)`), **176 / 250 exact pixel dimension matches**, **66 / 250 `±2 px` (`±1 pt`) sub-pixel CSS
rounding differences**, and **8 / 250 real height differences** across 4 slugs (not rounding):

- `ai-answer` (light & dark): ref `1518×3980` (caught mid-stream with tall thinking box) vs cand `1518×2220` (settled)
- `lead-scoring` (light & dark): ref `1518×1202` (caught mid-stream spinner) vs cand `1518×1608` / `1518×1614` (settled)
- `ai-insight-card` (light & dark): ref `1518×1202` vs cand `1518×1280` (78 px taller card layout)
- `model-arena` (light & dark): ref `1518×1398` vs cand `1518×1394` (4 px height delta)

### Strictly same-method before/after (`n = 250`, `.Blue`, half-size grayscale `|diff| > 24/255`)

| Metric | `fa3dba5` (same script) | `1f111eb` (rendered HEAD) | Delta vs `fa3dba5` |
| --- | ---: | ---: | ---: |
| mean | 4.84% | **4.84%** | 0.00 pts |
| median | 3.90% | **3.90%** | 0.00 pts |
| p25 | 1.52% | **1.52%** | 0.00 pts |
| p75 | 6.91% | **6.91%** | 0.00 pts |
| p90 | 9.89% | **9.89%** | 0.00 pts |
| min | 0.30% | **0.30%** | 0.00 pts |
| max | 20.36% | **20.36%** | 0.00 pts |
| `< 2%` | 77 (30.8%) | **77 (30.8%)** | 0 |
| `< 4%` | 126 (50.4%) | **126 (50.4%)** | 0 |
| `> 4%` | 124 (49.6%) | **124 (49.6%)** | 0 |
| `> 10%` | 24 (9.6%) | **24 (9.6%)** | 0 |
| `> 15%` | 8 (3.2%) | **8 (3.2%)** | 0 |
| `> 20%` | 2 (0.8%) | **2 (0.8%)** | 0 |

### Content-region summary (`1f111eb`, `n = 250`, half-size RGB `|diff| > 24` inside union non-background bbox)

| Metric | `content_diff24` |
| --- | ---: |
| mean | **5.59%** |
| median | **4.29%** |
| p90 | **11.15%** |
| min / max | **0.32% / 31.17%** |
| `cand_ink_pct` min | **1.544%** (`command-palette (light)`) |
| blank renders (`< 0.3%`, exempt if `ref_ink < 2.0% && cand_ink >= 0.2%`) | **0 / 250** |

## Fixes verified at `1f111eb`

- **Data & FX:** Centered `usage-forecast` card symmetrically inside the stage (`59.5 / 59.5 pt` vs reference
  `56.0 / 56.0 pt`; `7.63% → 7.34%` L /
  `6.88% → 6.61%` D), and kept `kpi-drilldown` (smooth 23-frame range
  transition matching reference's 26-frame motion, exact `€184.3k / 2,418 / +12.2% / +6.6%` data, dividers, and
  margins), `line-replay`, `horizon-chart` (`15.37%` L /
  `15.26%` D), `semantic-zoom`, `customer-galaxy`, `exploded-view`, and
  `layout-morph` (column-major 2-column list order, exact stage padding `(24, 24, 24, 10)` and `64 pt` row pitch,
  unclipped avatars and list rows; `8.45%` L /
  `8.22%` D rest diff, outside the Top 25).
- **AI & Workspace:** Fixed `document-extract` (removed filename special-casing and counted `Line items` honestly for
  11 extracted fields), `inbox-sidebar` (collapsed rail retains blue Compose icon, 5 mailbox icons, colored label dots,
  and `…` overflow alongside `"Sidebar collapsed"`), `agent-approvals` (compact header/focus/well padding matching
  reference vertical cadence and smooth fade-out cross-fade between `Approved · Simulated, nothing ran` and the next
  card; `6.29%` L /
  `6.10%` D rest diff), `smart-scheduler` and `onboarding-survey` (rest
  capture pinned to frame 45 / 750 ms before autoplay transitions), and `notification-center`.
- **Interactive 60fps videos (pure stdlib `scripts/check_videos.py`, zero third-party deps):** All 17 side-by-side
  60fps comparison videos pass onset sync (`L_first = 1`, `R_first = 1`, `onset_diff = 0`), motion-frame checks (`>= 3`
  on both sides), and 25/50/75/100% keyframe structure checks (**17 / 17 pass**,
  `min_height_ratio >= 0.72` with observed minimum **`0.77`**, tight-crop Pearson `corr >= 0.45` with
  observed minimum **`0.77`**), including `kpi-drilldown-range` (`hr = 0.98`, `corr = 0.89`, `L_mot = 24`, `R_mot = 22`), `agent-approvals` (`hr = 0.99`, `corr = 0.85`, `L_mot = 35`, `R_mot = 25`),
  `layout-morph` (`hr = 1.00`, `corr = 0.82`, `L_mot = 36`, `R_mot = 26`), `dialog` (`hr = 0.94`, `corr = 0.97`, `L_mot = 18`, `R_mot = 20`), `toast` (`hr = 0.77`, `corr = 0.80`, `L_mot = 19`, `R_mot = 14`), `inbox-sidebar-collapse` (`hr = 0.97`, `corr = 0.77`, `L_mot = 33`, `R_mot = 38`),
  `mrr-waterfall-month` (`hr = 0.99`, `corr = 0.98`, `L_mot = 27`, `R_mot = 34`), and `month-calendar` (`hr = 1.00`, `corr = 1.00`, `L_mot = 4`, `R_mot = 3`).
- **Stdlib-only CI & facade gates:** All 9 repository Python gates execute cleanly under `/usr/bin/python3 -s -B` with
  zero third-party site-packages, including `check_facades.py` (**531 / 531, 0 issue(s)**) and
  `check_showcase_single_source.py` (**222 / 222, 0 overrides**).

## Top 25 differences (`1f111eb`, `n = 250`)

| # | Slug | Theme | Ref / Cand (px) | `diff24` | `content_diff24` | Actual cause |
| --- | --- | --- | --- | ---: | ---: | --- |
| 1 | `product-listing` | light | 2880×1800 | 20.36% | 31.17% | Bundled Apache-2.0 product photos differ from live web subjects |
| 2 | `product-listing` | dark | 2880×1800 | 20.32% | 31.14% | Bundled Apache-2.0 product photos differ from live web subjects |
| 3 | `profile-page` | light | 1518×1580 | 17.35% | 23.34% | Bundled Apache-2.0 cover photo (`city-rooftops-sunset`) & avatar |
| 4 | `profile-page` | dark | 1518×1580 | 17.23% | 23.25% | Bundled Apache-2.0 cover photo (`city-rooftops-sunset`) & avatar |
| 5 | `testimonial-stage` | light | 1518×1200 | 16.96% | 22.99% | Bundled Apache-2.0 portraits differ from live web portraits |
| 6 | `testimonial-stage` | dark | 1518×1200 | 16.88% | 22.92% | Bundled Apache-2.0 portraits differ from live web portraits |
| 7 | `horizon-chart` | light | 1518×1774 / 1518×1772 | 15.37% | 17.22% | Series band shading/data curve & font metrics (`±2 px` height) |
| 8 | `horizon-chart` | dark | 1518×1774 / 1518×1772 | 15.26% | 16.66% | Series band shading/data curve & font metrics (`±2 px` height) |
| 9 | `choropleth-explorer` | light | 1518×2170 | 14.04% | 15.27% | Geo projection geometry & choropleth ramp shading |
| 10 | `cohort-retention` | light | 1518×1596 | 13.06% | 13.50% | Heatmap cell tint/contrast & font metrics |
| 11 | `turntable-viewer` | light | 1518×1792 | 12.54% | 13.14% | Procedural 3D render vs WebGL preview shading |
| 12 | `team-showcase` | light | 1518×1366 | 11.73% | 14.46% | Bundled Apache-2.0 portraits differ from live web portraits |
| 13 | `cohort-retention` | dark | 1518×1596 | 11.72% | 13.23% | Heatmap cell tint/contrast & font metrics |
| 14 | `team-showcase` | dark | 1518×1366 | 11.53% | 14.31% | Bundled Apache-2.0 portraits differ from live web portraits |
| 15 | `budget-variance` | light | 1518×1452 | 11.46% | 12.56% | Variance bar scale/labels & row spacing |
| 16 | `activity-terrain` | light | 1518×1438 / 1518×1436 | 11.42% | 12.45% | 3D isometric terrain mesh shading & projection (`±2 px` height) |
| 17 | `choropleth-explorer` | dark | 1518×2170 | 11.20% | 14.75% | Geo projection geometry & choropleth ramp shading |
| 18 | `inbox-sidebar` | light | 1518×1380 | 11.15% | 11.63% | Core Text vs Chrome line metrics, avatars & `.example` email |
| 19 | `turntable-viewer` | dark | 1518×1792 | 10.91% | 11.84% | Procedural 3D render vs WebGL preview shading |
| 20 | `inbox-sidebar` | dark | 1518×1380 | 10.89% | 11.65% | Core Text vs Chrome line metrics, avatars & `.example` email |
| 21 | `glass-split-signin` | light | 1518×1606 | 10.53% | 13.65% | Bundled `glass-blue-rippled` photo & `.example` copy |
| 22 | `glass-split-signin` | dark | 1518×1606 | 10.40% | 13.61% | Bundled `glass-blue-rippled` photo & `.example` copy |
| 23 | `budget-variance` | dark | 1518×1452 | 10.22% | 12.05% | Variance bar scale/labels & row spacing |
| 24 | `docs-sidebar` | light | 1518×1424 | 10.10% | 10.16% | Core Text vs Chrome line metrics on dense documentation text |
| 25 | `seat-map` | dark | 1518×2326 | 9.90% | 10.41% | Venue seating glyph antialiasing & colour-key spacing |

## Kept differences

- **Bundled Apache-2.0 photography vs original web preview photos (11 blocks/screens):** The repository bundles
  **37** Apache-2.0 WebP photos (`assets/photos/NOTICE.md`) wired into `delivery-tracker`, `exploded-view`,
  `glass-split-signin`, `layout-morph`, `login-split`, `offices-map`, `product-listing`, `profile-page`, `seat-map`,
  `team-showcase`, and `testimonial-stage`. Different photo subjects explain the bulk of pixel diff on
  `product-listing`, `profile-page`, `testimonial-stage`, `team-showcase`, `glass-split-signin`, `layout-morph`, and
  `offices-map`.
- **Procedural portrait spheres vs photos:** People avatars rendered via `arc_parts::portrait_avatar` (`ai_avatar`,
  `ws_avatar`) are procedural Catmull-Rom portrait spheres (fitted colour grids from `avatar_gen.pion`, clipped under a
  shared glass layer), distinct from the 37 bundled Apache-2.0 WebP photographs.
- **Real height differences (4 slugs, 8 pairs):** `ai-answer` (`1518×3980` vs `1518×2220`) and `lead-scoring`
  (`1518×1202` vs `1518×1608/1614`) reflect live reference captures caught mid-streaming; `ai-insight-card`
  (`1518×1202` vs `1518×1280`) and `model-arena` (`1518×1398` vs `1518×1394`) are real layout-height deltas.
- **Data visualization & procedural 3D shading:** `horizon-chart`, `choropleth-explorer`, `cohort-retention`,
  `budget-variance`, `pivot-builder`, `activity-terrain`, and `turntable-viewer` differ in geo/3D mesh shading,
  color-ramp interpolation, and label metrics rather than missing elements.
- **`goal-tracker`:** Displays the honest arithmetic mean `53%` (`(68 + 52 + 40) / 3 = 53.33`, asserted in
  `collab_blocks_test.pion`).
- **`team-directory`:** Uses `sun-moon` for New York because the pinned Invar icon library omits `sunrise`.
- **Redacted sample identities:** Sample emails, hostnames, and API keys use RFC 2606 `.example` / synthetic values.
- **Font engine differences:** Core Text / Metal renders the same Inter files slightly narrower than Chrome/Blink,
  shifting wrapped line breaks and table widths on text-dense blocks such as `inbox-sidebar`, `docs-sidebar`, and
  `code-review`.
- **Brand marks & icons:** Third-party product marks are drawn as generic outlines/discs; UI icons use `invar_icons`
  (`IconStyle::Invar`) shapes.
