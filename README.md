# Invar Arc

A multi-style component library for [Invar](https://github.com/AFK-surf/invar), written in pure
[Pion](https://github.com/AFK-surf/pion). It reimplements the interactions of the Arc v2 catalogue (synced to
`2026-12-23T14:03:37Z`; target 222 components + 125 blocks/screens = 347 items) natively, on Invar's fine-grained
signals, headless behaviours, motion and GPU renderer. Nothing is ported from web sources: each component is rebuilt
from its published interaction, keyboard, accessibility and motion specification.

![The showcase, light](shots/showcase-light.png)

![The showcase, dark](shots/showcase-dark.png)

The pictures above are the showcase (`packages/arc_showcase`), drawn at 2x by Invar's native renderer: the seven
categories with a search over every component, a theme console (light / dark, 8 accents, compact / comfortable
density, reduced motion) that drives the whole page, live components of each category and an interactive index of all 222
(click any entry to open its live preview stage). Run it with `$PIONC run packages/arc_showcase_app`.

**Status: 222 / 222 Arc v2 components (50 v1 components removed; all 3 new v2 components added) and 125 / 125 Arc v2 blocks and screens (110 blocks + 15 screens; 31 removed v1 entries pruned).** By category:
Actions 19, Inputs 45 (inputs, pickers and the rich text editor), Disclosure 17, Feedback 12, Data 45 (data display and
charts), Text 5, and Special 79 (`SlotText`, 23 AI components, 16 AI, growth and diagram components, 8 effects, 26
navigation and motion surfaces, 2 components in real 3D perspective, 1 GPU shader component and 2 microphone components).
Every component is tracked in [`catalog/components.json`](catalog/components.json) and every block/screen in [`catalog/blocks.json`](catalog/blocks.json) (summary in
[`catalog.json`](catalog.json) and [`llms.txt`](llms.txt)). The workspace is thirty micro-packages with `ui::Tester`
unit tests (keyboard, pointer, state, disabled paths and Invar's craft audit, light and dark), plus two packages outside
it that link the native host: the showcase app `arc_showcase_app` and the offscreen evidence package `arc_shots`.

| Category | Count | Packages |
| --- | --- | --- |
| Actions | 19 | `arc_actions` |
| Inputs | 45 | `arc_inputs` (23), `arc_pickers` (21), `arc_richtext` (1) |
| Disclosure | 17 | `arc_disclosure` |
| Feedback | 12 | `arc_feedback` |
| Data | 45 | `arc_data` (24), `arc_charts` (21) |
| Text | 5 | `arc_text` |
| Special | 79 | `arc_text` (`SlotText`), `arc_ai` (23), `arc_ai_extras` (16), `arc_fx` (8), `arc_surfaces` (26), `arc_showcase_fx` (2), `arc_shaders` (1), `arc_audio` (2) |
| **All** | **222 / 222** | |

Each wave's overview, drawn by `arc_shots`:

| Light | Dark |
| --- | --- |
| ![Wave 0, light](shots/w0-light.png) | ![Wave 0, dark](shots/w0-dark.png) |
| ![Keyboard focus, light](shots/w0-focus-light.png) | ![Keyboard focus, dark](shots/w0-focus-dark.png) |
| ![Text effects, light](shots/w1b-light.png) | ![Text effects, dark](shots/w1b-dark.png) |
| ![Actions, menus and groups, light](shots/w1a-light.png) | ![Actions, menus and groups, dark](shots/w1a-dark.png) |
| ![Feedback, light](shots/w2b-light.png) | ![Feedback, dark](shots/w2b-dark.png) |
| ![Disclosure, light](shots/w2a-light.png) | ![Disclosure, dark](shots/w2a-dark.png) |
| ![Inputs, light](shots/w3a-light.png) | ![Inputs, dark](shots/w3a-dark.png) |
| ![Pickers, light](shots/w3b-light.png) | ![Pickers, dark](shots/w3b-dark.png) |
| ![Data display, light](shots/w4a-light.png) | ![Data display, dark](shots/w4a-dark.png) |
| ![Charts, light](shots/w4b-light.png) | ![Charts, dark](shots/w4b-dark.png) |
| ![Rich text editor, light](shots/w5-light.png) | ![Rich text editor, dark](shots/w5-dark.png) |
| ![AI, light](shots/w6a-light.png) | ![AI, dark](shots/w6a-dark.png) |
| ![AI, growth and diagrams, light](shots/w6b-light.png) | ![AI, growth and diagrams, dark](shots/w6b-dark.png) |
| ![Effects, light](shots/w7b-light.png) | ![Effects, dark](shots/w7b-dark.png) |
| ![Surfaces, light](shots/w7a-light.png) | ![Surfaces, dark](shots/w7a-dark.png) |
| ![3D perspective, light](shots/w7c1-light.png) | ![3D perspective, dark](shots/w7c1-dark.png) |
| ![GPU shaders, light](shots/w7c2-light.png) | ![GPU shaders, dark](shots/w7c2-dark.png) |
| ![Microphone, light](shots/w7c3-light.png) | ![Microphone, dark](shots/w7c3-dark.png) |

## Packages

| Package | What it holds |
| --- | --- |
| [`arc_tokens`](packages/arc_tokens) | Theme mode, 8 accents, density, the semantic palette (light and dark × 8 accents), type / space / radius scale, motion presets (`motion::Spec`), and the `theme_ctx` (`ui::Context[ArcTokens]`) with `<ArcProvider>` |
| [`arc_parts`](packages/arc_parts) | The parts every micro-package shares: number helpers, `live_getter`, `tokens_now`, label text and its measure, `focus_outline`, `press_scale`, fades and springs, `spinner`, `check_mark`, `kbd_cap_node`, and `ArcTask` (what async handlers are handed) |
| [`arc_actions`](packages/arc_actions) | `Button`, `ActionButton`, `SplitButton`, `ButtonGroup`, `FloatingButtonGroup`, `ExpandingButtonGroup`, `CopyButton`, `ActionSwap`, `IconMorph`, `ConfirmMorph`, `HoldToConfirm`, `SwipeActions`, `Reactions`, `DropdownMenu`, `ContextMenu`, `UserMenu`, `ThemeSwitch` (+ `Eclipse`, `Split`, `Rise`, `ThemeTransition`), `CartFly` (+ `CartFlyCart`, `CartFlyButton`) |
| [`arc_text`](packages/arc_text) | `TextReveal`, `InViewTitle`, `TextMorph`, `TextShimmer`, `WaveText`, `SlotText` |
| [`arc_feedback`](packages/arc_feedback) | `Alert`, `Toast`, `ToastStack` (+ `ToastStackProvider`, `ArcToaster`), `AnnouncementBar`, `CookieConsent`, `UndoToast` (+ `UndoToastRow`, `UndoToastRowAction`), `Progress`, `Skeleton`, `Stepper`, `Countdown`, `UsageMeter`, `OnboardingChecklist` |
| [`arc_pickers`](packages/arc_pickers) | `Checkbox`, `RadioGroup`, `Switch`, `SegmentedControl`, `Rating`, `ToggleGroup`, `Slider`, `ElasticSlider`, `RangeHistogramSlider`, `RulerSlider`, `WindowRange`, `LensRange`, `Calendar`, `DatePicker`, `DateRangePicker`, `TimePicker`, `ColorPicker`, `EmojiPicker`, `SignaturePad`, `FileDropzone`, `AvatarUpload` (dates are `headless_core::CalDate`) |
| [`arc_disclosure`](packages/arc_disclosure) | `Tabs`, `Breadcrumb`, `MegaMenuMorph`, `TocProgress`, `ScrollArea`, `Accordion`, `ExpandableCard`, `ResizablePanels`, `ExpandableText`, `Dialog`, `Drawer`, `BottomSheet`, `Popover`, `HoverCard`, `Tooltip`, `ShareAccess`, `ConfirmPopover` |
| [`arc_inputs`](packages/arc_inputs) | `Input`, `Textarea`, `PasswordField`, `PasswordStrength`, `SearchField`, `ExpandingSearch`, `InlineEdit`, `NumberField`, `MoneyInput`, `PhoneInput`, `ScrubInput`, `TagInput`, `MentionInput`, `ShortcutRecorder` (+ `ShortcutList`, `ShortcutKbd`), `Select`, `Combobox`, `MultiSelect`, `MorphSelect`, `ChipGroup`, `RadioCards`, `BillingToggle`, `FormField`, `QuantityMorph` |
| [`arc_richtext`](packages/arc_richtext) | `RichTextEditor` |
| [`arc_data`](packages/arc_data) | `Pagination`, `Avatar`, `AvatarGroup`, `Badge`, `StatusDot`, `PresenceStack`, `Card`, `MetricCard`, `EmptyState`, `MetricTicker`, `AnimatedCounter`, `DataGrid`, `SortableDataTable`, `TreeTable`, `TreeView`, `ReorderableList`, `FilterToolbar`, `CodeBlock`, `JsonViewer`, `Timeline`, `CommentThread`, `ChatThread`, `ImageCompare`, `Carousel`, `CardStack`, `Kbd` |
| [`arc_charts`](packages/arc_charts) | `LineChart`, `BarChart`, `DonutChart`, `Streamgraph`, `BrushChart`, `WaffleChart`, `SlopeChart`, `Sparkline`, `Gauge`, `ActivityHeatmap`, `Ridgeline`, `Treemap`, `SplitBar`, `Beeswarm`, `Sunburst`, `SankeyFlow`, `FunnelChart`, `RadarChart`, `RealtimeStream`, `RaceBarChart`, `ChordDiagram` |
| [`arc_ai`](packages/arc_ai) | `AgentConsole`, `AgentStatus`, `ToolCall`, `AgentPlan`, `AgentTimeline`, `ContextWindow`, `ReasoningBlock`, `SourceCards`, `ModelCard`, `AiWorkflow`, `CodeSuggestion`, `GhostText`, `ImageGeneration`, `DictationButton`, `SpeechPlayer`, `MeetingSummary`, `ReplyDraft`, `AgentHandoff`, `PiiRedaction`, `ResponseFeedback`, `LlmCostCalculator`, `ProviderKeys`, `GenerationStats`, `AiTranslate`, `TldrToggle`, `ConnectorSetup`, `SmartFormFill`, `EnrichColumn`, `TicketRouter`, `AskYourData`, `AgentCursor` |
| [`arc_ai_extras`](packages/arc_ai_extras) | `ProviderStatus`, `TrainingRun`, `AiCommand`, `StarterPrompts`, `AiMascot`, `ImageReveal`, `AiSpark`, `PixelMascot`, `GhostMascot`, `CubeMascot`, `ToneTuner`, `UpgradePrompt`, `ReferralCard`, `TrialBanner`, `TeamSwitcher`, `LiveVisitors`, `SocialProofToast`, `InstallSnippet`, and the diagrams `DataFlow`, `PaymentFlow`, `DnsResolution`, `ModelTraining`, `MultiRegionFailover`, `VectorSearch`, `BranchGraph`, `AgentLoop`, `MixtureOfExperts`, `SpeculativeDecoding`, `PromptCache`, `ReasoningTree`, `ObservabilityTrace` |
| [`arc_fx`](packages/arc_fx) | `CelebrateButton`, `SlideToConfirm`, `ChargeSession`, `ArmingSwitch`, `PadlockToggle`, `DotMatrixLoader`, `StickerPeel`, `TicketTear`, `OrbitLogos`, `PrizeWheel`, `DotGrid`, `ImageTrail`, `GravityWell`, `GestureOnboarding`, `CursorTrailDraw`, `ServerRack` |
| [`arc_surfaces`](packages/arc_surfaces) | `GlassMagnifier`, `ShareSheet`, `ActionMorph`, `MorphNav`, `Dock`, `LiquidTabBar`, `OrbitMenu`, `GooeyMenu`, `GlassMenu`, `GlassSegmented`, `GlassCard`, `GlassTabBar`, `SheetStack` (+ `Sheet`, `SheetTrigger`), `WalletStack`, `ControlCenter`, `CardToArticle`, `LinkUnfurl`, `ProductGallery`, `LightboxGallery`, `PhotoGrid`, `InfiniteMoodboard`, `NowPlaying`, `BookingPill`, `ActivityRings`, `TimeDial`, `DateReel`, `KeycapKeyboard`, `CodeMagicMove`, `TypewriterTerminal`, `StretchRefresh`, `FeedbackMorph`, `MorphLoader`, `SkeletonMorph` (+ `MorphBlock`), `FolderStack` |
| [`arc_showcase_fx`](packages/arc_showcase_fx) | Components in real 3D perspective (`ui::perspective_3d`, `ui::perspective_strips`): `HoloCard`, `CoverFlow` (+ `cover_item`), `PageCurl`, `CardMirrorForm` |
| [`arc_shaders`](packages/arc_shaders) | Components on custom GPU fragment shaders (`ui::CustomShader`, `ui::ShaderTarget`): `InkFluid`, `GradientMesh`, `BlackHole`, `SpoilerDust` (+ `Spoiler`, `SpoilerText`), `SandText`, `ShatterButton` (+ `Shatter`) |
| [`arc_audio`](packages/arc_audio) | The microphone components on `ui::MicStream`: `VoiceOrb` (+ `VoiceTranscript`, `VoiceControls`, `VoiceMode`), `VoiceRecorder` (+ `voice_message`, `voice_peaks`) |
| [`arc`](packages/arc) | The facade: every component tag behind one import |
| [`arc_blocks`](packages/arc_blocks) | The blocks and screens facade: all 125 Arc v2 blocks and screens (110 blocks + 15 screens) behind one import |
| [`arc_blocks_auth`](packages/arc_blocks_auth) | 13 auth and account blocks |
| [`arc_blocks_forms`](packages/arc_blocks_forms) | 17 forms, onboarding (`OnboardingTour`), settings, and command blocks |
| [`arc_blocks_workspace`](packages/arc_blocks_workspace) | 16 workspace and collaboration blocks |
| [`arc_blocks_marketing`](packages/arc_blocks_marketing) | 8 marketing and landing blocks |
| [`arc_blocks_commerce`](packages/arc_blocks_commerce) | 9 commerce and billing blocks |
| [`arc_blocks_ai`](packages/arc_blocks_ai) | 19 AI and agent blocks |
| [`arc_blocks_data`](packages/arc_blocks_data) | 18 data and analytics blocks |
| [`arc_blocks_fx`](packages/arc_blocks_fx) | 10 interactive FX blocks |
| [`arc_screens`](packages/arc_screens) | 15 full application screens (including `DocsSite`) |
| [`arc_showcase`](packages/arc_showcase) | The showcase page (`showcase_page`, `<ShowcasePage>`): navigation and search over the generated catalogue index, the theme console, click-to-preview stage, and 222 / 222 live interactive component previews |
| [`arc_showcase_app`](packages/arc_showcase_app) | The showcase in a window (outside the workspace: it links the native host) |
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
$PIONC run packages/arc_showcase_app                                      # the showcase in a window (macOS / Linux)
ARC_SHOTS_OUT=shots $PIONC run packages/arc_shots                         # every wave's overview, shots/*-{light,dark}.png (macOS / Linux)
ARC_SHOTS_SET=showcase ARC_SHOTS_OUT=shots $PIONC run packages/arc_shots  # the showcase pictures, shots/showcase-{light,dark}.png
ARC_SHOTS_SET=w2b-stages ARC_SHOTS_OUT=/tmp/stages $PIONC run packages/arc_shots  # each feedback stage alone, at uiarc.dev's preview size
ARC_SHOTS_SET=w1a-audit ARC_SHOTS_OUT=/tmp/audit $PIONC run packages/arc_shots   # each wave 1A component alone, for the pixel audit
```

## For agents

- [`llms.txt`](llms.txt) lists every tag with its package, category and reference specification; `catalog.json` is the
  same in JSON. Both, and the showcase's index (`packages/arc_showcase/src/catalog_gen.pion`), are generated from
  `catalog/components.json` by `scripts/gen_catalog.py`: edit that file, never the outputs.
- Import `arc` for every tag or one micro-package; wrap the screen in `<ArcProvider>`; pass getters (`x_by=>{ ... }`)
  for live values. Every tag has a `*_node(parent, ...)` builder twin.
- [`AGENTS.md`](AGENTS.md) holds the rules every component follows (specification first, tokens, keys, motion, the
  gates and the parity method).

## License

MIT. Arc is a separate project; this library shares no code with it.
