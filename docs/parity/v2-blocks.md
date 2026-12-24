# Arc v2 blocks and screens parity

Full-catalogue comparison of all 125 Arc v2 blocks and screens (110 blocks + 15 screens) against the live
<https://uiarc.dev> previews, covering 250 exact-canvas rest captures (light and dark, Blue accent, 2× scale)
plus 240 `act1_mid` and 240 `act1_settled` interaction captures across 120 scripted blocks and screens (730
rendered PNGs total; the remaining 5 slugs — `call-insights`, `domain-verify`, `manifesto-scroll`,
`otp-input`, and `stats-band` — have `ref_max_delta == 0` in both themes).

- **Reference:** Headless Chrome captures (2×) of the published Arc v2 previews with the Blue accent, stored
  outside the repository together with each preview's exact pixel dimensions and interaction step metadata.
- **Invar:** `ARC_SHOTS_SET=v2-blocks` renders every slug light and dark at its live reference's exact point
  size (`w = ref_w / 2`, `h = ref_h / 2`, `scale = 2.0`, `accent = .Blue`) via Invar's native renderer (Metal,
  2×). `ARC_SHOTS_SET=v2-blocks-dyn` renders mid-transition (`act1_mid`) and settled (`act1_settled`)
  interaction frames across the 120 scripted blocks and screens. Harness:
  [`packages/arc_shots/src/v2_blocks.pion`](../../packages/arc_shots/src/v2_blocks.pion).
- **Compare:** Side-by-side sheets (reference | Invar | diff heat map), 3-frame interaction filmstrips,
  per-pair metrics (`locked_offset` within `±4 px` searched over the full canvas, MAE, RMSE,
  `diff > 2/16/24/32 %`, `mid_diff24_pct`, `act_diff24_pct`), and SHA-256 manifests. Never commit
  `shots/parity/*.png`.

## Coverage and distribution

250 / 250 pairs covered, **0 / 250 dimension mismatches**, **0 missing entries**, **0 `locked_offset`
violations**, and **0 dynamic no-op misses** across all 199 keys where `ref_max_delta > 1` (240 `act1_mid`
+ 240 `act1_settled` captures; 1,230 manifest entries).

| Metric (all 250 pairs) | Round 1 | Post-ref refresh | Wave 3 final | vs Post-ref |
| --- | --- | --- | --- | --- |
| `diff > 24%` mean | 9.27% | 8.53% | 8.16% | −0.37 pts |
| `diff > 24%` p90 | 19.31% | 15.07% | 14.64% | −0.43 pts |
| `diff > 24%` median | 6.89% | 6.91% | 6.61% | −0.30 pts |
| `RMSE` mean | 38.34 | 37.23 | 35.50 | −1.73 |
| `RMSE` median | 35.96 | 35.96 | 34.47 | −1.49 |
| `MAE` mean | 13.50 | 12.30 | 11.16 | −1.14 |
| `MAE` p90 | 19.64 | 19.29 | 17.66 | −1.63 |

Full quartiles (`n = 250`, percentiles at sorted index `int(p * n)`):

| Metric | min | p25 | median | p75 | p90 | max | mean |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `MAE` (0–255) | 0.31 | 8.12 | 10.03 | 12.73 | 17.66 | 58.74 | 11.16 |
| `RMSE` (0–255) | 5.87 | 29.93 | 34.47 | 39.84 | 46.90 | 92.73 | 35.50 |
| `diff > 2%` | 0.72% | 25.33% | 33.80% | 50.81% | 77.39% | 93.49% | 39.81% |
| `diff > 16%` | 0.29% | 5.70% | 8.29% | 11.73% | 19.79% | 54.14% | 9.92% |
| `diff > 24%` | 0.28% | 4.65% | 6.61% | 9.31% | 14.64% | 52.41% | 8.16% |
| `diff > 32%` | 0.27% | 4.29% | 5.67% | 7.80% | 13.14% | 51.55% | 7.18% |
| `act1_mid diff > 24%` (`n = 240`) | 1.75% | 4.93% | 7.20% | 10.17% | 17.88% | 77.61% | 9.30% |
| `act1_settled diff > 24%` (`n = 240`) | 0.94% | 4.78% | 7.54% | 10.19% | 18.46% | 77.64% | 9.30% |

## Fixes verified across rounds

- **Round 2 (20 slugs re-rendered):** Reworked `login-split` to match the single-column reference layout at
  759 pt (`diff > 24%` light `52.30% → 7.21%`, dark `20.48% → 7.20%`); switched `document-extract` split
  breakpoint toward stacked layout below 880 pt (dark `39.78% → 26.46%`); refined `journey-flow` curves and
  spacing (dark `19.57% → 15.07%`, light `12.50% → 10.64%`); adjusted `activity-terrain` proportions (dark
  `15.81% → 12.13%`, light `15.68% → 13.66%`); plus polish on `glass-split-signin`, `profile-page`,
  `onboarding-tour`, `smart-scheduler`, `team-showcase`, `activity-feed`, `product-listing`, `week-calendar`,
  `docs-site`, `crm-contacts`, `kanban-board`, `team-directory`, `project-board`, `gantt-timeline`,
  `inbox-triage`, and `support-conversation`.
- **Round 3 (7 real layout/clipping fixes re-rendered):**
  - `document-extract`: kept toolbar and footer single-row above 560 pt and tightened stacked invoice/field
    spacing so all four sections (toolbar, white invoice paper, 9 extraction fields, `Accept all` footer) fit
    unclipped inside 759 × 949 pt (dark `26.46% → 20.81%`, RMSE `109.15 → 92.83`; overall dark `39.78% → 20.81%`).
  - `comparison-table`: tightened vertical padding, section heights, and row minimums so the heading
    `How Relay compares`, all feature rows, and `Start free trial` sit unclipped inside 759 × 647 pt (dark
    `16.62% → 14.63%`, light `11.32% → 9.22%`).
  - `testimonial-stage`: wrapped portrait and quote in a clipped rounded `surface` card with matched 308 pt
    height so the portrait sits flush inside the card edges instead of extending above the quote block.
  - `kpi-drilldown`: switched the 6-card grid from hardcoded 3×2 to responsive 2×3 below 820 pt (with matching
    origin rect math for shared-geometry expansion), matching the reference grid at 759 pt (dark
    `16.30% → 13.08%`, light `15.66% → 12.56%`).
  - `uptime-status`: raised the stacking breakpoint from 720 pt to 780 pt so `Incidents` stacks cleanly below
    `Response time` inside the 727 pt inner frame at 759 pt canvas width (light `19.42% → 14.63%`, dark
    `19.31% → 17.31%`).
  - `horizon-chart`: enabled wrapping on the header row with a 320 pt title/subtitle basis so the subtitle is
    no longer truncated next to the `Sort` and `Bands` controls at 759 pt (dark `19.47% → 19.02%`, light
    `19.07% → 18.95%`).
  - `choropleth-explorer`: stacked the metric switch and region picker onto a second row when narrow, matching
    the reference header layout at 759 pt (light `20.89% → 18.77%`, dark `20.19% → 18.21%`).
- **Reference refresh (2 re-captured live references, re-rendered at exact canvas):**
  - `lead-scoring` dark: replaced the earlier blank CSS-incomplete capture (`2848×6440` px) with the clean
    `1518×1614` px (`759×807` pt) reference (`diff > 24%` `99.95% → 10.91%`, RMSE `225.02 → 34.61`, MAE
    `224.89 → 10.45`, offset `[3, -3]`); no clipping or layout defects.
  - `seat-map` light: replaced the earlier `1486×3092` px capture with the clean `1518×2378` px (`759×1189`
    pt) reference matching dark canvas dimensions (`diff > 24%` `6.04% → 12.48%`, RMSE `44.81 → 54.18`, MAE
    `15.78 → 19.35`, offset `[-1, -4]`, comparable to dark `12.29%`); no clipping or overlap.

- **Wave 3 integration (layout steadiness, facade sync, and full dynamic coverage):**
  - Integrated Wave 3 fixes across `arc_screens`, `arc_blocks_auth`, `arc_blocks_forms`,
    `arc_blocks_workspace`, `arc_blocks_marketing`, `arc_blocks_commerce`, `arc_blocks_ai`,
    `arc_blocks_data`, `arc_blocks_fx`, and the `arc_blocks` facade (`team-showcase` dropped from
    `33.44%` / `29.43%` to `19.74%` / `18.76%`).
  - Added `host.fills_across(view::Live::Is(true)).min_width(view::Live::Is(Some(0.0)))` across 17
    `centered_card` / `centered_slot` hosts in `arc_blocks_forms` (including `onboarding_survey`) and
    `arc_blocks_auth` so step transitions never collapse host width or fail `sizes_steady`.
  - Fixed `docs_sidebar` collapse/expand steadiness by pinning the header left group and toggle slot,
    fixing sidebar body width when not in drawer mode, raising the `hide_toc` breakpoint from `740 pt` to
    `900 pt` with `art_wrap` clipped at `min_width(0.0)`, and overlaying the expanded rail over a `64 pt`
    spacer in the `620–900 pt` band to prevent article paragraph reflow.
  - Adjusted `workspace_sidebar` height from `756 pt` to `734 pt` so the footer profile row is unclipped,
    and added a `Role::Button` label in `metric_explorer`.
  - Aligned flush framing (`padding = 0`) for full-bleed sidebar/profile captures and synced all dynamic
    interaction scripts across `packages/arc_shots/src/v2_blocks.pion` and `scripts/uiarc_cases.mjs`
    (switching `agent-run` to `2 earlier steps`, `kpi-drilldown` to `90 days`, and 13 `screens15` entries
    to `Toggle sidebar`).
  - Switched `locked_offset` alignment search from cropped `±7 px` boxes to full-canvas `[-4, 4] px`
    windows with zero-shift tie-breaking.

## Top 25 differences (Wave 3 final)

| # | Slug | Theme | Canvas (px) | Offset | `diff > 24%` | RMSE | MAE | `dyn > 24%` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `product-listing` | light | 2880×1800 | `[2, 4]` | 52.41% | 80.27 | 49.12 | 59.27% |
| 2 | `product-listing` | dark | 2880×1800 | `[4, 4]` | 52.11% | 91.81 | 58.74 | 58.36% |
| 3 | `profile-page` | dark | 1518×1580 | `[0, 4]` | 29.98% | 61.05 | 29.02 | 29.98% |
| 4 | `profile-page` | light | 1518×1580 | `[0, 4]` | 29.78% | 58.32 | 25.47 | 29.78% |
| 5 | `cohort-retention` | dark | 1518×1596 | `[4, 0]` | 22.56% | 42.28 | 19.26 | 22.56% |
| 6 | `testimonial-stage` | light | 1518×1200 | `[4, 4]` | 21.40% | 55.68 | 22.59 | 21.40% |
| 7 | `cohort-retention` | light | 1518×1596 | `[4, 0]` | 21.17% | 45.36 | 20.80 | 21.17% |
| 8 | `testimonial-stage` | dark | 1518×1200 | `[4, -4]` | 21.02% | 53.02 | 21.44 | 21.02% |
| 9 | `document-extract` | dark | 1518×1898 | `[2, -4]` | 20.89% | 92.73 | 42.18 | 29.87% |
| 10 | `team-showcase` | light | 1518×1366 | `[4, -4]` | 19.74% | 52.53 | 20.92 | 19.74% |
| 11 | `glass-split-signin` | dark | 1518×1606 | `[0, 4]` | 19.70% | 48.44 | 18.77 | 29.94% |
| 12 | `webhooks` | dark | 1518×2498 | `[0, 0]` | 19.69% | 32.49 | 12.00 | 19.82% |
| 13 | `layout-morph` | dark | 1518×1892 | `[0, 4]` | 19.51% | 59.50 | 29.51 | 19.48% |
| 14 | `horizon-chart` | dark | 1518×1772 | `[0, -4]` | 19.45% | 43.63 | 18.25 | 18.95% |
| 15 | `layout-morph` | light | 1518×1892 | `[4, 4]` | 19.44% | 53.27 | 23.64 | 19.40% |
| 16 | `glass-split-signin` | light | 1518×1606 | `[0, 4]` | 19.31% | 55.67 | 20.88 | 29.99% |
| 17 | `horizon-chart` | light | 1518×1772 | `[0, -4]` | 19.04% | 47.57 | 19.79 | 18.30% |
| 18 | `team-showcase` | dark | 1518×1366 | `[0, 0]` | 18.76% | 49.00 | 19.31 | 18.76% |
| 19 | `choropleth-explorer` | light | 1518×2170 | `[0, 3]` | 18.73% | 47.78 | 20.17 | 18.04% |
| 20 | `uptime-status` | dark | 1518×2492 | `[0, -4]` | 18.50% | 45.62 | 21.95 | 18.46% |
| 21 | `choropleth-explorer` | dark | 1518×2170 | `[0, 3]` | 18.17% | 41.11 | 17.73 | 17.56% |
| 22 | `uptime-status` | light | 1518×2492 | `[0, -4]` | 17.71% | 66.86 | 31.08 | 16.38% |
| 23 | `metrics-dashboard` | dark | 2880×1800 | `[2, 4]` | 17.37% | 28.10 | 8.06 | 19.45% |
| 24 | `metrics-dashboard` | light | 2880×1800 | `[2, 4]` | 16.84% | 30.27 | 8.56 | 17.67% |
| 25 | `comparison-table` | dark | 1518×1294 | `[1, 0]` | 14.64% | 36.87 | 14.91 | 14.64% |

## Kept differences

- **Procedural artwork instead of raster stock photography (`product-listing`, `team-showcase`, `profile-page`,
  `testimonial-stage`, `glass-split-signin`, `layout-morph`):** The public MIT repository does not bundle
  third-party photography. Cards, avatars, banners, and product tiles use pure Pion procedural illustrations
  and geometric marks, which accounts for nearly all residual pixel delta above 20% on these blocks.
- **Deterministic resting state vs animated intro (`agent-run`, `lead-scoring` light and dark):** The published specs
  auto-play an intro sequence when scrolled into view (`agent-run` streams through `Working` before pausing on
  the diff approval gate; `lead-scoring` sorts newest-first before auto-sorting by score and expanding the top
  lead). Our resting captures start deterministically at each block's documented resting state (`waiting` diff
  review for `agent-run`, newest-first collapsed list for `lead-scoring`).
- **Light-mode modal scrim and drawer transition timing (`logo-field` light, `mcp-servers` light):**
  `logo-field` light uses a darker translucent backdrop scrim behind the customer-story dialog (`act1_settled`
  `77.64%` vs `dark` `4.67%`, `rest` `4.45%`), and `mcp-servers` light expands its inline add-server panel
  immediately rather than fading through the web preview's sheet (`act1_mid` `60.71%`, `act1_settled` `18.53%`,
  `rest` `6.19%`). Both keep clean layout geometry and live interaction transitions.
- **Component styling variations (`seat-map` light and dark):** Renders a compact single-row
  tier pill strip, distinct tier hues, and dark primary CTA (`Hold 2 seats`) vs the web preview's 2×2 tier cards
  and Blue accent CTA, with identical seat-stage layout and zero clipping or overlap.
- **Outer preview frame and sample data rounding (`cohort-retention`, `choropleth-explorer`, `horizon-chart`,
  `kpi-drilldown`, `metrics-dashboard`, `week-calendar`, `document-extract`):** Invar renders blocks inside a
  shared 16 pt outer padded frame (vs slightly wider padding on select web previews), and uses original
  synthetic datasets and native text metrics (Inter-compatible advances, tabular numerals) so line wraps and
  summary totals differ slightly without affecting layout integrity or clipping.
