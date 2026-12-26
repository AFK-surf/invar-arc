# Wave 5 parity: rich text editor

Overview: [`shots/w5-light.png`](../../shots/w5-light.png), [`shots/w5-dark.png`](../../shots/w5-dark.png) (the
reference scene with the toolbar open over a word picked with the pointer; every block and mark under the fixed
toolbar and its count; the placeholder; a read-only editor). The reference | Invar Arc | heat-map sheets of the audit
below are several MB each and are not committed: draw them again with the commands under Method.

## Method

Reference: the live preview of <https://uiarc.dev/components/rich-text-editor> captured whole (627.5 × 786.5 pt at
2×, light and dark, neutral accent) in four states (`scripts/uiarc_cases.mjs`, `rich-text-editor`):

| Case | How it is reached |
| --- | --- |
| `rest` | as loaded |
| `toolbar` | "Thursday" picked through the page's own selection; the preview places its toolbar but leaves it hidden under a scripted pick, so it is shown where it was placed (forced) |
| `link` | the same pick, then the toolbar's Link button |
| `slash` | the caret at the end of the quote, Enter twice, `/` typed |

```sh
node scripts/capture_uiarc_ref.mjs --slug rich-text-editor --cell 627.5x786.5
ARC_SHOTS_SET=w5-px ARC_SHOTS_OUT=<dir> $PIONC run packages/arc_shots      # the twins, in Inter (the reference face)
python3 scripts/pixel_compare.py --ref <ref>/light-neutral/rest.png --cand <dir>/w5-px-rest-light.png --out-sbs rest.png
```

Ours: the same demo card (header with undo / redo / reset and the word count, the writer over the Markdown output,
1.2 : 0.8) in a frame of the preview's size, Metal 2×, the reference demo's words, the same state reached through the
editor's own state (`w5_px_page`). Geometry of the editor was read from the live DOM and is pinned in
`rich_text_editor_lays_out_the_blocks_light_and_dark` (body 13 pt on 19.5 pt lines, h1 20 pt and h2 / h3 15 pt on
1.1 of their size, all distances shares of the 13 pt body).

## Metrics

Taken before the type was set to the page's present 13 pt body (see "Frame by frame"); not drawn again since.

Share of pixels differing (strict > 2 / 255, loose > 16 / 255) and RMSE over RGB, whole 627.5 × 786.5 frame:

| State | light before | light after | dark after | RMSE light / dark |
| --- | --- | --- | --- | --- |
| rest | 5.79 % / 4.50 % | 5.67 % / 4.39 % | 5.64 % / 4.30 % | 31.9 / 28.6 |
| toolbar | (reference without its toolbar) | 6.45 % / 4.74 % | 6.21 % / 4.58 % | 31.0 / 27.3 |
| link | 12.75 % / 5.44 % | 6.82 % / 4.78 % | 6.39 % / 4.60 % | 30.8 / 27.1 |
| slash | 30.60 % / 5.59 % | 8.70 % / 3.53 % | 7.70 % / 4.18 % | 23.6 / 21.0 |

What is left is the words' own advances (Core Text against Chrome setting the same Inter files: a line of body text
is about 3 % narrower here, which carries the first paragraph's "on" up a line and moves every following glyph) and
the slash menu's rows (36 pt, so six fit where the reference shows seven).

## Fixed (were misses)

| Where | Before | Now (matches the reference) |
| --- | --- | --- |
| Line heights and type | words set at the body size whatever the block (the runs' look overrode the line's) | h1 20 pt, h2 / h3 15 pt in the display face, 500, −0.02 em, line 1.1; body 13 pt, line 1.5; code 13 pt, line 1.6; bold 500; quote in the secondary ink |
| Inline code | measured without its ground's room: caret, selection and wrap drifted after a code span | the ground's room (0.3 em each side, as the words in pieces are set) counted in every measure |
| Links | plain ink | the accent's strong ink, a 1 pt line under it at 45 % |
| Toolbar box | 291 × 40 with the tools 3 pt from the top and 6 pt from the right (not concentric) | tools 4 pt in from the left and 2 pt from the other sides, as the reference's |
| Toolbar side | always above the pick | under it where the editor has no room above (the reference's flip at the top of its writer), followed as the pick moves |
| Slash menu side | always under the `/` | over it where the editor has not the room under it and more over it, as many whole rows as fit there (three at least), scrolled to keep the lit row in sight |
| Toolbar and link face slides | drawn off in their own widths (`shift`) | the faces slide 12 pt; the toolbar stands over the middle of its pick, never nearer than 4 pt to the editor's sides |
| Toolbar motion | jumped to a new pick | glides across and down on the smooth spring (a jump where motion is reduced); fades within 80 ms, growing from 0.94 out of the edge it stands by, and leaves from where it stood |
| Link field | its words 8 pt above the tools' middle | centred on the 32 pt tools |
| Output | the source 4 pt low (the 36 pt copy button's room) | 2 pt top padding under the bar: the source starts where the reference's does |
| Numbered items | numbers 40 pt boxes, left-aligned | right-aligned 9 pt before the words, tabular |

## Frame by frame

Each action against the reference's frames, light and dark: a word picked, Bold pressed, the pick dismissed. The slash menu's
look was measured on the page at rest only; its way in and out is the toolbar's, not compared frame by frame.

| Where | Now, as measured |
| --- | --- |
| Selection | the accent at 20 % light, 38 % dark, as tall as the words and not the line |
| Caret | 1 pt, on a whole pixel at 2×, as tall as the words; 530 ms shown and 530 ms not, shown anew from each move (our fields' own rate: the reference's frames hold the caret still) |
| Tools | grounds and inks ease over 140 ms: the accent on its soft ground while on, the quiet ground under the pointer |
| Slash menu | the lit row in the accent on its soft ground; comes and goes as the toolbar does |
| Bullets, numbers, checks | placed by shares of the 13 pt body |

## Kept on purpose

| Difference | Measured | Why it stays |
| --- | --- | --- |
| Glyph advances | body lines ~3 % narrower, so "on" stays on the first line of the demo paragraph | Core Text and Chrome set the same Inter differently; sizes, weights, tracking and line heights match |
| Slash rows 36 pt (reference 34 pt), a Checklist row (ten rows, no scroll) | +2 pt a row | the repository's 36 pt pointer room; the brief asks for task lists, which the kernel keeps as `CheckItem` |
| Italic in Markdown out as `*x*` (reference `_x_`) | — | the kernel's own exporter (`RichDocCore::to_markdown`) is the single source of the output |
| Copy button 13 pt words in a 36 pt room (reference 12 pt, 32 pt) | +1 pt type, +4 pt room | `arc_actions::CopyButton` reused as it is (one copy button in the library) |
| Toolbar glyphs: code drawn `</>` (reference `<>`), quote with square tops | — | `invar/icons`' code glyph reused; the type glyphs it lacks (bold, italic, strikethrough, headings, quote, pilcrow, numbered and checklist, code block, curved undo / redo, reset) are drawn on its grid in `arc_richtext/src/glyphs.pion` until they land in `invar/icons` |
| ⌘U does nothing | — | the specification blocks underline (the brief listed it): spec wins |
| Shift+Enter starts a new block (reference: a line break) | — | the kernel keeps no line breaks inside a non-code block |
| Lists one level deep; Tab inside a list item stays there | — | the kernel's blocks carry no nesting level |
| `clear()` / `set_markdown()` that change the first block's kind are two undo steps | — | the kernel has no single replace-all edit; otherwise one |
| No HTML input (`value` / `defaultValue` / `setHTML`, `sanitizeHtml`) | — | content comes in as Markdown (`default_markdown`, `set_markdown`, Markdown-looking paste); HTML is produced (`html()`, `markdown_to_html`) |
| Inline code's room .3 em a side (reference .38 em) | about 1 pt a side | counted alike in every measure of the line |
| Toolbar: no second light line round it in the dark, no small contact shadow in the light | a 4 % white line; a shadow of a few percent | one edge and one shadow a layer |
