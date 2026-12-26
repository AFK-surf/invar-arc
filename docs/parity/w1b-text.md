# Wave 1B parity: text effects

Clean-room parity record for the 6 components in `packages/arc_text` (`text-reveal`, `in-view-title`, `text-morph`,
`text-shimmer`, `wave-text`, `slot-text`).

## Method

- **Reference:** published specifications at <https://uiarc.dev/components/<slug>/markdown> paired with live-page
  static and frame-by-frame captures (light and dark, 13 actions across `text-reveal`, `in-view-title`, `text-morph`,
  `text-shimmer`, `wave-text`).
- **Verification:** `ui::Tester` suites in `packages/arc_text/src/*_test.pion` verifying settle timing, trigger modes,
  reduced motion (zero frame-clock reads at rest), and `assert_ui_craft` in light and dark modes.
- **Facade:** all 6 tags are re-exported through `packages/arc/src/arc.pion` and exercised in `packages/arc/src/arc_test.pion`.

## Static Metrics (pixels differing by > 24)

| Slug | Light | Dark |
| --- | --- | --- |
| `text-reveal` | 0.62% | 0.60% |
| `in-view-title` | 0.72% | 0.58% |
| `text-morph` | 0.38% | 0.37% |
| `text-shimmer` | 0.35% | 0.33% |
| `wave-text` | 0.52% | 0.51% |

## Components

| Slug | Tag | Key Parity Notes |
| --- | --- | --- |
| `text-reveal` | `TextReveal` | 180 ms word reveal (16 ms stagger, 0.32 em rise) with blur, opacity, and rise together on `ease_enter`; measures with display typeface bits when set |
| `in-view-title` | `InViewTitle` | Five variants aligned (`blur`, `words`, `lines`, `tracking`, `wipe`): 180 ms piece (100 ms fade, 140 ms blur, 40 ms stagger, 0.059 em line gap), 0.06 em per-letter tracking opening, 280 ms wipe |
| `text-morph` | `TextMorph` | Single-node per-glyph morph with shared-letter glide, 3 pt blur on entering/leaving glyphs, smooth width spring, and no text-over-text stacking |
| `text-shimmer` | `TextShimmer` | 2.2 em linear specular sweep across a muted base with three-step bell; label change crossfades in one node (120 ms out / 180 ms in) with zero clock reads at rest |
| `wave-text` | `WaveText` | Three variants (`wave`, `bounce`, `scatter`) with 16 ms stagger, 0.06 per-letter decay, 440 ms settle, 232.6 ms bounce hop, and 0.595-amplitude tint; display typeface in previews |
| `slot-text` | `SlotText` | Tabular odometer digit wheels driven by `number` / `value` changes, measured with inherited typeface bits |

## Differences Kept

- **Idle discipline:** shimmer and looping wave effects only read the frame clock while actively playing; showcase
  cards mount them inside a `moving_card` header play/pause toggle so resting screens stay idle.
- **Reduced motion:** reveals, morphs, and digit wheels swap in place without vertical travel while preserving readable
  contrast.
- **Sub-pixel typography:** remaining 0.33%–0.72% static pixel diffs come from font rasterization and glyph advance
  differences (~0.5–1 pt).
