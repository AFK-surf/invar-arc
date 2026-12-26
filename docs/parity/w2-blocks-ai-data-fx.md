# Parity notes: AI, Data and FX blocks (w2-blocks-ai-data-fx)

Scope: `arc_blocks_ai`, `arc_blocks_data` (excluding `mrr_waterfall`), and `arc_blocks_fx`.

## Batch 1: `ai-insight-card`, `ai-search-bar`, `ai-side-panel`, `model-picker`

Baseline: `7005745` + cherry-picked icon check fix `7454467`.
Reference: 2x desktop captures (light and dark, rest and settled actions).

### Changes

- **`ai-insight-card`**:
  - Default collapsed (`default_open=false`) to match the rest preview; updated default summary, driver labels, follow-up chip order, and sample series values.
  - Replaced straight line segments with smooth Catmull-Rom curve and dashed previous-period line; removed numbered circle badges at rest in favor of subtle directional icons shown when expanded.
  - Matched KPI size (20 pt, weight 500, tabular figures), tinted delta pill (`-6.4%` with Unicode minus), `Explain` button (32 pt high, 13 pt radius, sparkles icon), date axis row with hairline, expanded ranked driver rows with signed bars, and footer aligned across both sides (shown only when expanded).
  - Fixed `narrow()` read inside node building to use `Live::By` (passes strict untracked read gate).
- **`ai-search-bar`**:
  - Default empty query (`initial_query=""`) with `Recent` (`webhook retries` selected with return icon, `Figma`) and `Ask AI` suggestions (`How do I set up SAML SSO?`, `How do I rotate an API key?`, `Why did retries stop?`).
  - Removed fallback to all results on zero matches; renders `Ask AI about "..."` row with `Tab` keycap and centered `No matches for "..."` empty state.
  - Matched card width (600 pt), radius (24 pt), row height (40 pt, radius 16 pt), footer keycaps (`↑`, `↓`, `Enter`, `Tab`), and right-aligned model mark/label.
- **`ai-side-panel`**:
  - Updated document metadata (`Product spec · Maya Chen · Edited Oct 18`), body copy, clean borderless pricing table with aligned columns, and panel height (930 pt).
  - Bottom-anchored empty state heading, disclaimer, wrapped suggestion pills, and rounded composer with subtle blue send button.
  - Collapse button labeled `Close assistant`, reopening shows `Assistant` pill at top-right.
- **`model-picker`**:
  - Updated featured model descriptions, trigger geometry (38 pt high, 14 pt radius), description text directly beneath trigger, quiet 4-cell muted strip (440x60.5 pt, radius 14 pt, order: Context / Input / Output / Effort), and caption.
  - Styled selected menu row with accent label and check mark aligned to the first line (passes `ui_craft_audit`), plus `Effort` header row with gauge icon above the segmented control.

### Round 2 Rework

- **Synced facade defaults** (`packages/arc_blocks/src/ai.pion`): updated `AiInsightCard` (`default_open=false`, v2 summary), `AiSearchBar` (`initial_query=""`), `AiSidePanel` (`page_meta="Product spec · Maya Chen · Edited Oct 18"`), and `ModelPicker` (`default_open=false`). Removed explicit default overrides from `packages/arc_shots/src/v2_blocks.pion`.
- **Keycap labels** (`ai-search-bar`): switched `arc_data::kbd_node` from `keys=` to `label=` for `Enter` and `Tab` so they display as English words matching the reference.
- **Stage & visual fixes**:
  - `ai-insight-card`: stage height aligned to `600`; removed extra hairline above date axis; wrapped all three driver deltas in soft red/green pills; unified all three driver bars in blue on a 6 pt track; crisp white-center blue-ringed curve dots with floating directional arrows in whitespace; frameless purple `S` Stripe mark in `00_parts.pion`.
  - `ai-search-bar`: top-aligned card at `y=105` to eliminate vertical jump when typing `refund`.
  - `ai-side-panel`: tightened document pane padding and line height (`1.45`); tucked `This page` capsule under header hairline aligned with `Assistant`; removed hairline above composer; added orange model mark to collapsed `Assistant` pill.
  - `model-picker`: replaced inline effort segmented control with clickable `[gauge] Effort   Medium >` menu row opening a submenu (`Back`, `Low`, `Medium`, `High`); added `layers` icon to `More models`; refined OpenAI rosette stroke width and Gemini star scale in `00_parts.pion`; lightened dark-mode popup shadow.
- **Motion & frame-by-frame evidence**:
  - Added smooth enter/exit transitions on `ai-insight-card` explanation/dots/arrows, `ai-search-bar` state switches, and `ai-side-panel` right-slide collapse (`panel_way`, 480 ms `Ease::InOut`), plus `ARC_SHOTS_V2_FRAMES` capture support in `v2_blocks.pion`.
  - Verified distinct frames across `f60, f63, f66, f70, f76, f90`: `ai-insight-card` 6/6, `ai-search-bar` 5/6, `ai-side-panel` 6/6, `model-picker` 4/6 (15-frame open matching reference).

### Known Differences

- Icons use `invar-ui` `invar_icons` (`IconStyle::Invar`) and corners use Invar smooth corners per repository rules.

## Batch 2 (Deep 1:1 Rebuild): `ai-composer`, `ai-inline-edit`, `ai-chat`, `ai-answer`

Baseline: approved Batch 1 head `af3b6d1`. Previous shallow batches 2-6 are backed up on `backup/shallow-b2-b6`.
Reference: 2x desktop captures (light and dark, rest, settled actions, and 6-frame motion strips).

### Changes

- **`ai-composer`**:
  - Replaced boxed `+ v` trigger with a plain `+` icon button (`headless::Popover`, no chevron or box).
  - Replaced grey filled send circle at empty draft with a crisp outlined circle `↑` button; fills blue when sendable and shows stop square when streaming.
  - Faded the `How can I help?` heading to zero opacity when the upward model popover is open so no truncated `"H"` leaks beside or behind the popover.
  - Updated `v2_blocks.pion` action script to `tap Model: Opus 5.5, Medium effort`.
- **`ai-inline-edit`**:
  - Removed the `Suggest` text button from the header bar completely (only quiet `undo` and `redo` icon buttons remain; aligned to pass `ui_craft_audit` first-line check).
  - Replaced the flat green circle avatar with shared `arc_parts::glass_avatar`.
  - Added `sel_open` state, blue paragraph selection highlight, and a floating pill selection toolbar (`Ask AI` + quick-action icons) anchored above paragraph 1 with opaque-ground-first presence transition (avoids text bleed in `words_over`).
  - Updated `ai_chat_test.pion`, `r3_regression_test.pion`, and `v2_props_test.pion` to exercise the real paragraph-selection `Ask AI` flow (preserving cancel/retry/error/callback coverage).
  - Updated `v2_blocks.pion` action script to `tapxy 260 155`.
- **`ai-chat`**:
  - Rebuilt default sample conversation into the full 2-turn Postgres migration thread matching the reference (both user bubbles, `Thought for 4s >` / `Searched the web 4 sources`, 4 numbered steps, clean `sql` + `Copy` code block 1, `lock_timeout` note, `Thought for 2s >` / `Queried orders 40,213,880 rows`, summary + 3 bullets, clean `sql` + `Copy` code block 2).
  - Replaced `arc_actions::copy_button_node` in assistant turn action rows with a flush-left icon-only `copy` button alongside `thumbs-up`/`thumbs-down` (matches reference and passes `ui_craft_audit` `line start`).
  - Replaced bordered `Attach` pill in the bottom composer with a clean `paperclip` icon button (`headless::Popover`).
  - Added `basis(0).min_height(0).shrink(1).clips(true)` on the scroll container so content never overlaps the docked composer, and updated `v2_blocks.pion` and craft test stage height to `1310.0`.
- **`ai-answer`**:
  - Removed the `New thread` text button from the header; top bar now shows the clickable `compose` icon button + `Passkeys` on the left and only `Share` on the right.
  - Replaced verbose `Rollout order` 4-item list with the compact lead sentence (`Keep passwords available while people try passkeys.`) + 3 concise bullets + exact 3 `Related` questions.

### Known Differences

- `ai-answer` renders inside a shorter stage height than the full reference capture, leaving the bottom `Ask a follow-up` composer higher in the side-by-side comparison.
- Icons use `invar-ui` `invar_icons` (`IconStyle::Invar`) and corners use Invar smooth corners per repository rules.

## Batch 3 (Deep 1:1 Rebuild): `agent-approvals`, `agent-routines`, `agent-run`, `agent-tasks`

Baseline: approved Batch 2 head `a540ed5`.
Reference: 2x desktop captures (light and dark, rest, settled actions, and 6-frame motion strips).

### Changes

- **`agent-approvals`**:
  - Updated card 2 (`req-gmail-refund`) to `Send an email with Gmail` with `GPT-6 Luna`, `5 min ago`, updated reason, and `Body` row (`Hi Dana, I have refunded $129.00...`) replacing `Order`.
  - Adjusted hero title scale (`16.0`, weight `600`) to match reference hierarchy.
  - Updated `v2_blocks.pion` action script to approve card 1 so card 2 becomes active.
- **`agent-routines`**:
  - Updated all 4 status pill labels to match reference (`Last yesterday 9:00`, `Last Fri 16 Oct, 16:00`, `Last today 6:00`, `Last Thu 15 Oct, 8:30`) and aligned models/destinations/instructions.
  - Rebuilt expanded `Merged PR digest` details to include `Latest run` header with green `Succeeded` status metadata, `Posted to #eng` footer, `Instructions`, and `Schedule` controls with `Weekly` day dropdown (`Friday`), `04:00 PM` clock readout, and `Cron 0 16 * * 5`.
  - Updated `v2_blocks.pion` stage height to `1085.0` so the expanded schedule section renders unclipped.
- **`agent-run`**:
  - Aligned default `initial_status` to `"ready"` in both `agent_run.pion` and `packages/arc_blocks/src/ai.pion` facade.
  - Rest state renders the compact single-row card with outlined blue `Ready` pill and `0:00` clock; clicking `Ready` smoothly fades in the expanded `Waiting for you 0:06` view with `2 earlier steps`, 4 completed tool rows, diff card, and `Reject`/`Approve` footer.
  - Updated `v2_blocks.pion` stage height to `834.0` and action script to `tap Ready`.
- **`agent-tasks`**:
  - Replaced sample queue with the exact 5 reference tasks, durations (`1m 52s`, `6m 40s`, `14m 20s`, `6m 50s`, `9m`), and blue `Reading src/checkout/payment.test.ts` progress pill.
  - Added `blue_active` option on `ai_filter_pill` for the active `All [5]` blue pill and circular count badge; switched composer keycaps to `label="Ctrl"` / `label="Enter"`.
  - Updated `agents_test.pion` assertion from `Latest report` to `Latest run`.

### Known Differences

- `agent-tasks` `act1` currently filters to `Review 2` in `v2_blocks.pion` rather than simulating background task completion on row 1.
- Icons use `invar-ui` `invar_icons` (`IconStyle::Invar`) and corners use Invar smooth corners per repository rules.

## Batch 4 (Deep 1:1 Rebuild): `agent-orchestrator`, `ai-feature-launch`, `document-extract`, `eval-suite` + `call-insights` cleanup

Baseline: approved Batch 3 head `4934d2b`.
Reference: 2x desktop captures (light and dark, rest, settled actions, and 6-frame motion strips from `ARC_SHOTS_V2_FRAMES=60,63,66,70,76,90`).

### Changes

- **`agent-orchestrator`**:
  - Converted 4 horizontal worker columns into stacked full-width vertical cards matching live v2 rest/settled layouts; removed top/bottom horizontal bus connectors and tightened card padding so the summary and metrics footer remain visible.
  - Updated `v2_blocks.pion` action script to `tap Run` (smooth dispatching, running, and `Done 8.2s` / `Merged 4 results` transition verified across `f60..f90`).
- **`ai-feature-launch`**:
  - Removed the pause/play button below pagination dots; added `file-text` icon before `Q4 launch notes` with `Edited just now` metadata.
  - Updated all 3 steps' copy and benefits to match live v2 (using `sparkles` for the first benefit icon), source pills (`Pricing review`, `GRO-412`, `#launch-q4`), and admin toggle subtitle.
  - Updated `ai_tools_test.pion` to exercise manual step selection pause instead of the removed `Pause tour` button, and `v2_blocks.pion` action script to `tap Step 3 of 3: Ask your whole workspace`.
- **`document-extract`**:
  - Moved `Fields | JSON | Schema` and `Extract` out of the top bar into the middle divider bar (and top of the right pane on wide viewports).
  - Widened the always-white `larkspur studio` invoice paper with reactive `cur_doc_title` and reactive invoice/customer metadata (fixed untracked `.get()` panic under strict tracking mode).
  - Updated `v2_blocks.pion` action script to `tap Extract`.
- **`eval-suite`**:
  - Renamed categories to `Refunds`, `Shipping`, `Tone`, `Escalation`, and `Tool use` (updated `eval_cat_slug`, `eval_case_meta`, and `eval_studio_test.pion`).
  - Added `Score` label with `| v11 scored 83.3%`, sparkline header `Last 8 runs v11 baseline · 83.3% · Oct 17` with `v5`/`v12` labels, stacked `Cost`/`Time` labels, `play` icon on `Run`, and empty-state prompt.
  - Added `hide_zero` option on `ai_filter_pill` in `00_parts.pion` so `Failed`/`Regressions`/`Improved` hide `0` counts at rest while showing real counts after runs.
- **`call-insights` cleanup**:
  - Aligned the 20×20 company logo to the first line of the `"Data platform evaluation"` title in `call_insights.pion`.
  - Removed the legacy `call_craft` bypass helper in `ai_tools_test.pion` and switched all 4 assertions back to standard `t.assert_ui_craft(...)` (updated measured height assertion from `748.5` to `752.0` pt and recorded the note in `docs/parity/v2-blocks.md`).

### Round 2 Deep 1:1 Rebuild

- **`agent-orchestrator`**:
  - Clean rest state (`Splits the work across 4 agents.`, `Ready` pill, minimal `Waiting` cards, `Summary` with `Waits for 4 results`; hidden plan bullets and metrics until complete).
  - Added left vertical tree rail with branch stubs and node dots aligned to line 1 of each worker card; full untruncated worker snippets and dot-separated token/cost lines; green `Done` and `Merged 4 results` pills.
  - Raised stage height to `1213.0` pt in `v2_blocks.pion` so settled summary, metrics (`Tokens`/`Cost`/`Wall time`/`In sequence`), speedup line, and `Copy summary` fit unclipped in both themes.
  - Multi-stage execution timing (`lane_ms = dmax(180.0, elapsed_s * 50.0)`) verified across `f60..f90`.
- **`ai-feature-launch`**:
  - Narrowed card to `480.0` pt centered with `15.5` pt medium title and fixed-width compact pagination dots (`14x5` active bar, `5x5` inactive dots).
  - Rebuilt Step 3 preview card as conversational Q&A (right-aligned question bubble, Anthropic mark + answer body, centered source pills).
  - Added smooth cross-fade transition (`eases_to` `ms=180.0` + `view::transition`) verified across `f60..f90`.
- **`document-extract`**:
  - Rebuilt sample dataset to live v2 USD invoice values (`Larkspur Studio LLC`, `11,005.00` subtotal, `976.69` sales tax, `11,981.69` total, `021000021` routing, `4820 1173 9065` account with low-confidence note) and updated `eval_studio_test.pion` accordingly.
  - Restored `1 / 1`, `- 129% +`, `Fit` toolbar controls, `larkspur` mark + title-case `Invoice` + `EIN 84-2917365`, and grouped form sections (`Invoice`, `Line items Table`, `Totals`, `Payment`) with confidence micro-bars in the footer.
  - Added progressive extraction state (`Stop`, `Reading the document · X of 10`, staggered field reveal over 450 ms, outlined `Extract again`).
- **`eval-suite`**:
  - Centered `600.0` pt vertical card with `narrow < 480.0` breakpoint so summary columns, icon legend, and filter rail stay single-row.
  - Placed category names above 24-cell bars with `v11` baseline ticks, calm muted `Not run yet`, `About 3 min`, and icon legend (`check`/`x`/`alert-circle`/`x-circle`/`| v11`).
  - Defaulted `default_filter` to `"regressions"` in both `eval_suite.pion` and `packages/arc_blocks/src/ai.pion` inside a rounded filter pill rail with `view::transition`.

### Known Differences

- Icons use `invar-ui` `invar_icons` (`IconStyle::Invar`) and corners use Invar smooth corners per repository rules.

## Batch 5 (Deep 1:1 Rebuild): `model-arena`, `prompt-studio`, `account-health`, `budget-variance`

Baseline: approved Batch 4 head `8120043` (17/19 AI blocks approved).
Reference: 2x desktop captures (light and dark, rest, settled actions, and 6-frame motion strips from `ARC_SHOTS_V2_FRAMES=60,63,66,70,76,90`).

### Changes

- **`model-arena`** (finishes `arc_blocks_ai` 19/19):
  - Aligned default `auto_start` to `false` in both `model_arena.pion` and `packages/arc_blocks/src/ai.pion` so rest state matches live v2 (`The answer streams here`, `Ready` pills, `First token – · – tok/s · –`, `Run a prompt, then vote for the better answer`).
  - Updated default prompt and chips (`Top customers in SQL`, `Mutex or semaphore`, `Decline a meeting`), added `leading="play"` on `Run`, and added smooth `eases_to` (`ms=220.0`) answer pane reveal.
  - Updated `v2_blocks.pion` action script to `tap =Run` (avoiding ambiguous match on footer `"Run a prompt..."`) and synced `eval_studio_test.pion` / `v2_props_test.pion`.
- **`prompt-studio`**:
  - Started with empty `outputs` so rest footer reads cleanly (`Simulated reply · Late order`) without a pre-filled reply.
  - Deduplicated model dropdown effort suffix (`!m.contains(e)` with `default_effort=""`) so default shows `Sonnet 5.5 High` while custom models still honor `default_effort`.
  - Replaced variable dots with Lucide icons (`user`, `box`, `file-text`), switched run bar keycaps to `label="Ctrl"`/`label="Enter"` with `leading="play"` on `Run`, and replaced `rbar.show(..., ai_spacer)` with a direct grow spacer so `Run` stays flush right.
  - Updated `v2_blocks.pion` action script to `tap Damaged`.
- **`account-health`** (starts `arc_blocks_data`):
  - Aligned default `account_name` to `"Linear"`, `model_name` to `"Claude Sonnet 5.5"`, and action title to `"Schedule a QBR with Linear"` in both `account_health.pion` and `packages/arc_blocks/src/data.pion`.
- **`budget-variance`**:
  - Rebuilt total and department rows into the live v2 stacked full-width bullet-bar layout (removed table columns; kept `glass_avatar`, `$X of $Y` left, variance + chevron right, and full-width bullet strip below).

### Round 2 Deep 1:1 Rebuild

- **`model-arena`**:
  - Fixed `next_round` so pressing `Run` from `arena_state == "idle"` keeps `round = 1` and renders the real Round 1 Postgres schema choices & SQL (`0.8s / 159 tok/s / $0.0041` and `0.7s / 152 tok/s / $0.0051`) instead of jumping to `Round 2`.
  - Replaced chunky `code_block_node` header chrome inside answer panes with clean `surface_muted` SQL block + rich body directly on white/surface panes (so the soft-grey `Ready` capsule stands out clearly).
  - Replaced bordered `Leaderboard` popover button with a borderless ghost trigger using the `trophy` icon (`headless::Popover`); added `leading="thumbs-down"` on `Both bad`.
- **`prompt-studio`**:
  - Restored full multi-line Fernwood system prompt (`101` / `103` tokens) and updated `Damaged` case to `Lukas Brandt` / `FW-48377` / `Replace or refund damaged items.`.
  - Replaced `head.show(..., ai_spacer)` with a direct grow spacer and added the orange Anthropic mark before `Sonnet 5.5 High`.
  - Increased textarea height to `rows=7`, hid rainbow variable chip row when `variables.length() == 0` (preserving caller-supplied variables), and hid footer `Copy` button when `cur_reply() == ""`.
- **`account-health`**:
  - Added `health_status_pill` with soft-tinted capsule backgrounds on `Needs attention` (amber) and all 5 row status chips (`At risk` red, `Good` green, `Watch` amber).
  - Tightened score gauge arc (`~240°` sweep, `6.5` pt stroke) with `62` / `74` centered inside the arc.
  - Shortened `30d` summary to 1 crisp line (`"Analytics usage fell 18%. Three critical export issues remain open."`) and rendered a hollow circle dot on the `Invoice status` mini sparkline.
- **`budget-variance`**:
  - Reconciled `Month` (`September 2026`: `$3.57M of $3.52M`, `+$54.8k`, `+1.6% over`) and `Quarter` (`Q3 2026, July to September`: `$10.32M of $10.38M`, green `-$54.5k`, `-0.5% under`) line-item amounts to match live v2 across every department.
  - Switched `bullet_strip` glide spec to a `380 ms` `Ease::Out` tween so bullet bars smoothly interpolate across frames `f60..f90`.

### Known Differences

- `account-health` `act1` uses `tap =90d` (`62 -> 74` arc and sparkline morph) whereas live v2 `rest` captures loading `"Reading 5 signals"` and `act1` captures the `30d` summary complete.
- Icons use `invar-ui` `invar_icons` (`IconStyle::Invar`) and corners use Invar smooth corners per repository rules.

## Batch 6 (Deep 1:1 Rebuild): `choropleth-explorer`, `cohort-retention`, `connected-scatter`, `horizon-chart`

Baseline: approved Batch 5 head `c165149` (`arc_blocks_ai` 19/19 complete, `arc_blocks_data` 2/17 approved).
Reference: 2x desktop captures (light and dark, rest, settled actions, and 6-frame motion strips from `ARC_SHOTS_V2_FRAMES=60,63,66,70,76,90`).

### Changes

- **`choropleth-explorer`**:
  - Updated Growth metric headline caption from `"Annualized revenue growth"` to `"Growth year over year"` (synced `blocks_part1_test.pion`).
  - Switched ranked state row icon from `"pin"` to `"map-pin"`.
  - Added `metric_blend_way` (`300ms Ease::Out`) so switching metrics smoothly crossfades all 51 state fill colors across `f60..f76`.
- **`cohort-retention`**:
  - Added sequential crossfade (`eases_to` `ms=300.0`) between Heatmap and Curves (fades out `0..0.5`, fades in `0.5..1.0`) for zero overlap and zero vertical jump.
  - Changed Curves X-axis labels from `M1..M12` to `1..12`, added `— Average, size-weighted` / `— One line per cohort` legend row, and tightened KPI sub-line copy so `"Signed up Aug 2025 to Jul 2026"` stays on one line.
  - Updated `blocks_part1_test.pion` assertions and settle durations.
- **`connected-scatter`**:
  - Converted 4-cell horizontal readout strip into the live v2 **2×2 grid** (`Month | CAC` / `LTV | LTV to CAC`) with soft green `Above 3x target` pill.
  - Added `arc_charts::glide(..., motion::tween(380.0, ease=ui::Ease::Out))` on `CAC`, `LTV`, and `LTV to CAC` so readouts smoothly count in sync with curve morphing across `f60..f76`.
  - Aligned Organic channel data to live v2 (`$340` CAC, `$4,020` LTV, `11.8x`, `"Docs relaunch"` note) and added reactive left-edge label placement flipping `"Jun 2026"` right of the dot when near the Y-axis.
- **`horizon-chart`**:
  - Updated `horizon_day_label` so index `119` renders `"Sunday, September 27"`.
  - Animated all 14 city rows' vertical Y offsets via `arc_charts::glide(..., motion::tween(380.0, ease=ui::Ease::Out))` with opaque row surface grounds so rows slide smoothly during sort changes without text overlap.
  - Updated `v2_blocks.pion` action script from `tap =Latest` to `tap =Name` to align `act1` with live v2's alphabetical sort.

### Known Differences

- `choropleth-explorer` US aggregate growth rate differs from live v2 (`+20.5%` weighted average vs `+14.5%`) and `horizon-chart` synthetic wave series differ in individual city percentages from live v2.
- Icons use `invar-ui` `invar_icons` (`IconStyle::Invar`) and corners use Invar smooth corners per repository rules.

## Batch 7 (Deep 1:1 Rebuild): `journey-flow`, `kpi-drilldown`, `lead-scoring`, `line-replay`

Baseline: approved Batch 6 head `e530850` (AI 19/19, Data 6/17 approved).
Reference: 2x desktop captures (light and dark, rest, settled actions, and 6-frame motion strips from `ARC_SHOTS_V2_FRAMES=60,63,66,70,76,90`; `line-replay` has no `settled.png` in reference so static-all only).

### Changes

- **`journey-flow`**:
  - Moved the `Flow table` toggle and expandable table below the aside (matching live v2's bottom placement) and arranged `Largest drop-offs` + `Plan after setup` side-by-side when narrow so `Free` and `Flow table` fit completely unclipped in both light and dark modes.
  - Added `arc_charts::glide(..., motion::tween(380.0, ease=ui::Ease::Out))` to the paid KPI, visited denominator, and all four breakdown bar numerators/denominators so readouts and bars smoothly interpolate across `f60..f76` (`1,020 → 870 → 700 → 605 → 558 → 546`).
- **`kpi-drilldown`**:
  - Added `Role::Button` accessible label (`label=item.label`) on KPI tile cards so `tap Monthly recurring revenue` triggers the shared-element drilldown transition (previously unclickable by accessible label).
  - Updated `v2_blocks.pion` action script from `tap Active accounts` to `tap Monthly recurring revenue` to match live v2's drilldown `act1`.
- **`lead-scoring`**:
  - Updated Maya Chen's factor breakdown to 4 weighted factors (`Company fit 96`, `Buying intent 95`, `Engagement 92`, `Timing 90`, weighted score `94`).
  - Added smooth `280ms Ease::Out` row fade transition on `Score`/`Newest` sort switch.
- **`line-replay`**:
  - Baseline verified clean in both light and dark (`Launch day`, `Typical Tuesday`, `8:00 pm` callout, `Replay` + scrubber + `0.5x..4x`, and 6 `Key moments` unclipped).

### Round 2 Deep 1:1 Rebuild

- **`journey-flow`**:
  - Top-aligned all 5 positive main-path nodes (`Visited`, `Signed up`, `Onboarded`, `Activated`, `Paid`) at `y=0` with drop-offs hanging below.
  - Aligned `Organic` subtitle (`"8,426 visits in August"`) and exact conserving counts (`Visited 8,426`, `Signed up 2,863`, `Bounced 5,563`, `Onboarded 2,172`, `Dropped 691`, `Activated 1,394`, `Stalled 778`, `Paid 504`, `Free 1,668`).
  - Added `morph_way` (`380ms Ease::Out`) to smoothly interpolate all Sankey ribbons, node bars, node labels, and top visit count (`16,965 → 14,316 → 11,264 → 9,492 → 8,663 → 8,426`).
  - Unified all 4 bottom progress bars (`Largest drop-offs` and `Plan after setup`) to `p().series_1`.
- **`kpi-drilldown`**:
  - Made the shared-geometry expanding detail card 100% opaque `p().surface` from frame 0 (removed outer `.alpha` that caused `f63`/`f66` ghosting).
  - Replaced boxed `Close` button with borderless `x` icon button; added `Aug 26` / `Sep 9` / `Sep 24` X-axis row and `— Last 30 days / Previous 30 days` legend.
  - Updated `Plan` breakdown rows to `Enterprise 46% €84.8k`, `Scale 31% €57.1k`, `Pro 17% €31.3k`, `Starter 6% €11.1k` with `Share%` column.
- **`lead-scoring`**:
  - Fixed `let cur_l = signals::untracked(lead_of)` bug by rendering company marks reactively via `mark_host.pick(...)` so marks stay locked to their lead after sorting to `Newest`.
  - Centered score ring labels with `.over(true, ...).center()`.
  - Updated Maya Chen's chips to `["Demo booked Oct 29", "Compared plans", "12 trial seats", "Asked about SSO"]`.
- **`line-replay`**:
  - Added `"line-replay": "line-replay~replay"` mapping to `make_filmstrip.py` and generated both light and dark 6-frame motion strips.
  - Styled `On site` KPI value in `p().series_1`, added `rotate-ccw` icon on `Replay`, reduced the load dip and shifted `Newsletter sent` decay so `Newsletter sent` and `Top listing of the day` show positive next-hour gains.

### Known Differences

- `kpi-drilldown` overview tiles retain the workspace's existing deterministic `gen_daily_series` values (`€187.4k`, `2,382`).
- `lead-scoring` `act1` exercises `tap Newest` sort rather than the 5.2s autoplay initial scoring reveal (`ref/lead-scoring`).
- Icons use `invar-ui` `invar_icons` (`IconStyle::Invar`) and corners use Invar smooth corners per repository rules.

