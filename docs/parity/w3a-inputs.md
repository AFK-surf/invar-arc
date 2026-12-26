# Wave 3A parity: inputs

Overview: [`shots/w3a-light.png`](../../shots/w3a-light.png), [`shots/w3a-dark.png`](../../shots/w3a-dark.png) (all 21
inputs at rest, the select's list open). The per-component triptychs (reference | Invar Arc | ×4 heat map) are
regenerated rather than committed (see Method).

## Method

Reference: each component's live preview captured once per theme with local headless Chrome over CDP at 2×
(`node scripts/capture_uiarc_scene.mjs --preview --slugs <slug,...>`): `preview.png` plus `preview.json` (every element's box,
type, colours, borders, radii, padding and shadow read from the DOM).

Ours: `ARC_SHOTS_SET=w3a-px ARC_SHOTS_OUT=<dir> $PIONC run packages/arc_shots` draws each input on Metal at 2× in a
frame the preview's size (neutral accent, the demo's words). Six demos show the component alone in the preview
(input, textarea, password field and strength, search field, expanding search); they are compared over the whole
preview. Fifteen demos wrap the component in a scene of their own (a card, a form, an inspector panel, an issue
sheet): there the component alone is drawn where the demo draws it (`w3a_px_place`) and only its box, padded 12 pt,
is compared (`FOCUS` in `scripts/parity_px.py`), the scene's own ground standing in for the frame's around it.

Compare: `python3 scripts/parity_px.py --wave w3a --cand <dir> --out <dir>/parity` aligns the candidate by the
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
| Phone input, opening and closing | the chevron was laid out in the full-width row, so the growing panel cut it off; on close the panel went at once | one 16 pt chevron, its centre 20 pt in from the panel's right edge as that stands, turning half round on the smooth spring behind the edge's snappy one; on close the panel shrinks back to the button the same way, the flag and code whole from its first frame, the search words gone at once |
| Tag input | control 42 pt, tags 1 pt left, label 9 pt in, 1.75 stroke crosses | 44 pt (7 pt inside the 1 pt edge), tags at 111.8 pt, label 10 pt in, 2.0 stroke crosses |
| Mention input | 21 pt line, 11 / 14 pt in (42 pt field) | 24 pt line, 12 / 15 pt to the words (48 pt field) |
| Shortcut recorder | flat caps on the surface | caps on the raised surface with the reference's 2 pt foot |
| Multi-select | chip stretched to its slot (5 pt wide), 1.75 stroke chevron / clear | chip as wide as its words (54 pt), 2.0 stroke |
| Chip group | check stroked 2.5 / 14 of 24 too thick | 2.5 / 24 of 14 pt as lucide draws it |
| Scrub input | value written with the fine step's places ("100.0") | the step's places with trailing zeros dropped ("100", "12.5") |
| Floating lists (select, combobox, multi, morph, money, phone, mention) | ground faded in with the panel: words under an opening menu showed through | opaque ground from the first frame, settling 6 pt and 0.97 → 1 instead of fading (the words-over gate) |
| Every key handler | answered keys while another control had the focus (keys reach every handler, topmost first) | answers only while the focus is in it (or its list is open / it is recording) |

**Fixed against the reference's computed styles and frames**

| Where | Now, as measured |
| --- | --- |
| Combobox | a chosen person's 24 pt picture leads the field and every row, 8 pt before the name; the ground is muted under the pointer; clearing also opens the list; 14 pt check |
| Select, morph select | options take a person's picture (`icon="portrait:<slug>"` or `"image:<key>"`), 20 pt in the trigger and the rows |
| Floating lists of the combobox and multi-select | in from 6 pt above and 0.97, the opacity over 140 ms; out over 80 ms to 4 pt above and 0.98 |
| Morph select, searching | the lid keeps the turned accent chevron (it closes) in place of a cross; the value fades out over 80 ms, then the search words in over 140 ms, and back |
| Morph select | the resting shadow grows into the floating one over 180 ms; the chevron turns on a spring of its own and is muted at once on closing; the options go evenly over 100 ms; the ground is muted under the pointer; Escape shows the focus outline, 2 pt inside the edge; closing, the edge firms over 140 ms and the chosen row's ground goes at once |
| Number field, quantity morph | the minus as long as the plus (12 pt), both 1 pt thick |
| Multi-select, chip group, radio cards, quantity | chosen words, chips, card ground and icon, "Add" and "+" in the accent; colours ease over 140 ms |
| Radio cards | 18 pt icon, price 14 / 500, words 17 / 15 pt in |
| Quantity morph | the bin and signs from the icon set at 16 pt with 1.5 lines; width grows on the morph spring, shrinks on the snappy one; one "+" throughout |
| Number field | digits 20 / 500 (15 / 500 small), rolling one em apart through a window 0.2 em past their line whose outer fifths fade; the edge firms while the pointer is anywhere over the control |
| Mention input, password field | 13 pt on a 24 pt line, 15 / 12 pt in; dots 13 pt in |
| Inline edit | a 32 pt edit button always shown, its 16 pt icon the box with a pen |
| Phone input | the field keeps its focused edge while the picker is open and closing; a hairline between the code and the number; flags at 0.8 of their line |
| Billing toggle | the badge's hairline changes at once, its ground and words over 140 ms |
| What goes, on screen as it goes | rows, panes and words with a `leave` are taken away at once unless the change is made in `view::transition`: chip rows and their fold label, the scrub input's unit, the inline edit's words and actions, the number field's limit note now make theirs in one (`arc_parts::moves_by`) and fade as the reference's do |
| Number field, a note with a figure in it | only that figure changes: the old one lifts 0.3 em away over 140 ms, the new one comes from the other side over 180, both out of focus off their place; the words after it slide |
| Fields' helper and error words | on a line 1.45 of their size |
| Form field | the hint and "Required" tracked as the page's words; the message's mark 14 pt; a new message rises 4 pt and the old one drops 3 pt, each out of focus as far as it is from its place |
| Input, password field | the edge eases over 140 ms both ways; the ring of the reveal button is its own; the password's words change at once as the slash is drawn |
| Inline edit | the line is as tall as its words, whatever stands past them (28 pt for a title); a multi-line one holds the room of its two actions, 68 pt, from the start; the actions 36 pt apart; after Enter or Escape the focus is back on the words with its outline, after a press without; Save 9 % darker under the pointer |
| Inline edit, saved | the check comes 60 ms after the spinner starts to go and is drawn over 140 ms; the spinner's line is 1 pt |
| Chip group, tag input | a chip's check slot and a tag take their full room at once and the others glide there; a tag blurs in and out, the line it leaves closes over the snappy spring |
| Tag input | 10 / 5 pt in, a 14 pt cross with a 1.6 pt line, its own ground under the pointer, the edge eased |
| Password strength | the bars grow from the start and take their colour as they do; a rule's disc springs from 0.7 while its check is drawn over 160 ms; "11 more" muted, there over 160 ms |
| Shortcut recorder | caps of a face on a rim, 2 pt of it at the foot; lit, the rim is 54 % accent, the words the strong accent, the cap 1 pt down on its foot; a Reset button before the clear one, both 32 pt; the message opens on the smooth spring |
| Search field | the clear button 32 pt round a 16 pt cross, there over 140 ms without growing |
| Money input | a digit that joins opens its column from nothing, cut at its edge, as the others roll; what rolls is out of focus off its place; the sign 1.5 pt further in |
| Mention input | suggestions stand under the sign typed and pop out of it, from 0.96 on the snappy spring; best matches first by any word's start; Tab chooses as Enter does |
| Scrub input | the unit's button holds the focus once pressed and the field shows itself in use then too; a refused entry shakes |
| Chip group | the check drawn over the last seven tenths of its slot's opening; the height follows the rows, cut only while it goes, and is there at once where the group itself is made narrower or wider |
| Chip group, a chip let go | its check is drawn back in from its end (none of it left after 0.3 of the slot's way) as it shrinks into the blur; ground and edge ease back over 140 ms |
| Chip group, unfolding and folding | the chips that come lie over the fold chip as it goes by under them; folding, the glide is set off again as the chips that went are let go, within 0.5 pt of the reference in every frame (0.22 pt unfolding); what goes is down to 0.31, 0.07 and 0.01 in its first three frames |
| Words that change in place (the fold chip's, the scrub input's unit, the inline edit's words) | one part, `arc_parts::words_in_turn`: the old ones fade evenly over the time the reference gives them, the new ones start once 8 % of them is left and are there when the reference's are |
| Number field, the figure in the note | clears over 380 ms, its lift and blur over in 140 (all of it was there in 180 ms); it takes its turn as the other words do (`words_turn`) |
| Scrub input | `min` and `max` may follow the unit (`min_by`, `max_by`): 0 to 120 px and 0 to 50 % in the demo, so 18 px (0.15 of the track) becomes 13.6 % (0.27) |
| Scrub input | the track stands where a drag lets go (it went back up to 9 pt and came again), and only a set value glides |
| Mention input, a name chosen | the caret is there from the first frame, its blinking begun again |
| Inline edit | the outline of the words lies whole over the frame that narrows round them; after "Try again" the error row goes over 80 ms |
| Password field | its edge goes to the foreground under the pointer and to the accent in use, over 140 ms each way (it stayed grey, and turned at once); the eye takes the accent only while the words are shown |
| Inline edit, a save that fails | the words typed fade out whole (they were cut to "Atlas web a…") |
| Inline edit, saving | the words fade to half over 140 ms from the frame the field goes (they stood at half at once) |
| Scrub input, in use on a dark page | its edge is the lighter blue of `link_accent`, `#59A4FF` (it was the accent, `#297CEF`) |
| Password strength | the field shakes as an error arrives |

**Kept on purpose**

| Difference | Measured | Why |
| --- | --- | --- |
| Form field, a message replaced | the new words come 2 to 3 frames after the old have gone | The words-over-words gate. |
| Form field, dark: the focused edge | the input's accent; the reference demo's own field draws a lighter blue | The field here is `Input`, whose edge matches the reference's own Input page. |
| Form field, Save pressed | our field keeps the focus, the reference demo's loses it | Pressing a button takes no focus from a field here. |
| Glyph shapes and advances | "Atlas web app" 20 / 500: 127.4 pt here, 132.2 pt in the reference; "Monthly" 13 / 500 ≈ 3 pt narrower | Invar draws with the platform UI face; the reference uses its web font. Sizes, weights and line heights match; the billing toggle's track is ≈ 6 pt narrower for this alone. |
| Radio card corners 25 pt (grid) / 23 pt (list), reference 20 pt; the list's indicator and meta on the label's line (reference centred) | 5 / 3 pt of corner, 9 pt of indicator | The craft gate's concentric-corner law (an 18 pt round indicator 16 / 14 pt in) and its first-line rule. |
| Number field steppers 34 pt (reference 30 pt), password reveal 9 / 11 pt corners, shortcut caps 7 pt in with 7 pt corners (reference 9 pt in, 8 pt corners), phone button 34 pt / 11 pt corners | 2–4 pt | The same concentric law: inner radius = outer radius − inset, inset equal on both edges. |
| One selection ring per radio card (fades and settles from 0.97) rather than one ring gliding between cards | motion only | Invar has no primitive yet for a node following another's laid box; the glide is upstream work. |
| Morph select: the chosen label rolls in the trigger but does not fly out of the list | motion only | Same: no laid-box follow primitive. |
| Morph select and radio card icons: clock, eye, check-circle, close, circle | glyph only | `invar/icons` has no circle-dashed / circle-dot / circle-x; added upstream before swapping. |
| Scrub input: Shift / Alt do not change the step mid-drag | behaviour | `view::Drag` carries no modifiers; ↑ ↓ with Shift / Alt do. |
| Chip group: ↑ ↓ do not move between chips | behaviour | The toggle group's roving focus is horizontal and its stepping is not exposed. |
| Function keys are not exempt from `require_modifier` | behaviour | The key codes reported by hosts have no function keys yet. |
| Password dots 0.085 pt wider apart; the "+" 0.5 pt up and left | drawn width | The dot glyph's own advance; the reference's lines are snapped to whole pixels. |
| Lists that scroll fade at the cut edge (the reference cuts hard) | drawn edge | The shared scroll container's behaviour. |
| Quantity morph, closing: the leaving digit goes at once (the reference slides it under the returning words) | motion only | Two lines of words never lie over each other. |
| ShortcutList / ShortcutKbd not built | scope | The wave brief lists the recorder; ShortcutKeys (caps with a spoken label) ships with it. |
| Words that change in place: the new ones start once the old ones are down to 8 % (the reference crosses them) | 32 to 57 ms later, there at the same moment | Two lines of words never lie over each other. |
| Number field, the figure in the note: the new one starts 57 ms after the change (the reference's after about 20 ms) | 0.38 for 0.55 in the sixth frame, within 0.04 from the seventh on, up and down alike | Two figures never lie over each other. The reference's clears over some 430 ms (0.43, 0.55, 0.64, 0.72, 0.79, 0.84 from its fifth frame on, 0.95 after 220 ms) while its lift and blur are over by the fifth. |
| A field's own words are set without the reference's −0.005 em | about 1 pt over a long value | The text field has no tracking of its own; the caret is as tall as the line for the same reason. |
| A mention in the field has no padding and square ends | 2 pt a side | A set of words in a field carries a ground but no room or corners. |
| Inline edit, a multi-line one's pencil leaves from where it stood (the reference's fades from the middle of the two actions' column) | about 18 pt, over 80 ms | What leaves never jumps first. |
| Chip group, unfolding: the words of a chip the fold chip's old words cross show 57 ms after its ground | 3 frames, "Icons" in the demo | Two lines of words never lie over each other; the other chips' words come with their ground. |
| Chip group, folding: the fold chip loses its hover ground as the press lands | about 10 frames | The pointer's place is asked within the row as it is laid from then on, and the chip is drawn outside it until it arrives. |
| The reveal button's eye has a filled pupil (the reference's is a ring) | glyph only | The icon set's own eye. |
| Shortcut recorder: "Press keys" is gone before the caps show (the reference crosses them) | 2 frames | Two lines of words never lie over each other. |
| Shortcut recorder: a new cap waits 48 ms where another crosses its place | motion only | The same rule; the reference's run into one another. |
| Password strength: the first bar starts in its own colour (the reference passes through orange) | 4 frames | The colour of a strength never reached would be said. |
| Text area: a press under the last line puts the caret before its last character | the caret 4 pt to the left | The framework's own caret placing. |
| Scrub input, dragging: the system's resize pointer | drawn cursor | The reference locks the pointer and draws its own. |
