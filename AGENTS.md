# Working on `invar-arc` (for agents)

Invar Arc rebuilds the Arc v2 component catalogue (synced to `2026-12-26`; target 224 components + 125
blocks/screens = 349 items, currently 224 / 224 components and 125 / 125 blocks/screens migrated to v2) in pure Pion
on Invar. Read this before adding or changing a component.

## 1. What a component is

- **Specification first.** Before writing a component, read its `https://uiarc.dev/components/<slug>/markdown`
  (props, keyboard, accessibility, motion, responsive notes) and match it one to one. Where a brief and the
  published specification disagree, the specification wins; say so in the PR. Never copy React, CSS or any other
  source: rebuild the behaviour from the specification.
- **Reuse before writing.** Behaviour comes from `invar/headless` (`headless::button`, toggles, menus, ...), icons
  from `invar-ui/invar_icons` (Invar style, via `arc_parts::icon_node` or `arc_parts::glyph_node`), motion from `invar/motion`
  (`NodeWay`, `motion_spring`, `tween`), tokens from `arc_tokens`. Parts two or more micro-packages share (number
  helpers, `live_getter`, `tokens_now`, focus outline, press scale, spinner, drawn check, fades, width springs, label
  text and its measure, `ArcTask`) live in `packages/arc_parts` and nowhere else; what one package alone needs stays
  in that package's `00_parts.pion` (the hold drive: `arc_actions/src/01_hold.pion`). Missing framework primitives go
  upstream into `AFK-surf/invar` first, never as a one-off here.
- **Two entry points.** A `*_node(parent, ...) -> view::View` builder taking getters (`() -> T`) and a PascalCase
  Pion-JSX tag whose props use `into x~ : view::Live[T]` + `x_by? : () -> T` and leading-dot enums. Add the tag to
  the `arc` facade too.
- **Tokens, never literals.** Colours, sizes, radii and motion come from `arc_tokens::tokens(v)` (followed inside
  `view::Live::By` bindings) or `tokens_now(v)` (a creation-time snapshot). Reading a reactive value while building a
  node without tracking it fails Invar's `STRICT_READ_UNTRACKED` gate: read it inside a binding or untracked.
- **Room and focus.** Pointer targets are at least 36 pt (draw a smaller visual inside a transparent hit area).
  Drag controls such as sliders, rulers, window ranges and signature pads retain pointer emphasis when the reference does.
  Keyboard focus draws the outline (`focus_outline`, keyboard focus only, never on a pointer press); controls inside a
  clipping container use `inset=true`. Hosts report key presses, their auto-repeats and their releases: a hold or a
  pressed look follows its key from down to up with `ui::on_key_up` (paired by the host to the node that took the
  press; `Tester::key_release` in tests), ignores the repeats in between, and lets go when the focus leaves
  (`01_hold.pion`); never guess a release from gaps between repeats.
- **Keys stay with their control.** A key is asked of every node that takes keys, topmost first, whatever holds the
  focus: every `View::on_key` / `on_key_first` handler first returns `false` unless `arc_parts::focus_in(node)` (read
  untracked) or an explicit active state of its own (an open menu, a pending question) says the key is its. Add a
  test that mounts the control beside a focused neighbour taking no keys and presses its keys there
  (`*/src/key_guard_test.pion`). A `view::Key`'s `mods` are ui's `mod_shift_key` (1), `mod_ctrl`, `mod_alt`,
  `mod_cmd` (8); the `key_in_*` bits belong to a key catcher's `ui::KeyIn` only (there `key_in_shift` is 8).
- **Motion.** Presses scale to the tokens' `press_scale` on the snappy spring; widths that follow new content spring
  (morph growing, smooth shrinking); labels fade in. Reduced motion (`tokens.motion.reduced`) turns springs into
  snaps; fades and progress still show. Depth is real 3D: `ui::perspective_3d` for a subtree that leans or turns (flat
  at rest, drawn in place), `ui::perspective_strips` for a mesh cut from a texture (a `ui::capture_frame_snapshot` of
  the frame as it was); a transition that keeps the old page on screen uses that snapshot, never a painted stand-in.

## 2. Gates (all must pass before a PR)

- Unit tests with `ui::Tester` for every component: pointer, keyboard and state transitions, disabled paths, and
  `t.assert_ui_craft(label=...)` in each state that settles (rest, focused, each face), light and dark.
- `pionc fmt --check`, `pionc check`, `pionc test` on the workspace; iterate on one package
  (`pionc test --package <pkg>`) and run the whole workspace before pushing.
- `python3 scripts/gen_catalog.py --check`: mark an entry `done` in `catalog/components.json` or `catalog/blocks.json`
  only when its package (and `arc_blocks` for blocks/screens) exports the tag and a test renders it (the script verifies
  both).
- Offscreen evidence: extend `packages/arc_shots` with the new components, run
  `ARC_SHOTS_OUT=shots $PIONC run packages/arc_shots`, and look at `shots/w0-light.png` and `shots/w0-dark.png`
  yourself before asking for review: sharp text, labels on one baseline, readable contrast, nothing clipped or
  overlapping, concentric corners.
- **Pixel parity with the live reference, every wave**: every difference from <https://uiarc.dev> is one we keep on
  purpose, never one we missed.
  1. Add the wave's cases to `scripts/uiarc_cases.mjs` (each control in each state: variants, sizes, disabled,
     keyboard focus, hover, every face) and take the reference once per slug, light and dark, neutral and violet:
     `node scripts/capture_uiarc_ref.mjs --slug <slug> [--accent violet]` (local Chrome over the DevTools protocol,
     no npm packages; never `playwright install` on a shared machine). A state the preview cannot reach is set with
     the attribute its own styles read and marked `forced`.
  2. Add the twin of every case to `packages/arc_shots/src/parity.pion` (same label, icon, variant, size, state) and
     draw them: `ARC_SHOTS_PARITY=1 [ARC_SHOTS_ACCENT=violet] ARC_SHOTS_OUT=<dir> $PIONC run packages/arc_shots`.
  3. Compare: `python3 scripts/parity_report.py --wave <wave> --cand <dir> [--accent violet]` for cells, or
     `python3 scripts/parity_px.py --wave <wave> --cand <dir>` for whole previews (add the wave's slugs to `WAVES`
     there). They write `shots/parity/` sheets (reference | Invar | heat map) and per-case metrics;
     `scripts/pixel_compare.py` compares any two pictures. Run them and read them every wave.
  4. Read every row of the sheets yourself. Fix each miss in the component (height, padding, radius, edge, ground,
     ink, type size and weight, tracking, icon size and stroke, gap, shadow, disabled look, focus ring) with a unit
     test pinning the measured value, and draw again until nothing is left outside the words and icons but what the
     words' own advances move.
  5. Write `docs/parity/<wave>.md`: method, metrics before and after, what was fixed, and every difference kept with
     its measured size and why it stays ([`docs/parity/w0-actions.md`](docs/parity/w0-actions.md) is the model).
     Commit the document with the wave and attach the heat-map sheets to the PR for review. **Never commit
     `shots/parity/*.png`** (several MB each, regenerated from the commands; `.gitignore` keeps them out).
- **One set of parity tools.** The parity tools in `scripts/` are these shared CLIs: `capture_uiarc_ref.mjs` (cells
  and the whole preview), `capture_uiarc_scene.mjs` (a preview's scene; `--preview` for its element dump),
  `cdp_lib.mjs`, `uiarc_cases.mjs`, `parity_report.py` (cells), `parity_px.py` (whole previews; `frames` generates a
  wave's audit frames), `pixel_compare.py`. Never add a wave's own capture or comparison script: give the shared one
  a `WAVES` / `FRAMES` entry or a flag.

## 3. Repository rules

- Public MIT repository: no machine names, private paths, internal product names, internal development/review model
  names or personal data in code, comments, commits or PRs (`python3 scripts/check_hygiene.py` catches the mechanical
  cases). Sample model display names used in public `uiarc.dev` AI demo components (e.g. `ModelPicker` / `AiChat`
  default data) are intentional demo content and are distinct from internal model names.
- `AFK-surf/invar` is pinned to one revision in `pion.toml` (`[workspace.dependencies]`),
  `packages/arc_shots/pion.toml` and `packages/arc_showcase_app/pion.toml`; bump all three together, their
  `[workspace.overrides]` too (`invar_icons` pins an invar revision of its own), and keep `PION_SHA` in CI on the Pion
  revision that invar revision is built with.
- CI: two workspace-layer shards per OS (`components` and `blocks`, established in PR #41), each capped at
  `timeout-minutes: 3` and aiming at 60 s. The workflow validates that `COMPONENTS_PKGS` + `BLOCKS_PKGS` exactly
  partition `[workspace].members` in `pion.toml` (no duplicates, no omissions); do not split jobs arbitrarily to
  dodge slow tests. Only `main` saves caches (pull requests restore them) and `main` runs are never cancelled; the
  `ci-policy` job runs the org's pinned CI policy linter (`AFK-surf/pion` `reusable-ci-policy.yml`) over
  `.github/workflows` on every push.
- Generated files: `packages/arc_tokens/src/palette_gen.pion` (`scripts/gen_palette.py`); `catalog.json`,
  `llms.txt` and `packages/arc_showcase/src/catalog_gen.pion` (`scripts/gen_catalog.py`). Edit the generators'
  inputs, never the outputs.
