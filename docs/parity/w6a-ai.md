# Wave 6A parity: the AI components

Overview: [`shots/w6a-light.png`](../../shots/w6a-light.png), [`shots/w6a-dark.png`](../../shots/w6a-dark.png) (all 30
components at rest with the twins' words and states, five columns, each under its slug). The reference | Invar Arc |
heat-map sheets of the audit below are several MB each and are not committed: draw them again with the commands under
Method.

## Method

Reference: the live preview of `https://uiarc.dev/components/<slug>` for each of the 30 slugs, captured whole at 2×,
light and dark, neutral accent (`scripts/uiarc_cases.mjs`, one `rest` case per slug, taken after the demo's own
opening: 1.8 s, 1 s for `connector-setup`, 9 s for `ask-your-data` so the chart is drawn, 30 s for `agent-timeline` so
the run has finished).

```sh
node scripts/capture_uiarc_ref.mjs --slug <slug> --cell 627.5x<preview height>
ARC_SHOTS_SET=w6a-px ARC_SHOTS_OUT=<dir> $PIONC run packages/arc_shots      # the twins, in Inter (the reference face)
python3 scripts/parity_px.py --wave w6a --cand <dir> [--only <slug>]  # aligned triples and a summary
python3 scripts/pixel_compare.py --ref <ref>/<slug>/light-neutral/rest.png --cand <dir>/px-<slug>-light.png --out-sbs <slug>.png
```

Ours: each component alone in a frame the size of the reference preview (muted ground, hairline, 20 pt corners),
placed where the demo places it, with the demo's words (`packages/arc_shots/src/w6a_px.pion`). The demos' own switches
(scenario tabs, Replay) are not drawn: the sheets compare the component. Demos that play a sequence are taken at the
same point of it (a frame chosen per slug in `w6a_px_frame`, the drive script in `w6a_px_script`).

Every component was read against its sheet, light and dark, and every miss outside the words and the marks was fixed
in the component (height, padding, radius, edge, ground, type size and weight, line height, gaps, icon size, the
reserved rooms of counters): the per-component fixes are listed below.

## Metrics

Share of pixels differing (strict > 2 / 255, loose > 16 / 255) and RMSE over RGB, whole reference frame:

| Component | light (strict / loose) | dark (strict / loose) | RMSE light / dark |
| --- | --- | --- | --- |
| `agent-status` | 2.97 % / 0.78 % | 2.93 % / 0.77 % | 11.4 / 9.8 |
| `tool-call` | 5.21 % / 2.63 % | 7.32 % / 2.95 % | 25.0 / 22.6 |
| `agent-plan` | 5.07 % / 4.12 % | 5.04 % / 4.07 % | 28.9 / 25.7 |
| `agent-timeline` | 9.54 % / 6.29 % | 9.58 % / 6.58 % | 32.4 / 28.0 |
| `context-window` | 15.15 % / 7.15 % | 19.31 % / 7.50 % | 39.8 / 36.0 |
| `reasoning-block` | 1.69 % / 0.61 % | 1.65 % / 0.59 % | 7.5 / 6.5 |
| `source-cards` | 12.62 % / 7.12 % | 29.50 % / 8.30 % | 44.3 / 44.5 |
| `model-card` | 12.43 % / 5.95 % | 12.38 % / 5.90 % | 36.0 / 31.4 |
| `ai-workflow` | 12.36 % / 9.06 % | 12.16 % / 8.86 % | 41.6 / 37.1 |
| `code-suggestion` | 13.10 % / 7.53 % | 34.09 % / 10.30 % | 33.9 / 31.7 |
| `ghost-text` | 12.77 % / 1.83 % | 12.67 % / 1.71 % | 18.9 / 17.0 |
| `response-feedback` | 20.59 % / 7.76 % | 20.61 % / 7.76 % | 50.0 / 44.8 |
| `generation-stats` | 2.14 % / 1.37 % | 2.12 % / 1.36 % | 15.9 / 14.1 |
| `dictation-button` | 5.75 % / 2.28 % | 5.90 % / 2.25 % | 22.9 / 20.2 |
| `speech-player` | 11.37 % / 6.86 % | 11.32 % / 6.83 % | 33.0 / 30.6 |
| `meeting-summary` | 13.34 % / 8.44 % | 13.30 % / 8.41 % | 50.1 / 44.7 |
| `reply-draft` | 24.80 % / 7.61 % | 24.46 % / 7.01 % | 43.5 / 38.8 |
| `image-generation` | 54.60 % / 21.06 % | 55.72 % / 20.85 % | 49.3 / 42.9 |
| `agent-handoff` | 13.08 % / 9.10 % | 13.06 % / 9.04 % | 44.1 / 39.2 |
| `pii-redaction` | 29.26 % / 5.57 % | 29.28 % / 5.57 % | 35.5 / 31.9 |
| `provider-keys` | 8.14 % / 3.84 % | 8.11 % / 3.77 % | 24.3 / 21.8 |
| `llm-cost-calculator` | 18.39 % / 6.48 % | 18.35 % / 6.58 % | 35.1 / 31.9 |
| `ai-translate` | 8.00 % / 6.62 % | 7.96 % / 6.56 % | 42.2 / 38.1 |
| `tldr-toggle` | 12.75 % / 10.90 % | 12.73 % / 10.82 % | 57.9 / 51.7 |
| `connector-setup` | 6.48 % / 4.84 % | 8.29 % / 4.71 % | 28.0 / 25.0 |
| `smart-form-fill` | 25.82 % / 6.46 % | 25.75 % / 6.02 % | 32.5 / 29.2 |
| `enrich-column` | 12.59 % / 5.27 % | 12.45 % / 5.25 % | 36.3 / 32.3 |
| `ticket-router` | 9.39 % / 6.08 % | 9.93 % / 5.71 % | 35.6 / 31.5 |
| `ask-your-data` | 9.85 % / 6.42 % | 14.07 % / 7.08 % | 30.4 / 27.1 |
| `agent-cursor` | 19.23 % / 10.90 % | 18.71 % / 10.99 % | 46.9 / 41.9 |

Median loose share: 6.4 % light, 6.6 % dark.

What is left in every row is, first, the words' own advances (Core Text against Chrome setting the same Inter files:
a line of body text is about 2 to 3 % narrower here, so a wrapped paragraph can break a word earlier or later and
everything under it moves by a line), then the kept differences below. The highest rows are the ones where a demo's
state is a moment of a simulation (`image-generation`'s procedural picture, `agent-cursor`'s cursors, `ticket-router`'s
ticket in hand) or where the reference draws brand marks and photographs.

## Fixed (were misses against the sheets)

| Component | What was off | Now |
| --- | --- | --- |
| `tldr-toggle` | body 15.5 pt / 1.6, header 6 pt short, the length slider without its stops, a footer in the full text | body 14 pt / 22 pt lines, 12 pt between paragraphs; the header's source / title / meta / controls on the reference's lines; stop dots on the track; the "written by" footer only once there is a summary |
| `connector-setup` | Connect drawn as an outline chip, rows 60 pt, the search field 16 pt round | Connect in the filled grey of the reference, 62 pt rows (58 while syncing, with the 2 pt progress line 44 pt in), a 40 pt capsule search field; the sync count in the room of its total |
| `smart-form-fill` | the pasted text at 15 pt, 4 pt low; source highlights all grey | 14 pt on 22 pt lines; review sources in the warning tint, confident ones in grey; the form 11 pt between rows |
| `enrich-column` | Stop sized to its label (the bar shifted when it became Re-run column), 46 pt rows, the value's link 20 pt further right | one width for every face of the bar's button, 44 pt rows plus the hairline, the row's run control always laid out (drawn on hover or focus) so the link sits where the reference's does |
| `ticket-router` | header 62 pt, the ticket card 185 pt tall, lane rows 52 pt apart; the second ticket assigned round robin from the lane's last assignee | header 46 pt, the ticket in a fixed 90 pt room and its labels in a fixed 48 pt one (170 pt in all), lane rows 56 pt apart; round robin from the lane's first assignee, as the reference assigns |
| `ask-your-data` | the plot 26 pt wider than its room, labels under the axis 15 pt low, the switch beside the title on a 521 pt card | the plot inside the stage's padding, x labels 12 pt under the baseline, the narrow layout below 540 pt of card (520 of content) with the switch full width over the legend |
| `agent-cursor` | body 15 pt (a line too many), 12 pt under each heading | body 16 pt on 24 pt lines, a paragraph straight under its heading, 12 between paragraphs, 20 above a heading |
| dark grounds, last round (strict share before → after) | `ticket-router`'s ticket card on the surface and its lanes on the muted ground; `code-suggestion`'s editor and `ask-your-data`'s field on the surface; `connector-setup`'s open row fully muted | the reference's grounds: the raised surface for the ticket, the muted ground mixed 62 % into the surface for the lanes, the page background for the editor and the field, the muted ground mixed 72 % for the open row, 60 % for the SQL well (dark strict: `ticket-router` 58.98 → 9.93 %, `code-suggestion` 55.83 → 34.09 %, `connector-setup` 13.76 → 8.29 %, `ask-your-data` 18.30 → 14.07 %) |
| `source-cards` (twin) | the sources drawn on the frame's ground without the demo's answer card | the demo's answer card: the question over the sources, the answer's code and citations in chips (light strict 45.25 → 12.62 %, dark 59.37 → 29.50 %) |
| `model-card` | a benchmark bar's fill had no height of its own (a hairline under a column track) | the fill 6 pt, as the track |
| `context-window`, `model-card`, `tool-call`, `code-suggestion` and the rest | (earlier rounds) paddings, radii, type and row heights read off each sheet | as the sheets show; what stayed is listed under kept differences |

## Kept differences

| Component | Difference | Size | Why it stays |
| --- | --- | --- | --- |
| all | brand and product marks (Gmail, Slack, GitHub, Stripe, the model makers' marks, …) drawn as generic glyphs or letter discs | the marks' own pixels | no brand artwork in this repository; the tags take any glyph or ink |
| all | model and assistant names in the twins and samples are fictional ("Atlas 5", "Nimbus 6", "Orbit 4") | the words' advances | no real model names in this public repository |
| all | sample e-mail addresses on `example.com` | the words' advances | the hygiene gate (reserved example domains only) |
| all | avatars are letter discs, not gradient portraits | 14 to 28 pt discs | no photographs |
| `tool-call`, `source-cards`, `context-window`, `smart-form-fill`, `enrich-column`, `ticket-router`, `ask-your-data`, `agent-cursor` | controls and inner boxes in a card's corner moved or re-rounded to satisfy Invar's concentric-corner audit (e.g. `enrich-column`'s and `ticket-router`'s header buttons at 15 pt in with 9 pt corners, the reference's capsules at 8 to 12 pt in; `smart-form-fill`'s well 22 pt round and its Save 24 pt in; `agent-cursor`'s header 62 pt) | 2 to 8 pt | the shared craft gate holds every Arc component to concentric corners |
| `connector-setup`, `enrich-column`, `agent-cursor` | marks beside two lines sit on the first line, not centred on both | ≈ 9 pt up | Invar's first-line audit |
| several | icon-only buttons have a 36 pt target where the reference has 28 to 32 | the target only (the drawn button keeps its size) | Arc's 36 pt minimum target |
| `ghost-text` | Tab cannot accept the suggestion: the pinned Invar revision moves focus on Tab before a field's key handlers run; Right at the end of the text accepts it all (and Cmd+Right a word, Escape dismisses) | behaviour | needs an Invar change upstream; the hint names the key that works |
| `ai-workflow` | a rail builder (steps on one hairline rail, a test run gliding down it) as the published specification describes, not a node graph with curved edges as the brief described | layout | the specification wins over the brief |
| `image-generation` | the forming picture is a procedural landscape, not a photograph | the picture | no photographs |
| `smart-form-fill`, `ticket-router`, `enrich-column`, `agent-cursor`, `ask-your-data`, `tldr-toggle`, `connector-setup` | the demos are simulations; the twins catch the same moment, but timings and streaming offsets differ by a few frames | a word or a bar | the components' own stand-ins play the samples, on their own timers |
| `source-cards`, `tool-call` (dark) | the dark references caught a later moment of the demo (the whole answer streamed; the tool calls under the chat's question), so the dark rows compare two moments | up to a few lines of text | the capture's timing, not the component |
| `code-suggestion`, `ask-your-data`, `context-window` (dark) | the dark series and diff tints are 4 to 5 levels off the reference's | 4 to 5 / 255 | the shared palette (`arc_tokens`), not this wave's to change |
| `agent-cursor` | the cursors travel in a straight eased line, not a quadratic arc; the teammate's cursor does not drift while idle | the cursor's path | keeps the idle card free of per-frame work |
| `ask-your-data` | the database mark is a generic database glyph | 16 pt | no brand artwork |
| `model-card` (twin) | the benchmark scores are sample values (80.9 / 76.3 / 72.0 % on SWE-bench) where the reference demo shows 0.0 % for every model | three bars | the overview shows the bars filled |
| `smart-form-fill` | the email placeholder reads `name@example.com` | a word | the hygiene gate |
