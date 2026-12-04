# Wave 3A parity: inputs

Overview: [`shots/w3a-light.png`](../../shots/w3a-light.png), [`shots/w3a-dark.png`](../../shots/w3a-dark.png) (all 21
inputs at rest, the select's list open). The per-component triptychs (reference | Invar Arc | ×4 heat map) are
regenerated rather than committed (see Method).

## Method

Reference: each component's live preview captured once per theme with local headless Chrome over CDP at 2×
(`node scripts/capture_uiarc_preview.mjs --slugs <slug,...>`): `preview.png` plus `preview.json` (every element's box,
type, colours, borders, radii, padding and shadow read from the DOM).

Ours: `ARC_SHOTS_SET=w3a-px ARC_SHOTS_OUT=<dir> $PIONC run packages/arc_shots` draws each input on Metal at 2× in a
frame the preview's size (neutral accent, the demo's words). Six demos show the component alone in the preview
(input, textarea, password field and strength, search field, expanding search); they are compared over the whole
preview. Fifteen demos wrap the component in a scene of their own (a card, a form, an inspector panel, an issue
sheet): there the component alone is drawn where the demo draws it (`w3a_px_place`) and only its box, padded 12 pt,
is compared (`FOCUS` in `scripts/preview_parity.py`), the scene's own ground standing in for the frame's around it.

Compare: `python3 scripts/preview_parity.py --wave w3a --cand <dir> --out <dir>/parity` aligns the candidate by the
best integer offset, then counts pixels changed by more than 2 and 16 (of 255), and the same with the reference's
words and icons set apart ("outside words": what geometry, ground, edges, radii and shadows leave). It writes
`<out>/w3a/<slug>-<theme>.png` triptychs and `<out>/w3a-parity-<theme>.png` sheets; those are several MB and are
not committed.

## Metrics after the fixes

| Component | RMSE light / dark | changed >2 light / dark | changed >16 light / dark | outside words >16 light / dark |
| --- | --- | --- | --- | --- |
| input | 7.97 / 6.93 | 0.87 % / 0.87 % | 0.79 % / 0.77 % | 0.075 % / 0.075 % |
| textarea | 12.78 / 11.24 | 1.31 % / 1.30 % | 1.21 % / 0.94 % | 0.075 % / 0.075 % |
| password-field | 8.59 / 7.52 | 0.68 % / 0.67 % | 0.60 % / 0.59 % | 0.225 % / 0.220 % |
| password-strength | 12.34 / 10.72 | 1.65 % / 1.55 % | 1.22 % / 1.17 % | 0.253 % / 0.247 % |
| search-field | 4.82 / 4.24 | 0.57 % / 0.57 % | 0.37 % / 0.36 % | 0.106 % / 0.102 % |
| expanding-search | 2.68 / 2.48 | 0.74 % / 0.73 % | 0.04 % / 0.04 % | 0.018 % / 0.017 % |
| inline-edit | 10.85 / 9.64 | 0.50 % / 0.50 % | 0.39 % / 0.38 % | 0.018 % / 0.018 % |
| number-field | 6.00 / 5.24 | 0.80 % / 0.70 % | 0.43 % / 0.41 % | 0.079 % / 0.076 % |
| money-input | 14.72 / 12.81 | 1.63 % / 1.57 % | 1.37 % / 1.28 % | 0.343 % / 0.330 % |
| phone-input | 7.80 / 6.87 | 1.02 % / 1.02 % | 0.92 % / 0.74 % | 0.106 % / 0.096 % |
| scrub-input | 1.89 / 1.99 | 1.43 % / 1.43 % | 0.23 % / 0.23 % | 0.078 % / 0.077 % |
| tag-input | 8.95 / 7.59 | 1.42 % / 1.41 % | 0.83 % / 0.84 % | 0.110 % / 0.096 % |
| mention-input | 5.16 / 4.60 | 0.96 % / 0.96 % | 0.51 % / 0.50 % | 0.170 % / 0.168 % |
| shortcut-recorder | 4.30 / 3.72 | 0.42 % / 0.45 % | 0.39 % / 0.30 % | 0.237 % / 0.163 % |
| select | 5.95 / 5.13 | 0.87 % / 0.86 % | 0.38 % / 0.37 % | 0.014 % / 0.013 % |
| combobox | 5.45 / 4.76 | 0.68 % / 0.67 % | 0.37 % / 0.20 % | 0.178 % / 0.019 % |
| multi-select | 6.56 / 5.56 | 0.91 % / 0.88 % | 0.46 % / 0.41 % | 0.079 % / 0.078 % |
| morph-select | 2.81 / 2.59 | 0.59 % / 0.59 % | 0.16 % / 0.16 % | 0.080 % / 0.079 % |
| chip-group | 8.03 / 7.41 | 0.99 % / 0.95 % | 0.57 % / 0.55 % | 0.080 % / 0.064 % |
| radio-cards | 14.04 / 12.72 | 2.73 % / 2.68 % | 1.36 % / 1.33 % | 0.513 % / 0.500 % |
| billing-toggle | 7.36 / 5.97 | 2.02 % / 2.19 % | 0.35 % / 0.36 % | 0.060 % / 0.068 % |

Nothing outside the words differs by more than 0.52 % in any input; the largest (radio cards, money input,
password strength) are the kept differences below.

**Fixed (were misses)**

| Where | Before | Now |
| --- | --- | --- |
| Inline edit | text 26 + 2 × 3 pt padding inside another 3 pt (38 pt tall), 8 pt in | 34 pt as the reference: 8 pt padding inside the 1 pt clear edge (9 / 4 pt to the words) |
| Money input | currency symbol cut to an ellipsis; digits at body tracking; "+ $10" chips | symbol slot sized to its glyph; display tracking (−0.03 em) on the resting digits; "+$10" chips |
| Phone input | 32 pt country button, no divider, number 8 pt right of the reference, sample "(415) …" | 34 pt button at least 79 pt wide, a 1 × 20 pt hairline 3 pt after it, number 12 pt after that (222.8 pt as the reference), sample "(201) 555-0123" |
| Tag input | control 42 pt, tags 1 pt left, label 9 pt in, 1.75 stroke crosses | 44 pt (7 pt inside the 1 pt edge), tags at 111.8 pt, label 10 pt in, 2.0 stroke crosses |
| Mention input | 21 pt line, 11 / 14 pt in (42 pt field) | 24 pt line, 12 / 15 pt to the words (48 pt field) |
| Shortcut recorder | flat caps on the surface | caps on the raised surface with the reference's 2 pt foot |
| Multi-select | chip stretched to its slot (5 pt wide), 1.75 stroke chevron / clear | chip as wide as its words (54 pt), 2.0 stroke |
| Chip group | check stroked 2.5 / 14 of 24 too thick | 2.5 / 24 of 14 pt as lucide draws it |
| Scrub input | value written with the fine step's places ("100.0") | the step's places with trailing zeros dropped ("100", "12.5") |
| Floating lists (select, combobox, multi, morph, money, phone, mention) | ground faded in with the panel: words under an opening menu showed through | opaque ground from the first frame, settling 6 pt and 0.97 → 1 instead of fading (the words-over gate) |
| Every key handler | answered keys while another control had the focus (keys reach every handler, topmost first) | answers only while the focus is in it (or its list is open / it is recording) |

**Kept on purpose**

| Difference | Measured | Why |
| --- | --- | --- |
| Glyph shapes and advances | "Atlas web app" 20 / 500: 127.4 pt here, 132.2 pt in the reference; "Monthly" 13 / 500 ≈ 3 pt narrower | Invar draws with the platform UI face; the reference uses its web font. Sizes, weights and line heights match; the billing toggle's track is ≈ 6 pt narrower for this alone. |
| Radio card corners 25 pt (grid) / 23 pt (list), reference 20 pt; the list's indicator and meta on the label's line (reference centred) | 5 / 3 pt of corner, 9 pt of indicator | The craft gate's concentric-corner law (an 18 pt round indicator 16 / 14 pt in) and its first-line rule. |
| Number field steppers 34 pt (reference 30 pt), password reveal 9 / 11 pt corners, shortcut caps 7 pt in with 7 pt corners (reference 9 pt in, 8 pt corners), phone button 34 pt / 11 pt corners | 2–4 pt | The same concentric law: inner radius = outer radius − inset, inset equal on both edges. |
| One selection ring per radio card (fades and settles from 0.97) rather than one ring gliding between cards | motion only | Invar has no primitive yet for a node following another's laid box; the glide is upstream work. |
| Morph select: the chosen label rolls in the trigger but does not fly out of the list | motion only | Same: no laid-box follow primitive. |
| Morph select and radio card icons: clock, eye, check-circle, close, circle | glyph only | `invar/icons` has no circle-dashed / circle-dot / circle-x; added upstream before swapping. |
| Scrub input: Shift / Alt do not change the step mid-drag | behaviour | `view::Drag` carries no modifiers; ↑ ↓ with Shift / Alt do. |
| Mention suggestions float under the field, not at the caret; Tab is taken by focus traversal | behaviour | The field exposes no caret rectangle; Enter chooses as well. |
| Chip group: ↑ ↓ do not move between chips | behaviour | The toggle group's roving focus is horizontal and its stepping is not exposed. |
| Function keys are not exempt from `require_modifier` | behaviour | The key codes reported by hosts have no function keys yet. |
| ShortcutList / ShortcutKbd not built | scope | The wave brief lists the recorder; ShortcutKeys (caps with a spoken label) ships with it. |
