# Display type in v2 previews

Use a dedicated directory outside the source tree. Run these commands from the repository root.

```sh
export ARC_FONT_DIR="$HOME/.cache/arc-v2-fonts"
python3 scripts/parity_px.py fonts --download
python3 scripts/parity_px.py fonts
```

The first command with --download gets static Google Fonts builds of Inter and Geist
at weights 400, 500, 600 and 700, plus both SIL Open Font License 1.1 texts.
Both commands check font digests. The download checks license digests too.
Keep the license texts alongside the files. A build supporting the cv11 alternate
can render a single-storey a in the Apple UI slot even after successful registration.
The preview checks the shaped width of four a glyphs at each weight.

Applications choose a free Invar application face slot (4–15), register the weights
with ui::face_add and call arc_tokens::provide_display_face(root, slot) inside that tree.
Only the standalone preview uses slot 8. The library reserves no slot. Missing registration
or a missing provider leaves text in its inherited face.

Use arc_parts::display(v) before adding words to an explicitly chosen display run,
including a large figure. The semantic heading level does not choose the font.
arc_parts::display_look(size, line) takes a line height in points, defaults to weight
500 and tracking of -0.03 em, and accepts weight and tracking overrides.

In the 2× light two-factor preview the first heading changed from 368 to 340 ink pixels
at luminance below 155. The reference measures 340 ink pixels and its layout width
is 170.98 pt. The new 15 pt Geist medium run has 182.25 pt advance before tracking
and 171 pt after tracking. The remaining 0.02 pt is below one raster sample.
This check covers type only. The card layout is evaluated separately.
