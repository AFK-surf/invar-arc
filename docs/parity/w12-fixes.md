# Wave 12 parity: cross-package cleanup, facade completion & showcase

Summary of parity, facade, glyph-sharing, catalog, and showcase improvements landed on top of the 269-component library.

## Cross-Package Cleanup

- **Shared keycap primitive:** migrated `ShortcutKbd` in `packages/arc_inputs/src/shortcut_recorder.pion` onto
  `packages/arc_parts/src/kbd_cap.pion` (`kbd_cap_node`), while preserving `packages/arc_data/src/kbd.pion`'s tuned
  shadow alphas, tuple metrics, and spoken names intact.
- **Shared glyph paths:** extracted `"book-open"`, `"timer"`, and `"sparkles"` vector outlines from
  `packages/arc_surfaces/src/00_parts.pion` into `packages/arc_parts/src/glyphs.pion`, delegating back via
  `arc_parts::glyph_paths(name)` with unit coverage in `packages/arc_parts/src/glyphs_test.pion`.
- **Preserved tuned layouts:** kept `packages/arc_fx/src/gesture_onboarding.pion`'s calibrated done-screen layout and
  140 pt button frame, `packages/arc_actions/src/cart_fly_test.pion`'s sequential double-add test, and
  `packages/arc_ai/src/agent_cursor.pion`'s intentional `color=0L` untyped streaming text placeholder untouched.
- **Catalog test scanner:** updated `scripts/gen_catalog.py` to recognize both JSX `<Tag>` and direct function-call
  `Tag(...)` rendering in micro-package `*_test.pion` files so `kbd` and `cart-fly` validate without editing locked
  package tests.

## Facade Completion (`packages/arc/src/*.pion`)

- `arc.pion`: `Button`/`button_node` `full_width`, `CopyButton.icon`, `tracking` on `TextReveal`/`InViewTitle`/
  `TextMorph`/`TextShimmer`/`WaveText`/`SlotText`, `SlotText.ink`, `TextShimmer.phase_offset`,
  `Progress.track_inset_end`, `MegaMenuMorph.brand_mark`, `TocProgress.row_height=36.0`, `ExpandableText.text_size`,
  `DialogClose`/`DrawerClose`/`BottomSheetClose`/`PopoverClose` sizing defaults, `HoverCardProfile.show_initials`,
  `Tooltip` delays, `ShareAccess` visibility flags, `CartFly` family + context/helpers, 8 `IconMorph` preset tags,
  composable disclosure sub-tags (`DialogTrigger`/`Content`, `DrawerTrigger`/`Content`, `PopoverTrigger`/`Content`,
  `TabsList`/`Trigger`/`Content`, `ResizablePanel`, `open_ctx`), and `user_menu_sheet_below`.
- `inputs.pion`: `ExpandingSearch.expanded_width=196.0`, `InlineEdit.select_on_edit`, `Input`/`Textarea` `hide_label`,
  `Textarea.min_height`, `ScrubInput.icon`, `FormField` family + `form_field_ctx`, `QuantityMorph` family,
  `ShortcutList`, and `ShortcutKbd`.
- `pickers.pion`: `DateRangePicker.description`, `SignaturePad.adopt_label`/`on_adopt`, `AvatarUpload.handle`,
  `segment` accessory fields, `file_item` status/progress/error/retryable/thumb fields, `ToggleGroupItem`, and
  `histogram`.
- `data.pion`: `DataGrid` grouping/data-source/error props and helpers, `ImageCompare` `on_vertical_change`/
  `show_controls`/`caption`/`caption_detail`, `TreeTable` `footer`/`empty_selection_label`/`on_reset`,
  `ticker_metric.rev`, `timeline_event.stats`, and `Kbd` family + platform-bridged formatting helpers.
- `charts.pion`: `swarm_metric.tip_label`, `chord_layout` default `pad_angle=0.0733`, `tip_row` extra fields,
  `ChordDiagram` family, `weekday_short`, `fmt_weekday_date`, and `treemap_hue_index`.
- `ai.pion`: `AgentHandoff.on_reset`, `ConnectorSetup.default_flows`, `connector.auth_label`,
  `GenerationStats.simulate`, `LlmCostCalculator.models_by`, and `PiiRedaction.auto_scan`.
- `ai_extras.pion`: aligned defaults for `AgentLoop`, `AiCommand`, `ImageReveal`, `LiveVisitors`,
  `MultiRegionFailover`, `PaymentFlow`, `PromptCache`, `SpeculativeDecoding`, `ToneTuner`, `social_event`, and
  `upgrade_plan`, plus `ObservabilityTrace` family + trace helpers.
- `surfaces.pion`: `picture.shader`, `BookingPill.default_day`, `card_article` `author`/`date`,
  `FeedbackMorph.side_by`, `GlassCard.tilt=13.5` (with `GlassMenu.width=256.0` already matching),
  `LiquidTabBar.labels_by`, `SheetStack.mode_by`, `feed_row.body`, `StretchRefresh.reset_by`, and `FolderStack` family.
- `fx.pion`: `DotGrid.bottom_inset=24.0`, `GestureOnboarding` `restart_label`/`done_description`,
  `GravityWell.radius=142.0`, `ImageTrail` `lifetime=460.0`/`size=161.0`, and `ServerRack` family + constants.
- `showcase_fx.pion`: `CardMirrorForm` family + card brand/format/Luhn helpers.
- `shaders.pion`: `black_hole_options.duration=1.9` and `Shatter`/`ShatterButton` family + `shatter_ctx` and Voronoi
  shard helpers.
- Expanded facade unit tests in `packages/arc/src/*_test.pion` covering the new exports, forwarded options, and
  aligned defaults.

## Modular Showcase (269 / 269 Live Previews)

- Added `selected : signals::Signal[String]` to `ShowcaseState`.
- Turned every index entry into an interactive `headless::button` with hover/selected states and focus outline; clicking
  any entry (during browsing or search) opens a **Selected Component Live Preview Stage** at the top of the main column
  with metadata and a `Close preview` button.
- Split live previews across 10 domain files (`previews_actions.pion`, `previews_inputs.pion`,
  `previews_disclosure.pion`, `previews_feedback.pion`, `previews_data.pion`, `previews_text.pion`, `previews_ai.pion`,
  `previews_ai_extras.pion`, `previews_surfaces.pion`, `previews_fx.pion`) dispatched by `preview_for_slug`.
- Added unit tests asserting every one of the 269 slugs maps to `Some(Card)`, clicking opens/closes the preview stage
  (including from search), and a smoke test mounts every preview cleanly without panicking.
