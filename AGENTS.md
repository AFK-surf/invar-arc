# Working on `invar-arc` (for agents)

Invar Arc rebuilds the Arc component catalogue (259 components) in pure Pion on Invar. Read this before adding or
changing a component.

## 1. What a component is

- **Specification first.** Before writing a component, read its `https://uiarc.dev/components/<slug>/markdown`
  (props, keyboard, accessibility, motion, responsive notes) and match it one to one. Where a brief and the
  published specification disagree, the specification wins; say so in the PR. Never copy React, CSS or any other
  source: rebuild the behaviour from the specification.
- **Reuse before writing.** Behaviour comes from `invar/headless` (`headless::button`, toggles, menus, ...), icons
  from `invar/icons` (`icons::icon_node`, names in `icons::icon_names()`), motion from `invar/motion`
  (`NodeWay`, `motion_spring`, `tween`), tokens from `arc_tokens`. Shared parts of this repo (focus outline, press
  scale, spinner, drawn check, fades, width springs, the hold drive, `ArcTask`) live in
  `packages/arc_actions/src/00_parts.pion` and `01_hold.pion`. Missing framework primitives go upstream into
  `AFK-surf/invar` first, never as a one-off here.
- **Two entry points.** A `*_node(parent, ...) -> view::View` builder taking getters (`() -> T`) and a PascalCase
  Pion-JSX tag whose props use `into x~ : view::Live[T]` + `x_by? : () -> T` and leading-dot enums. Add the tag to
  the `arc` facade too.
- **Tokens, never literals.** Colours, sizes, radii and motion come from `arc_tokens::tokens(v)` (followed inside
  `view::Live::By` bindings) or `tokens_now(v)` (a creation-time snapshot). Reading a reactive value while building a
  node without tracking it fails Invar's `STRICT_READ_UNTRACKED` gate: read it inside a binding or untracked.
- **Room and focus.** Pointer targets are at least 36 pt (draw a smaller visual inside a transparent hit area).
  Keyboard focus draws the outline (`focus_outline`, keyboard focus only, never on a pointer press); controls inside a
  clipping container use `inset=true`. Hosts report key presses and auto-repeats, not releases: holds follow the
  repeat gap (`01_hold.pion`).
- **Motion.** Presses scale to the tokens' `press_scale` on the snappy spring; widths that follow new content spring
  (morph growing, smooth shrinking); labels fade in. Reduced motion (`tokens.motion.reduced`) turns springs into
  snaps; fades and progress still show.

## 2. Gates (all must pass before a PR)

- Unit tests with `ui::Tester` for every component: pointer, keyboard and state transitions, disabled paths, and
  `t.assert_ui_craft(label=...)` in each state that settles (rest, focused, each face), light and dark.
- `pionc fmt --check`, `pionc check`, `pionc test` on the workspace; iterate on one package
  (`pionc test --package <pkg>`) and run the whole workspace before pushing.
- `python3 scripts/gen_catalog.py --check`: mark a component `done` in `catalog/components.json` only when its
  package exports the tag and a test renders it (the script verifies both).
- Offscreen evidence: extend `packages/arc_shots` with the new components, run
  `ARC_SHOTS_OUT=shots $PIONC run packages/arc_shots`, and look at `shots/w0-light.png` and `shots/w0-dark.png`
  yourself before asking for review: sharp text, labels on one baseline, readable contrast, nothing clipped or
  overlapping, concentric corners.

## 3. Repository rules

- Public MIT repository: no machine names, private paths, internal product names, model names or personal data in
  code, comments, commits or PRs (`python3 scripts/check_hygiene.py` catches the mechanical cases).
- `AFK-surf/invar` is pinned to one revision in `pion.toml` (`[workspace.dependencies]`) and
  `packages/arc_shots/pion.toml`; bump both together and keep `PION_SHA` in CI on the Pion revision that invar
  revision is built with.
- CI: one job per OS, `timeout-minutes: 3`, aiming at 60 s; never split jobs or shard to dodge the limit.
- Generated files: `packages/arc_tokens/src/palette_gen.pion` (`scripts/gen_palette.py`), `catalog.json` and
  `llms.txt` (`scripts/gen_catalog.py`). Edit the generators' inputs, never the outputs.
