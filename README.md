# Invar Arc

A multi-style component library for [Invar](https://github.com/AFK-surf/invar), written in pure
[Pion](https://github.com/AFK-surf/pion). It reimplements the interactions of the 259 components of the
[Arc](https://uiarc.dev) catalogue natively, on Invar's fine-grained signals, headless behaviours, motion and GPU
renderer. Nothing is ported from web sources: each component is rebuilt from its published interaction, keyboard,
accessibility and motion specification.

**Status: Wave 2B.** The design-token foundation, all 20 action components, 6 text effects and all 12 feedback
components are done; the other 221 are tracked in [`catalog/components.json`](catalog/components.json) (summary in [`catalog.json`](catalog.json) and
[`llms.txt`](llms.txt)).

| Light | Dark |
| --- | --- |
| ![Wave 0, light](shots/w0-light.png) | ![Wave 0, dark](shots/w0-dark.png) |
| ![Keyboard focus, light](shots/w0-focus-light.png) | ![Keyboard focus, dark](shots/w0-focus-dark.png) |
| ![Text effects, light](shots/w1b-light.png) | ![Text effects, dark](shots/w1b-dark.png) |
| ![Actions, menus and groups, light](shots/w1a-light.png) | ![Actions, menus and groups, dark](shots/w1a-dark.png) |
| ![Wave 2B feedback, light](shots/w2b-light.png) | ![Wave 2B feedback, dark](shots/w2b-dark.png) |

## Packages

| Package | What it holds |
| --- | --- |
| [`arc_tokens`](packages/arc_tokens) | Theme mode, 8 accents, density, the semantic palette (light and dark × 8 accents), type / space / radius scale, motion presets (`motion::Spec`), and the `theme_ctx` (`ui::Context[ArcTokens]`) with `<ArcProvider>` |
| [`arc_parts`](packages/arc_parts) | The parts every micro-package shares: number helpers, `live_getter`, `tokens_now`, label text and its measure, `focus_outline`, `press_scale`, fades and springs, `spinner`, `check_mark`, and `ArcTask` (what async handlers are handed) |
| [`arc_actions`](packages/arc_actions) | `Button`, `ActionButton`, `SplitButton`, `ButtonGroup`, `FloatingButtonGroup`, `ExpandingButtonGroup`, `CopyButton`, `ActionSwap`, `IconMorph`, `ConfirmMorph`, `HoldToConfirm`, `SwipeActions`, `Reactions`, `DropdownMenu`, `ContextMenu`, `UserMenu`, `ThemeSwitch` (+ `Eclipse`, `Split`, `Rise`, `ThemeTransition`) |
| [`arc_text`](packages/arc_text) | `TextReveal`, `InViewTitle`, `TextMorph`, `TextShimmer`, `WaveText`, `SlotText` |
| [`arc_feedback`](packages/arc_feedback) | `Alert`, `Toast`, `ToastStack` (+ `ToastStackProvider`, `ArcToaster`), `AnnouncementBar`, `CookieConsent`, `UndoToast` (+ `UndoToastRow`, `UndoToastRowAction`), `Progress`, `Skeleton`, `Stepper`, `Countdown`, `UsageMeter`, `OnboardingChecklist` |
| [`arc_pickers`](packages/arc_pickers) | `Checkbox`, `RadioGroup`, `Switch`, `SegmentedControl`, `Rating`, `ToggleGroup`, `Slider`, `ElasticSlider`, `RangeHistogramSlider`, `RulerSlider`, `WindowRange`, `LensRange`, `Calendar`, `DatePicker`, `DateRangePicker`, `TimePicker`, `ColorPicker`, `EmojiPicker`, `SignaturePad`, `FileDropzone`, `AvatarUpload` (dates are `headless_core::CalDate`) |
| [`arc`](packages/arc) | The facade: every tag behind one import |
| [`arc_shots`](packages/arc_shots) | Offscreen evidence pictures drawn by Invar's native renderer (outside the workspace: it links the native host) |

Every component is a `*_node` builder plus a PascalCase Pion-JSX tag, themed by the nearest `<ArcProvider>`.

## Use

```toml
# pion.toml
[dependencies]
arc = { git = "https://github.com/AFK-surf/invar-arc.git", rev = "<sha>", subdir = "packages/arc" }
```

```pion
import "arc"
import "ui"
import "view"

pub fn settings(root : view::View, saving : () -> Bool, save : () -> Unit) -> Unit {
  <arc::ArcProvider in={root} mode={.Dark} accent={.Violet} ground>
    <ui::Col pad={24.0} gap={12.0}>
      <arc::Button label="Save changes" loading_by=>{ saving() } on_press=>{ save() } />
      <arc::CopyButton value="npx arc add button" label="Copy command" />
      <arc::ConfirmMorph label="Delete project" icon="trash" prompt="Delete this project?" mode={.Hold} />
      <arc::HoldToConfirm label="Hold to revoke key" confirmed_label="Revoked" />
    </ui::Col>
  </arc::ArcProvider>
}
```

`<ConfirmMorph>` can also be controlled: `state_by=>{ state.get() }` plus `on_state` to grant each change. Async handlers are handed an `arc_parts::ArcTask` to settle: `on_action={fn(task) { start(fn(ok) { if ok { task.resolve() } else { task.reject() } }) }}`.

## Develop

Needs a Pion toolchain at the revision in `.github/workflows/ci.yml` (`PION_SHA`):

```sh
export PIONC=/path/to/pionc PION_QBE=/path/to/qbe PION_RT_LIB=/path/to/libpionrt.a
$PIONC check --package arc_actions && $PIONC test --package arc_actions   # one package, seconds
$PIONC fmt --check && $PIONC check && $PIONC test                         # the whole workspace
python3 scripts/gen_catalog.py --check                                    # catalogue and llms.txt in step
python3 scripts/gen_palette.py --check                                    # generated palette in step
python3 scripts/check_hygiene.py                                          # nothing machine-local committed
ARC_SHOTS_OUT=shots $PIONC run packages/arc_shots                         # shots/{w0,w0-focus,w1b,w1a,w1a-more,w1a-menus,w2b}-{light,dark}.png (macOS / Linux)
ARC_SHOTS_SET=w2b-stages ARC_SHOTS_OUT=/tmp/stages $PIONC run packages/arc_shots  # each feedback stage alone, at uiarc.dev's preview size
ARC_SHOTS_SET=w1a-audit ARC_SHOTS_OUT=/tmp/audit $PIONC run packages/arc_shots   # each wave 1A component alone, for the pixel audit
```

See [`AGENTS.md`](AGENTS.md) for the rules every component follows.

## License

MIT. Arc is a separate project; this library shares no code with it.
