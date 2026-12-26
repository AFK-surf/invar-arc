# Arc v2 controls

The light and dark Blue previews use Inter at 2× and a 613 × 520 pt viewport. Both candidates reserve the same
136 pt demo width for Upload file. Compare the main row at its own center, excluding the feedback below the demo.
The native runs use 60 Hz. Browser values interpolate the animation-frame samples at the same timestamps.

| Light preview | Browser | Previous | Current |
| --- | --- | --- | --- |
| Primary group opacity held | 0.84 | 1 | 0.84 |
| Focused input edge | #0f67e0 | #171717 | #0f67e0 |
| Switch thumb left at 100 ms, pt | 244.06 | 240 | 244 |
| Selection left at 100 ms, pt | 245.47 | 267.5 | 245 |
| Checkbox fill opacity at 100 ms | 0.036 | 0 | 0.037 |

The thumb and selection measurements use the inside of the stroke corrected for its thickness, sampled at
0.5 pt resolution. The selection scan uses a row clear of text. Corner coverage affects that scan near the ends.
The browser's first animation frame varies between runs, especially for the dark checkbox. Native press opacity
fades with the Out tween. The input caret still follows the platform editor's width and blink cycle.
The switch uses a half-point inside stroke for the browser's outer spread. Glyph and corner coverage differ.

## Repeat capture and additional previews

A separate run samples computed styles at capture time relative to the browser input event.
Hold those styles during image readback. Native frames use the nearest 60 Hz sample for the middle
row and a fixed 800 ms final sample. The earlier interpolated 100 ms values describe a different run.
The counts below are pixels with a difference of at least 25 in any RGB channel, summed over three
2× crops (rest, transition, end). They include text, imagery and demo layout. The first five controls
use the original baseline. The other five use the first control revision as their baseline. Their updated
fixtures also include the new badge accessories, the shorter dialog copy and the Orbit demo.

| Preview | Theme | Browser middle / native middle (ms) | Browser end (ms) | Previous → current pixels | % of crop before → after |
| --- | --- | ---: | ---: | ---: | ---: |
| button | light | 101.8 / 100.0 | 808.2 | 38876 → 5496 | 35.70 → 5.05 |
| button | dark | 108 / 100.0 | 802.7 | 39708 → 5199 | 36.46 → 4.77 |
| input | light | 137.9 / 133.33 | 802.9 | 29096 → 14364 | 3.94 → 1.94 |
| input | dark | 112 / 116.67 | 807.8 | 28774 → 14150 | 3.89 → 1.91 |
| checkbox | light | 106.5 / 100.0 | 802.1 | 8828 → 8256 | 5.94 → 5.56 |
| checkbox | dark | 119.1 / 116.67 | 808.7 | 8622 → 7927 | 5.81 → 5.34 |
| switch | light | 102.9 / 100.0 | 813.6 | 5476 → 4677 | 5.37 → 4.59 |
| switch | dark | 109.1 / 116.67 | 803.7 | 5552 → 5146 | 5.44 → 5.05 |
| segmented-control | light | 101.4 / 100.0 | 829.5 | 7133 → 5089 | 4.70 → 3.35 |
| segmented-control | dark | 102 / 100.0 | 802.2 | 6992 → 4900 | 4.61 → 3.23 |
| badge | light | 102.5 / 100.0 | 805.9 | 95234 → 53940 | 5.65 → 3.20 |
| badge | dark | 110.2 / 116.67 | 805.7 | 95981 → 50036 | 5.70 → 2.97 |
| dialog | light | 324.1 / 316.67 | 825 | 263644 → 48971 | 16.26 → 3.02 |
| dialog | dark | 132.3 / 133.33 | 803 | 109689 → 66866 | 6.76 → 4.12 |
| dot-matrix-loader | light | 102.2 / 100.0 | 802.5 | 104562 → 69437 | 6.21 → 4.12 |
| dot-matrix-loader | dark | 102 / 100.0 | 801.9 | 103442 → 64290 | 6.14 → 3.82 |
| sparkline | light | 105.7 / 100.0 | 802 | 38943 → 24902 | 3.35 → 2.14 |
| sparkline | dark | 105.5 / 100.0 | 801.9 | 35660 → 22293 | 3.07 → 1.92 |
| bar-chart | light | 108.9 / 116.67 | 802 | 132285 → 47440 | 4.77 → 1.71 |
| bar-chart | dark | 102.3 / 100.0 | 802.3 | 132969 → 47800 | 4.80 → 1.72 |

- Primary now releases from 0.84. At 33 ms the light preview interpolates to 0.933 and the native
  tween reaches 0.953. The upload icon uses the existing arrow with a thinner stroke.
- Input uses fractional line heights. The editor still draws a 2 pt caret where the preview uses 1 pt.
- The switch shadow, checkbox fade and selection spring still vary during a frame.
- Badges default to pills with optional avatar, remove action and transparent outline. The example uses
  a placeholder. Icon advances and the timing of the style selector still vary.
- Dialog uses a bare close glyph and medium footer buttons. A single shadow approximates the layers.
  The title uses Inter pending a heading face. The panel fade and scale still differ during opening.
- Sparkline separates positive change ink from line ink and dims the tail. The curve and hover
  transition differ. Both charts reuse the existing digit wheels. Wheel phase and opacity still differ.
  Bar width is 28 pt in both renderings. The clipped 26.4 pt number row is checked against Total for 36 frames.
- The matrix now has a 6.944 pt dot at 56 pt and an Orbit variant. Pattern phases and trajectories
  differ, particularly Ripple, Bars and Spin. The demo delays determinate progress during the first second.

## Motion and background checks

The reference trace was collected without screenshots. The panel and scrim have
separate fade curves. Width follows a damped expansion. The open title uses the
inner Inter 15/500 line box (21.75 pt, tracking −0.075 pt). The color picker
measures the contents below its header before clipping them during expansion.
The previous final height jump was 4.66 pt at 176 Hz.

Each of the five matrix patterns was measured on a 5 × 5 grid over 7.2 seconds
per theme. Mean absolute alpha errors at the nearest 60 Hz frame were 0.00025 /
0.00041 for Wave, 0.00043 / 0.00056 for Ripple, 0.00724 / 0.00872 for Orbit,
0.00011 / 0.00027 for Bars and 0.00017 / 0.00022 for Spin (light / dark).
The discontinuities can differ by one frame, up to 0.86 alpha for Orbit and
0.636 for Ripple.

Sparkline fades each changed digit through a single glyph to avoid overlapping
text and paints no backdrop. The reference overlaps the outgoing and incoming
digits briefly. Bar chart rolls two and eight positions on the measured example.
The original overlap with Total could not be reproduced and its cause remains
unknown. Icon shapes and avatar placeholders also affect the counts below.
The button now uses the standard icon path. The whole cropped preview includes
the demo, and intermediate screenshots may pause browser animation. Counts sum
three 2× frames with a largest channel difference of at least 25.

| Case | Pixels before | Pixels after | Share |
| --- | ---: | ---: | ---: |
| button light | 5496 | 5634 | 5.05% → 5.17% |
| button dark | 5199 | 5322 | 4.77% → 4.89% |
| checkbox light | 8256 | 8256 | 5.56% → 5.56% |
| checkbox dark | 7927 | 7929 | 5.34% → 5.34% |
| badge light | 53940 | 50612 | 3.20% → 3.00% |
| badge dark | 50036 | 50319 | 2.97% → 2.99% |
| dialog light | 48971 | 49491 | 3.02% → 3.05% |
| dialog dark | 66866 | 62702 | 4.12% → 3.87% |
| dot-matrix-loader light | 63016 | 38872 | 3.74% → 2.31% |
| dot-matrix-loader dark | 63065 | 37873 | 3.74% → 2.25% |
| sparkline light | 24902 | 24949 | 2.14% → 2.15% |
| sparkline dark | 22293 | 22406 | 1.92% → 1.93% |
| bar-chart light | 47440 | 47890 | 1.71% → 1.73% |
| bar-chart dark | 47800 | 48413 | 1.72% → 1.75% |
| color-picker light | 269533 | 151096 | 11.83% → 6.63% |
| color-picker dark | 199931 | 140401 | 8.78% → 6.16% |
