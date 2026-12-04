# Wave 0 parity: actions

Every pixel of the five Wave 0 actions compared with the live reference at <https://uiarc.dev>, so that every
difference left is one we keep on purpose and none is one we missed.

- **Reference:** `node scripts/capture_uiarc_ref.mjs --slug <slug> [--accent violet]` drives the published preview
  in a local headless Chrome (2x), brings each control into its state (clicks, holds, keyboard focus, hover; a few
  states the preview cannot reach are set with the attribute its own styles read, marked *forced*), and keeps a
  320 × 96 pt crop of the control alone on the theme's background plus its computed styles and geometry
  (`metrics.json`). Cases: [`scripts/uiarc_cases.mjs`](../../scripts/uiarc_cases.mjs). Captured once into
  `~/.cache/invar-arc-ref/`.
- **Invar:** `ARC_SHOTS_PARITY=1 ARC_SHOTS_OUT=<dir> $PIONC run packages/arc_shots` draws the twin of every case
  with Invar's native renderer (Metal, 2x), centred in the same cell, same label, icon, variant, size, state, theme
  and accent ([`packages/arc_shots/src/parity.pion`](../../packages/arc_shots/src/parity.pion)). The words are set in
  Inter, the reference's typeface, so type does not hide geometry (see *Decided* below).
- **Compare:** `python3 scripts/parity_report.py --wave w0 --cand <dir> [--accent violet]` runs
  [`scripts/pixel_compare.py`](../../scripts/pixel_compare.py) on every cell and writes the sheets
  [`shots/parity/w0-parity-light.png`](../../shots/parity/w0-parity-light.png) and
  [`shots/parity/w0-parity-dark.png`](../../shots/parity/w0-parity-dark.png) (violet: `…-violet.png`): per case the
  reference, the Invar picture and a heat map of the difference over the dimmed reference (red: channel delta > 16,
  amber: > 2, amplified × 4).

Metrics per cell: RMSE (0–255), the share of pixels changed by more than 2 (anything visible) and by more than 16
(what survives font antialiasing), and the same share **outside the words and icons** (their boxes from the
reference's metrics, 3 pt (6 px at 2x) of room round each): what shapes, colours and geometry alone leave once type and icon
drawing are set aside.

## Result

80 cells per accent (40 cases × light, dark), neutral and violet.

| | changed > 16, mean | outside words and icons > 16, mean | outside words and icons, worst cell |
| --- | --- | --- | --- |
| neutral, Wave 0 | 5.74% | 2.97% | |
| neutral, now | 1.54% | 0.63% | 3.01% (hold focus: the ring follows the 0.83 pt wider face) |
| violet, Wave 0 | 6.11% | 3.19% | |
| violet, now | 1.57% | 0.64% | 3.02% |

By component (neutral, both themes):

| component | cells | changed > 16, Wave 0 → now | outside words and icons > 16, Wave 0 → now |
| --- | --- | --- | --- |
| button | 38 | 5.09% → 0.86% | 2.74% → 0.30% |
| action-button | 8 | 16.07% → 2.06% | 9.15% → 1.07% |
| copy-button | 10 | 2.38% → 1.24% | 1.35% → 0.53% |
| confirm-morph | 12 | 5.34% → 2.27% | 1.97% → 0.62% |
| hold-to-confirm | 12 | 4.10% → 2.89% | 1.96% → 1.48% |

Every width left different is the words' own: the control's width minus the reference's equals the label's width as
Core Text measures it minus the label's width as Chrome lays it out, within half a point (one device pixel), for
every case (e.g. `button/primary-md`: control −1.31 pt, label −1.30 pt; `confirm-morph/error`: +1.33 / +1.14;
`hold-to-confirm/rest`: +0.83 / +0.83, its edge at 149.17 pt where the reference snaps 148.34 to 148).

## Fixed (missed in Wave 0)

Measured on the reference (computed styles, `metrics.json`), wrong in Wave 0, now matching.

**Shared**

| what | reference | Wave 0 | now |
| --- | --- | --- | --- |
| every bordered control's width | padding + content + 1 pt edge each side | edge not counted (2 pt narrow) | edge counted |
| label widths | fractional, as laid out | rounded up to whole points | fractional |
| label tracking | −0.01 em of the page's 15 pt (−0.15 pt); the morph −0.01 em of its own 13 pt | none | −0.15 pt / −0.13 pt |
| drawn check | corners 4,12 / 9,17 / 20,6 of 24, stroke 2 / 24 | other corners, size / 9 | the reference geometry |
| spinner | 16 pt ring, 1.5 pt, a quarter open | 1.75 pt arc, 0.7 turn | 1.5 pt ring, 0.75 turn |
| icon stroke | 2 / 24 on buttons (plus, arrow, ellipsis), 1.75 / 24 on copy, trash, alert | 1.75 / 24 everywhere | `IconWeight::Medium` on buttons, `Regular` elsewhere |
| colour mixes | `color-mix(in oklab, …)` | sRGB blends | `arc_tokens::mix` / `faded` (OKLab), checked against the browser |
| resting shadow | 0 1 2 black 3.5% (dark 18%) | none | `ArcTokens::shadow_resting()` |

**Button**

| what | reference | Wave 0 | now |
| --- | --- | --- | --- |
| Primary fill / ink | foreground / background | accent / accent foreground | foreground / background |
| Danger | danger words on the surface inside the border | solid danger fill | outlined, danger ink |
| Ghost ink | text secondary (foreground on hover) | foreground | text secondary |
| Secondary ground | surface (dark 0.215) | raised surface (dark 0.24) | surface |
| type size | 13 pt at every size | Md 14, Lg 15 | 13 |
| Lg padding / radius | 18 / 16 | 20 / 14 | 18 / 16 |
| Sm radius / icon / gap | 12 / 16 / 8 | 14 / 14 / 6 | 12 / 16 / 8 |
| icon-only glyph | 18 pt in the 32 pt square | 14 | 18 |
| Primary disabled | the whole button at 0.52 | 0.45 | 0.52 (see *Kept*: fades) |
| Danger disabled ink | danger 55% into the muted surface | text muted | the mix |
| hover | Primary 0.91 + resting shadow; Secondary muted ground + shadow, border unchanged; Danger danger border | accent strong; border strong; blended fill | as the reference |

**ActionButton**: foreground fill and background ink (was the accent); padding 18 (16); type 13 (14); trailing slot 17
pt (16); 16 pt spinner; disabled 0.7 (0.45); edge counted.

**CopyButton**: a 32 pt pill (was 36 pt, radius 14) inside the 36 pt hit area; gap 8 (6); the copied check in the
success colour (foreground); the glyph stays at the leading padding and the word is centred in the widest word's room
(the whole content was centred); disabled is the whole control at 0.5 with its colours (was muted colours); Plain
in the secondary ink (foreground); surface ground and plain border on hover (raised surface, strong border).

**ConfirmMorph**: 32 pt high (40) with 24 pt chips (36) inset 4 pt (2), parts 2 pt apart (4–8), chip padding 12
(14), type 13 (14); the resting icon in the secondary ink, 14 / 16 pt either side; Confirm as danger at 13% under
danger words (a solid danger chip), Cancel in the secondary ink; the pending face's open loader and words in the
secondary ink; done as a success disc with a tick (a bare check); the error words in the foreground (danger) after an
alert icon (none); the resting shadow; disabled keeps the raised surface with a subtle border and no shadow (muted
surface); the countdown's ring (none) running down from full, its seconds in the foreground after the words in the
secondary ink; a held Confirm rests as the confirm chip (an outlined chip).

**HoldToConfirm**: padding 18 (16), type 13 (14), icon 18 (16); Danger draws danger words inside a danger 32% border
and fills with danger under the background's ink (foreground words, plain border, contrast-picked ink); Neutral fills
with the foreground inside the strong border (the accent); surface ground (raised), hover danger 6% into the surface
(muted); disabled 0.5 (0.6); the edge drawn under the fill so the fill covers it as in the reference.

## Kept on purpose

| component | difference | measured | why it stays |
| --- | --- | --- | --- |
| all | glyph rasterisation inside words | the red inside every label in the heat maps; nothing outside the word boxes | Core Text and Chrome antialias and hint differently; same font, size, weight, tracking and position |
| all | label advances | −1.30 … +1.14 pt per label (Core Text − Chrome, same Inter file); the control's width follows (residual ≤ 0.5 pt) | the host's text engine measures the words; a control sized to its words must take those words' width |
| all with icons | icon shapes | trash, copy, plus, arrow-right, more-horizontal, alert-circle drawn from `invar/icons` | icons come from `invar/icons` (AGENTS.md §1); sizes, stroke widths, colours and positions match |
| Primary, ActionButton | whole-control fade (disabled, Primary hover) | exact over the page background | Invar fades each node on its own (no group opacity): these two draw the colours the whole fade gives over the background; on another ground they are off by (ground − background) × (1 − alpha) |
| CopyButton, HoldToConfirm | disabled fade per node | ink, fill and edge within 2/255 of the reference, light and dark | same reason; they sit on nearly the page's colour, so fading each node is within a step or two of fading the whole |
| Button Sm, CopyButton | 36 pt hit area round the 32 pt visual | invisible | desktop room rule (AGENTS.md §1) |
| spinners, countdown, half-held | phase and progress | where the spinner points, how far the ring and the fill have run | they move; the picture is taken at a moment the browser and the film cannot share |
| focus rings | ring position | width 2, gap 2, colour accent strong at 72% all match; the ring inherits the label-advance offset of the edge | follows the control's edge |
| ConfirmMorph | 32 pt high with 24 pt chips, under the 36 pt room rule (AGENTS.md §1) | 32 / 24 pt, as the reference measures (Wave 0 drew 40 / 36) | kept one to one with the published control (`--control-height-sm`, chips 8 pt shorter); a hit area taller than the visual needs presses that reach past the pill's clip, a follow-up for the hit areas, not for the look |
| HoldToConfirm | the preview's default tone | the preview uses an `accent` tone the specification does not have | the specification's tones (danger, the default; neutral) are compared, set on the preview with `data-tone` |

## Decided

- **Typeface: the host's UI face stays.** Arc's words are Inter (`--font-body`); Invar Arc sets them in the host's UI
  face (SF Pro on Apple) and does not ship Inter with `arc_tokens` (about 1.3 MB for four weights in every app and
  Wasm build; an app that wants Inter sets it as its UI face). The parity cells load Inter so the comparison isolates
  geometry and colour from type.
- **Group opacity goes upstream.** A faded control drawn as one layer needs a framework primitive (`AFK-surf/invar`);
  until it lands the resolved colours above stand.

## Every case (neutral)

Widths are the detected extent in the Invar picture (for bare controls, Ghost and Plain, the glyphs' extent).

| theme | case | reference w × h (pt) | Wave 0 w | now w | changed > 16, Wave 0 → now | outside words and icons > 16, Wave 0 → now | RMSE, Wave 0 → now |
|---|---|---|---|---|---|---|---|
| light | button/primary-md | 119.31 × 40.0 | 124.0 | 118.0 | 15.41% → 1.24% | 8.57% → 0.35% | 30.8 → 12.2 |
| light | button/secondary-md | 99.98 × 40.0 | 103.0 | 99.0 | 1.70% → 0.71% | 0.47% → 0.10% | 19.3 → 7.0 |
| light | button/ghost-md | 70.08 × 40.0 | 38.5 | 35.5 | 0.73% → 0.39% | 0.00% → 0.00% | 11.9 → 4.6 |
| light | button/danger-md | 72.97 × 40.0 | 75.0 | 73.0 | 9.12% → 0.45% | 5.85% → 0.05% | 47.1 → 3.9 |
| light | button/secondary-sm-leading | 104.22 × 32.0 | 100.0 | 104.0 | 2.19% → 1.52% | 0.91% → 0.70% | 21.3 → 11.7 |
| light | button/primary-md-trailing | 112.98 × 40.0 | 116.0 | 113.0 | 14.61% → 1.59% | 8.16% → 0.75% | 30.4 → 19.7 |
| light | button/ghost-sm-icon-only | 32.00 × 32.0 | 10.0 | 12.0 | 0.10% → 0.07% | 0.00% → 0.00% | 4.2 → 3.0 |
| light | button/secondary-lg | 72.45 × 44.0 | 80.0 | 73.0 | 1.69% → 0.78% | 0.90% → 0.37% | 16.0 → 8.4 |
| light | button/secondary-sm | 91.31 × 32.0 | 91.0 | 91.0 | 1.57% → 1.44% | 0.62% → 0.61% | 13.6 → 12.0 |
| light | button/secondary-sm-loading | 91.31 × 32.0 | 91.0 | 91.0 | 1.00% → 0.89% | 0.62% → 0.61% | 11.6 → 8.5 |
| light | button/secondary-sm-disabled | 78.83 × 32.0 | 79.0 | 79.0 | 0.98% → 0.89% | 0.28% → 0.27% | 6.8 → 5.8 |
| light | button/primary-md-disabled (forced) | 119.31 × 40.0 | 124.0 | 118.0 | 15.46% → 1.03% | 8.53% → 0.30% | 17.4 → 6.4 |
| light | button/ghost-md-disabled (forced) | 70.08 × 40.0 | 38.5 | 35.5 | 0.58% → 0.37% | 0.00% → 0.00% | 6.8 → 3.6 |
| light | button/danger-md-disabled (forced) | 72.97 × 40.0 | 75.0 | 73.0 | 1.10% → 0.34% | 0.23% → 0.02% | 7.1 → 2.0 |
| light | button/primary-md-focus | 119.31 × 40.0 | 132.0 | 126.0 | 16.83% → 1.74% | 10.00% → 0.86% | 34.7 → 13.8 |
| light | button/primary-md-hover | 119.31 × 40.0 | 124.0 | 118.0 | 2.46% → 1.23% | 0.83% → 0.35% | 27.6 → 11.0 |
| light | button/secondary-md-hover | 99.98 × 40.0 | 103.0 | 100.0 | 2.12% → 0.62% | 0.90% → 0.01% | 19.2 → 6.8 |
| light | button/ghost-md-hover | 70.08 × 40.0 | 72.0 | 70.0 | 0.64% → 0.43% | 0.00% → 0.00% | 12.5 → 6.5 |
| light | button/danger-md-hover | 72.97 × 40.0 | 75.0 | 74.0 | 9.18% → 0.85% | 5.85% → 0.42% | 46.1 → 5.8 |
| light | action-button/idle | 148.31 × 40.0 | 148.0 | 147.0 | 18.77% → 2.06% | 10.20% → 0.81% | 33.0 → 23.5 |
| light | action-button/pending | 104.30 × 40.0 | 101.0 | 104.0 | 12.97% → 1.52% | 7.77% → 0.65% | 28.7 → 19.5 |
| light | action-button/success | 100.73 × 40.0 | 97.0 | 101.0 | 12.51% → 1.20% | 7.52% → 0.61% | 27.8 → 17.0 |
| light | action-button/focus | 148.31 × 40.0 | 156.0 | 155.0 | 20.07% → 3.49% | 11.49% → 2.24% | 36.5 → 28.7 |
| light | copy-button/outline | 106.42 × 32.0 | 104.0 | 106.0 | 2.71% → 1.47% | 1.38% → 0.55% | 19.8 → 13.4 |
| light | copy-button/outline-copied | 106.42 × 32.0 | 104.0 | 106.0 | 2.35% → 1.21% | 1.40% → 0.55% | 17.6 → 10.6 |
| light | copy-button/plain-icon-only | 32.00 × 32.0 | 13.0 | 13.0 | 0.36% → 0.32% | 0.00% → 0.00% | 8.1 → 6.3 |
| light | copy-button/outline-disabled (forced) | 106.42 × 32.0 | 104.0 | 106.0 | 1.91% → 0.80% | 0.71% → 0.00% | 10.3 → 6.8 |
| light | copy-button/outline-focus | 106.42 × 32.0 | 112.0 | 114.0 | 5.55% → 2.50% | 4.21% → 1.58% | 32.7 → 18.5 |
| light | confirm-morph/idle | 139.02 × 32.0 | 150.0 | 140.0 | 4.14% → 2.07% | 1.94% → 0.63% | 26.0 → 13.9 |
| light | confirm-morph/confirming | 253.22 × 32.0 | 271.0 | 254.0 | 13.01% → 3.38% | 4.56% → 0.94% | 46.6 → 14.1 |
| light | confirm-morph/pending | 110.45 × 32.0 | 112.0 | 111.0 | 2.93% → 1.30% | 1.49% → 0.49% | 17.1 → 8.3 |
| light | confirm-morph/done | 161.80 × 32.0 | 164.0 | 162.0 | 4.13% → 1.83% | 1.98% → 0.59% | 24.5 → 12.8 |
| light | confirm-morph/error | 204.67 × 32.0 | 190.0 | 206.0 | 5.64% → 3.18% | 2.37% → 0.85% | 28.3 → 21.2 |
| light | confirm-morph/counting | 194.66 × 32.0 | 181.0 | 194.0 | 5.39% → 2.73% | 2.24% → 0.75% | 27.2 → 15.0 |
| light | hold-to-confirm/rest (forced) | 148.34 × 40.0 | 150.0 | 150.0 | 4.26% → 2.89% | 1.85% → 1.34% | 25.0 → 14.7 |
| light | hold-to-confirm/half-held (forced) | 143.89 × 38.8 | 146.0 | 145.0 | 4.29% → 3.15% | 1.96% → 1.47% | 22.0 → 15.9 |
| light | hold-to-confirm/confirmed (forced) | 110.84 × 40.0 | 108.0 | 112.0 | 2.62% → 1.39% | 1.36% → 0.65% | 19.6 → 12.0 |
| light | hold-to-confirm/neutral (forced) | 148.34 × 40.0 | 150.0 | 150.0 | 4.01% → 2.84% | 1.82% → 1.28% | 27.9 → 20.6 |
| light | hold-to-confirm/focus (forced) | 148.34 × 40.0 | 158.0 | 158.0 | 6.12% → 4.55% | 3.71% → 3.01% | 31.7 → 23.1 |
| light | hold-to-confirm/disabled (forced) | 148.34 × 40.0 | 150.0 | 149.5 | 3.45% → 2.60% | 1.16% → 1.22% | 9.7 → 7.4 |
| dark | button/primary-md | 119.31 × 40.0 | 124.0 | 118.0 | 15.40% → 1.23% | 8.57% → 0.35% | 30.0 → 11.0 |
| dark | button/secondary-md | 99.98 × 40.0 | 103.0 | 99.0 | 1.46% → 0.66% | 0.25% → 0.06% | 17.1 → 6.2 |
| dark | button/ghost-md | 70.08 × 40.0 | 38.5 | 35.5 | 0.72% → 0.39% | 0.00% → 0.00% | 10.8 → 4.4 |
| dark | button/danger-md | 72.97 × 40.0 | 75.0 | 73.0 | 9.11% → 0.45% | 5.85% → 0.03% | 44.1 → 3.6 |
| dark | button/secondary-sm-leading | 104.22 × 32.0 | 100.0 | 104.0 | 2.03% → 1.46% | 0.75% → 0.66% | 18.7 → 10.4 |
| dark | button/primary-md-trailing | 112.98 × 40.0 | 116.0 | 113.0 | 14.60% → 1.58% | 8.15% → 0.74% | 29.7 → 17.9 |
| dark | button/ghost-sm-icon-only | 32.00 × 32.0 | 10.0 | 12.0 | 0.09% → 0.07% | 0.00% → 0.00% | 3.9 → 2.8 |
| dark | button/secondary-lg | 72.45 × 44.0 | 80.0 | 73.0 | 1.33% → 0.74% | 0.55% → 0.34% | 14.2 → 7.5 |
| dark | button/secondary-sm | 91.31 × 32.0 | 91.0 | 91.0 | 1.42% → 1.39% | 0.49% → 0.57% | 12.0 → 10.7 |
| dark | button/secondary-sm-loading | 91.31 × 32.0 | 91.0 | 91.0 | 0.85% → 0.85% | 0.49% → 0.57% | 10.3 → 7.6 |
| dark | button/secondary-sm-disabled | 78.83 × 32.0 | 79.0 | 79.0 | 0.97% → 0.86% | 0.29% → 0.27% | 5.7 → 4.9 |
| dark | button/primary-md-disabled (forced) | 119.31 × 40.0 | 124.0 | 118.0 | 15.44% → 1.00% | 8.52% → 0.28% | 17.1 → 5.8 |
| dark | button/ghost-md-disabled (forced) | 70.08 × 40.0 | 38.5 | 35.5 | 0.57% → 0.36% | 0.00% → 0.00% | 6.3 → 3.3 |
| dark | button/danger-md-disabled (forced) | 72.97 × 40.0 | 75.0 | 73.0 | 1.10% → 0.34% | 0.23% → 0.03% | 6.0 → 1.8 |
| dark | button/primary-md-focus | 119.31 × 40.0 | 132.0 | 126.0 | 16.82% → 1.73% | 9.98% → 0.85% | 33.4 → 12.5 |
| dark | button/primary-md-hover | 119.31 × 40.0 | 124.0 | 118.0 | 2.45% → 1.19% | 0.83% → 0.35% | 25.3 → 10.1 |
| dark | button/secondary-md-hover | 99.98 × 40.0 | 103.0 | 99.0 | 2.17% → 0.64% | 0.96% → 0.05% | 16.7 → 5.9 |
| dark | button/ghost-md-hover | 70.08 × 40.0 | 72.0 | 70.0 | 0.64% → 0.41% | 0.01% → 0.00% | 10.9 → 5.6 |
| dark | button/danger-md-hover | 72.97 × 40.0 | 75.0 | 74.0 | 8.62% → 0.85% | 5.35% → 0.43% | 41.6 → 5.4 |
| dark | action-button/idle | 148.31 × 40.0 | 148.0 | 147.0 | 18.76% → 2.05% | 10.19% → 0.81% | 32.7 → 21.4 |
| dark | action-button/pending | 104.30 × 40.0 | 101.0 | 104.0 | 12.98% → 1.49% | 7.03% → 0.64% | 28.4 → 17.6 |
| dark | action-button/success | 100.73 × 40.0 | 97.0 | 101.0 | 12.50% → 1.18% | 7.51% → 0.60% | 27.6 → 15.5 |
| dark | action-button/focus | 148.31 × 40.0 | 156.0 | 155.0 | 20.04% → 3.47% | 11.47% → 2.23% | 35.7 → 26.1 |
| dark | copy-button/outline | 106.42 × 32.0 | 104.0 | 106.0 | 2.06% → 1.44% | 0.73% → 0.52% | 17.4 → 12.0 |
| dark | copy-button/outline-copied | 106.42 × 32.0 | 104.0 | 106.0 | 1.70% → 1.16% | 0.76% → 0.52% | 15.4 → 9.2 |
| dark | copy-button/plain-icon-only | 32.00 × 32.0 | 13.0 | 13.0 | 0.36% → 0.29% | 0.00% → 0.00% | 7.4 → 6.0 |
| dark | copy-button/outline-disabled (forced) | 106.42 × 32.0 | 104.0 | 106.0 | 1.88% → 0.77% | 0.73% → 0.00% | 9.8 → 6.0 |
| dark | copy-button/outline-focus | 106.42 × 32.0 | 112.0 | 114.0 | 4.89% → 2.45% | 3.56% → 1.54% | 29.4 → 16.6 |
| dark | confirm-morph/idle | 139.02 × 32.0 | 150.0 | 140.0 | 3.24% → 1.83% | 1.07% → 0.43% | 22.6 → 12.2 |
| dark | confirm-morph/confirming | 253.22 × 32.0 | 271.0 | 254.0 | 11.74% → 2.95% | 3.43% → 0.77% | 42.1 → 12.4 |
| dark | confirm-morph/pending | 110.45 × 32.0 | 112.0 | 111.0 | 2.24% → 1.12% | 0.83% → 0.34% | 15.0 → 7.4 |
| dark | confirm-morph/done | 161.80 × 32.0 | 164.0 | 162.0 | 3.10% → 1.58% | 1.11% → 0.46% | 19.9 → 10.7 |
| dark | confirm-morph/error | 204.67 × 32.0 | 190.0 | 206.0 | 4.41% → 2.84% | 1.31% → 0.64% | 24.8 → 18.4 |
| dark | confirm-morph/counting | 194.66 × 32.0 | 181.0 | 194.0 | 4.18% → 2.39% | 1.25% → 0.59% | 23.8 → 13.3 |
| dark | hold-to-confirm/rest (forced) | 148.34 × 40.0 | 150.0 | 150.0 | 4.25% → 2.90% | 1.84% → 1.35% | 22.3 → 13.7 |
| dark | hold-to-confirm/half-held (forced) | 143.89 × 38.8 | 146.0 | 145.0 | 4.14% → 2.99% | 1.85% → 1.36% | 19.8 → 14.0 |
| dark | hold-to-confirm/confirmed (forced) | 110.84 × 40.0 | 108.0 | 112.0 | 2.62% → 1.40% | 1.36% → 0.65% | 18.8 → 11.6 |
| dark | hold-to-confirm/neutral (forced) | 148.34 × 40.0 | 150.0 | 150.0 | 3.98% → 2.81% | 1.79% → 1.26% | 24.4 → 18.3 |
| dark | hold-to-confirm/focus (forced) | 148.34 × 40.0 | 158.0 | 158.0 | 6.09% → 4.55% | 3.68% → 3.00% | 28.5 → 21.2 |
| dark | hold-to-confirm/disabled (forced) | 148.34 × 40.0 | 150.0 | 150.0 | 3.41% → 2.62% | 1.15% → 1.23% | 9.1 → 6.9 |

Violet: the same 80 cells, changed > 16 6.11% → 1.57%, outside words and icons 3.19% → 0.64%; the focus rings take the
violet strong accent at 72% exactly as the reference.
