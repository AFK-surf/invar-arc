# Arc v2 core components parity (23 components, 46 rest pairs + 4 open captures)

Re-verification of 23 core and widely reused Arc v2 components in light and dark themes with the default blue accent at 2× against live `uiarc.dev` v2 reference previews (`46/46` `rest` pairs), plus 4 interactive 2× Metal captures (`dialog-open` and `toast-open`, light and dark) exercising real mounted `<arc::Dialog>` and `<arc::Toast>` surfaces opened by clicking their triggers. Heat-map triples are not committed; they are regenerated from the command below and were inspected directly alongside the standalone 2× captures.

## Method

1. **Reference.** Live Arc v2 blue-accent preview captures (light and dark, 2×) for all 23 slugs (`rest` state). Live v2 blue `dialog-*-open_settled` / `toast-*-open_settled` reference PNGs were not available locally during this pass, so v1 monochrome `open_settled` captures were intentionally not mixed into the v2 blue comparison table.
2. **Ours.** `packages/arc_shots/src/v2_components.pion` renders all 46 same-canvas 2× `rest` preview cells plus 4 interactive open captures (`dialog-open`, `toast-open`, light and dark) via `ARC_SHOTS_SET=v2-components ARC_SHOTS_OUT=<out> $PIONC run packages/arc_shots` with `accent=.Blue`. The `dialog` and `toast` branches mount real `<arc::Dialog>` and `<arc::Toast>` components; `dialog-open` clicks `Review changes` and `toast-open` clicks `Save a draft`.
3. **Compare.** `python3 -O scripts/parity_px.py --wave v2-components --ref <captures> --cand <out> --out <diffs> --accent blue` compares all 46 `rest` pairs (`WAVES["v2-components"]`), writes half-size reference | Invar | heat-map triples, and exits `1` if any reference or candidate is missing.

Measured `rest` results at 2× (`changed > 24 / 255`, RMSE, and content-box alignment pixel offset `[dx, dy]`):

| Component | light `changed>24` | light RMSE | light offset | dark `changed>24` | dark RMSE | dark offset |
| --- | ---: | ---: | --- | ---: | ---: | --- |
| `button` | 2.36 % | 24.34 | `[-481, -515]` | 2.44 % | 25.01 | `[-481, -515]` |
| `segmented-control` | 0.15 % | 4.17 | `[1, -35]` | 0.14 % | 4.68 | `[1, -35]` |
| `tabs` | 0.61 % | 9.87 | `[1, 16]` | 0.60 % | 9.27 | `[1, 16]` |
| `badge` | 2.28 % | 16.04 | `[-2, -21]` | 2.39 % | 14.95 | `[-2, -21]` |
| `switch` | 0.11 % | 4.12 | `[0, -34]` | 0.12 % | 4.70 | `[0, -34]` |
| `checkbox` | 0.19 % | 5.34 | `[0, -34]` | 0.19 % | 5.57 | `[0, -34]` |
| `radio-group` | 0.99 % | 10.18 | `[2, -34]` | 0.95 % | 9.36 | `[2, -34]` |
| `select` | 0.74 % | 6.80 | `[-1, -38]` | 0.48 % | 6.84 | `[-1, -38]` |
| `slider` | 0.63 % | 8.72 | `[0, 2]` | 0.65 % | 8.56 | `[0, 3]` |
| `toggle-group` | 1.62 % | 23.52 | `[6, -32]` | 1.76 % | 21.93 | `[6, -32]` |
| `billing-toggle` | 2.40 % | 23.08 | `[-4, -21]` | 2.33 % | 20.76 | `[-4, -21]` |
| `accordion` | 0.91 % | 13.93 | `[2, -58]` | 0.90 % | 13.30 | `[2, -58]` |
| `breadcrumb` | 0.79 % | 13.61 | `[5, -4]` | 0.78 % | 12.71 | `[5, -4]` |
| `tree-view` | 0.69 % | 10.15 | `[2, -170]` | 0.67 % | 11.25 | `[2, -170]` |
| `dialog` | 0.20 % | 5.49 | `[-1, -1]` | 0.20 % | 4.82 | `[-1, -1]` |
| `toast` | 0.23 % | 6.83 | `[4, -114]` | 0.23 % | 7.74 | `[4, -114]` |
| `model-card` | 5.46 % | 35.03 | `[6, 112]` | 5.52 % | 33.32 | `[6, 112]` |
| `upgrade-prompt` | 7.71 % | 44.95 | `[-5, 12]` | 7.69 % | 40.15 | `[-5, 12]` |
| `dot-matrix-loader` | 2.56 % | 16.59 | `[-2, -7]` | 2.51 % | 14.56 | `[-2, -7]` |
| `kbd` | 2.73 % | 22.33 | `[0, -26]` | 2.27 % | 20.24 | `[0, -26]` |
| `shortcut-recorder` | 2.34 % | 16.88 | `[3, -28]` | 2.22 % | 15.61 | `[3, -28]` |
| `orbit-menu` | 16.86 % | 28.53 | `[-2, -37]` | 16.78 % | 24.80 | `[-4, -37]` |
| `theme-switch` | 0.40 % | 10.65 | `[-5, -2]` | 0.37 % | 9.62 | `[-5, -1]` |

Unshifted `[0, 0]` measurement for `button` (see Kept on purpose below): `1.26 %` (RMSE `17.30`) light and `1.27 %` (RMSE `16.73`) dark.

## Interactive open captures (2× Metal, visually inspected)

| Capture | Action | Visual check |
| --- | --- | --- |
| `px-dialog-open-light.png` / `px-dialog-open-dark.png` | `wait 200`, `tap Review changes`, `wait 1200` | Real `<arc::Dialog>` renders centered at 400 pt wide over flat scrim with no blur, no header rule, crisp close button, `Keep editing` outline button, and blue `Publish now` primary button |
| `px-toast-open-light.png` / `px-toast-open-dark.png` | `wait 200`, `tap Save a draft`, `wait 1200` | Real `<arc::Toast>` renders 360 pt wide below the `Save a draft` button with 20 pt unboxed green check, title/description, dismiss button, and soft elevation shadow |

## Fixed in Arc v2 pass

| Component / file | Before | Now (as the reference) |
| --- | --- | --- |
| `arc_actions/src/button.pion` | `Primary` hardcoded `p.foreground` / `p.background`, hover blended toward `p.background` (opposite direction) with hover shadow | `Primary` uses `p.accent` / `p.accent_foreground`; hover mixes 9% in OKLab toward black (light) or white (dark) with no hover shadow; `tracking=0.0` matches `letter-spacing: 0` |
| `arc_pickers/src/segmented_control.pion` | Active label used `p.foreground`; pill drew resting shadow | Active label uses `p.link_accent`; flat pill (`box-shadow: none`) |
| `arc_disclosure/src/tabs.pion` | Active trigger blended `text_secondary` to `foreground`; trigger shrank below 36×36 pt on short labels | Active trigger uses `p.link_accent`, flat pill; visual pill stays 32 pt inside a transparent 36 pt min-width/min-height trigger hit box (`tab_min_w=36`, track vertical padding `0`) |
| `arc_data/src/badge.pion` | 20/24/28 pt heights, neutral tint without soft border, `icon` and `dot` drew together | v2 soft-pill palette (`v2_neutral`/`v2_blue`/`v2_green`/`v2_amber`/`v2_red`), 18/22/26 pt heights, 1 pt border; `icon` takes precedence and suppresses `dot` |
| `arc_pickers/src/toggle_group.pion` | Pressed fill blended `control_on`; ink used `foreground` | Pressed fill uses `p.accent_soft`; active text/icon uses `p.link_accent` |
| `arc_inputs/src/select.pion` & `01_list.pion` | Rest border `border`; open/focus `border_strong`; no checked row fill | Rest border `border_strong`; open/focus `link_accent`; checked row `accent_soft` / `accent_soft_hover` and `link_accent` check |
| `arc_disclosure/src/accordion.pion` | Open chevron blended toward `foreground` | Open chevron blends toward `p.link_accent` |
| `arc_disclosure/src/breadcrumb.pion` | Current page blended toward `foreground`; hover painted `surface_muted` | Current page uses `p.link_accent`; 8 pt radius, hover changes color only (no fill or underline) |
| `arc_inputs/src/billing_toggle.pion` | Default accent `p.success`; badge filled with faded accent | Default accent `p.link_accent`; 24 pt badge uses `p.accent_soft` with soft border and `accent(p)` ink |
| `arc_data/src/tree_view.pion` | Selection filled with `surface_muted`; folder/label used `foreground` | Selection filled with `p.accent_soft`; selected/expanded folder, `.tsx` icon, and selected label use `p.link_accent` |
| `arc_pickers/src/slider.pion` | Value bubble used `foreground` / `background` | Value bubble uses `p.accent` ground/edge and `p.accent_foreground` ink |
| `arc_disclosure/src/modal.pion` (`Dialog` / `DialogClose`) | `dialog_max_w=440`, blurred scrim, header divider, monochrome `DialogClose` (and inverted Primary hover), asymmetric `(23, 16, 9, 16)` layer padding | `dialog_max_w=400`, flat `p.scrim` without blur, no header divider, symmetric `(16, 16, 16, 16)` layer padding, `DialogClose` delegates Primary hover to `arc_actions::button_paint` |
| `arc_feedback/src/announcement_bar.pion` | Inverted bar used `foreground` / `background` | Inverted bar uses `p.accent` / `p.accent_foreground` |
| `arc_feedback/src/toast.pion` | `toast_max_w=416`, 30 pt boxed check badge | `toast_max_w=360`, 20 pt unboxed green check, compact spacing (`gap=10`, `surface_raised`) |
| `arc_data/src/kbd.pion` | 5/6/7 pt radii, monochrome pressed state | 8 pt radius across sizes; pressed cap uses `accent_soft`, `accent` edge, `link_accent` ink |
| `arc_inputs/src/shortcut_recorder.pion` | Monochrome recording dot and text | Focus/recording border, pulsing dot, and `"Press keys"` use `p.link_accent` |
| `arc_actions/src/theme_switch.pion` | Neutral icon tint | Icon uses `p.link_accent` |
| `arc_pickers/src/radio_group.pion` | Travelling highlight glide with dead layout-measurement tween | In-place selection with 5% tint; dead position measurement and 270 ms glide tween removed |
| `arc_surfaces/src/orbit_menu.pion` | Center trigger disc and targeted arc action filled with `p.foreground` / `p.background` | Center trigger disc (closed/done) and targeted non-danger arc action use `p.accent` / `p.accent_foreground` |
| `arc_ai/src/model_card.pion` | Context/volume bars hardcoded `p.foreground`; default v2 added focus stops on benchmark labels and re-emitted callback on same tab | Both bars use `p.accent`; default v2 renders static benchmark labels (no extra Tab stops); explicit `default_benchmark` / `on_benchmark_change` enables 36 pt min-height switching buttons and only fires when the active benchmark changes |
| `arc_ai/src/ai_translate.pion` | `model_name` hidden in idle original state and omitted from `Role::Status` | `model_name` displays in idle original state and is included in `Role::Status` semantics |
| `arc_disclosure/src/scroll_area.pion` & `arc::ScrollArea` | Facade dropped 5 props; defaults `hide_delay=650`, `wheel_to_horizontal=false`; drag release after >160 ms dropped snap; `snap_nearest` missed `Row`-wrapped cards; arrow keys stepped 40 pt with `snap=true` | Facade forwards all 5 props; defaults match spec (`hide_delay=900.0`, `wheel_to_horizontal=true`); drag release cancels timer and snaps immediately; `snap_nearest` unwraps single layout containers (`Row`); arrow keys step adjacent snap stops |
| `arc::DatePicker` / `arc::DateRangePicker` | Facade hardcoded English `date_short`; `DateRangePicker` lacked `Home`/`End` day navigation and differed from spec default | `DatePicker` forwards optional `format?` so `locale="zh-CN"` stays localized; `DateRangePicker` matches spec default `week_starts_on=0` (Sunday) across facade and micro-package with explicit `0`/`1` overrides and `Home`/`End` day navigation |
| `arc_shots/src/v2_components.pion` | `dialog` and `toast` rendered standalone trigger buttons only; `kbd` `"save"` rendered blank | `dialog`/`toast` mount real `<arc::Dialog>` and `<arc::Toast>` with `dialog-open`/`toast-open` click captures; `kbd` `"save"` uses `arc_parts::glyph_node` |

## Kept on purpose

| Difference | Measured | Why it stays |
| --- | --- | --- |
| `button` content-box offset & demo width | aligned `[-481, -515]` (`2.36 %` / `2.44 %`); unshifted `[0, 0]`: `1.26 %` (RMSE `17.30`) / `1.27 %` (RMSE `16.73`); blue pill `125.0 pt` (`250 px`) vs ref `136.0 pt` (`272 px`) | Two separate factors: (1) the live `button` reference PNG contains a small toolbar edge sliver at the top-left corner, pulling `content_box` to `[-481, -515]`; (2) the live `Upload file` demo reserves extra horizontal room (`23.5 pt` measured visual padding per side, `136.0 pt` total) beyond `v2-css-overrides` `padding: 0 16px; gap: 8px; letter-spacing: 0`. By contrast, standard `Md` `Review changes` in `dialog` measures `135.27 pt` vs our `134 pt` (`16 pt` side padding + `1 pt` border), so `button_metrics` keeps `pad=16.0` rather than inflating every `Md` button. |
| `dialog-open` / `toast-open` pixel diff | Visually verified (no v2 blue `open_settled` ref PNG locally available) | Local `pr39-refs` includes v2 blue `rest` captures only; v1 monochrome `open_settled` captures are not mixed into the v2 blue table. |
| `orbit-menu` card hero artwork | `16.86 %` / `16.78 %` `changed>24` | No photographs are bundled in the repository; `v2_components.pion` draws a blue vertical gradient in place of the mountain cabin photograph. |
| `upgrade-prompt` meter bar and badge | `7.71 %` / `7.69 %` `changed>24` | `packages/arc_ai_extras` is outside this change's package boundary; its v2 blue meter bar and soft-pill `Limit reached` badge remain queued for a follow-up pass. |
| `model-card` layout & copy | `5.46 %` / `5.52 %` `changed>24` | Our `ModelCard` keeps the structured specification rows (with blue context/volume bars and v1-gated `default_benchmark`/`on_benchmark_change` APIs) and sample brand copy rather than the live preview's compact 3-column grid. |
| `badge` bottom row demo accessories | `2.28 %` / `2.39 %` `changed>24` | The demo wrapper omits the optional inline avatar on `Emma` and remove glyph on `Design`. |
| `select` closed trigger leading icon | `0.74 %` / `0.48 %` `changed>24` | The demo passes `icon="edit"` on the selected option; the dropdown renders icons while the closed trigger keeps its rolling text label. |
| `dot-matrix-loader` animation phase | `2.56 %` / `2.51 %` `changed>24` | Live dot-matrix animations were captured at different phase offsets. |
| Vertical canvas centering offsets | e.g. `segmented-control`/`switch`/`checkbox`/`radio-group` `[0..2, -34]`, `accordion` `[2, -58]`, `toast` `[4, -114]`, `tree-view` `[2, -170]`, `model-card` `[6, 112]` | Live reference captures anchor several previews higher or lower inside the canvas, whereas `v2_components.pion` centers each preview. These offsets are reported unedited above. |
