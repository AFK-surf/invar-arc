# Wave 1B parity: text effects

Clean-room parity record for the 6 components in `packages/arc_text` (`text-reveal`, `in-view-title`, `text-morph`,
`text-shimmer`, `wave-text`, `slot-text`).

## Method

- **Reference:** published specifications at <https://uiarc.dev/components/<slug>/markdown> paired with offscreen
  overview captures (`shots/w1b-light.png`, `shots/w1b-dark.png`).
- **Verification:** `ui::Tester` suites in `packages/arc_text/src/*_test.pion` verifying settle timing, trigger modes,
  reduced motion (zero frame-clock reads at rest), and `assert_ui_craft` in light and dark modes.
- **Facade:** all 6 tags are re-exported through `packages/arc/src/arc.pion` and exercised in `packages/arc/src/arc_test.pion`.

## Components

| Slug | Tag | Key Parity Notes |
| --- | --- | --- |
| `text-reveal` | `TextReveal` | Staggered line/word reveal settling cleanly at full alpha |
| `in-view-title` | `InViewTitle` | Entrance keyed to `in_view` visibility signal |
| `text-morph` | `TextMorph` | Shared-baseline morph between dynamic strings without jumping width |
| `text-shimmer` | `TextShimmer` | Specular gradient sweep controlled by `active` (zero clock reads when inactive) |
| `wave-text` | `WaveText` | Per-glyph vertical wave with `Manual` rest mode and replay support |
| `slot-text` | `SlotText` | Tabular odometer digit wheels driven by `number` / `value` changes |

## Differences Kept

- **Idle discipline:** shimmer and looping wave effects only read the frame clock while actively playing; showcase
  cards mount them inside a `moving_card` header play/pause toggle so resting screens stay idle.
- **Reduced motion:** reveals, morphs, and digit wheels swap in place without vertical travel while preserving readable
  contrast.
