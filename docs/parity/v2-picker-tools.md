# Emoji, signature and file picker previews

The 2× offscreen sheets use the desktop pointer positions in both themes.
The surrounding conversation, example file image and Sign action are host
fixtures. The preview avatar and platform emoji outlines still differ.

## Signature

Ten equal moves start at (306.31, 188.77) and end at (406.31, 170.77).
The previous replay computed the step count from elapsed time, which
put the two mid frames at different coordinates. At moves eight and
seven the right edges now measure 379.5 and 369.5 pt against 379.76
and 369.85. Across ten moves the largest difference between a 2× ink
pixel and the reference path bound is 0.90 pt. Release gives 406.5 vs
406.48. The pen follows a filtered point with a round cap, then narrows
at the released endpoint. The width model approximates pressure from
speed. Exported point samples retain their original coordinates.

The pad aspect is 600 by 260. Sign here measures 56.5 pt on both
sides, previously 65.5. Ink begins 2.5 pt lower. The light selection
reads (237,243,254) vs (236,243,254), dark (31,38,51) on both sides.
Blue and violet samples match at (28,80,181) and (104,60,197) in light,
(128,179,253) and (186,163,254) in dark. Disabled tool ink reads
105 and 149. Export buttons are 88 pt wide with no stroke. Pointer
focus retains bottom emphasis and keyboard focus the full ring.

## Emoji

Switching skin tone left the thumbs-up box at (32,144) but rebuilding
the grid lost the following tap. Only toneable glyphs now change.
The test taps the original position again. Down and PageDown exercise
the visible highlight, preview, scrolling, focus and query.

The idle hand uses separate alpha values for the desktop grayscale
glyph. Its light minimum moved from 222 to 190 (reference 189) and
dark maximum from 64 to 104 (reference 104). The prompt starts at
151.5 vs 150.5 pt, previously 156.5. The host preview uses a second
inset shadow. The light sample at (40,212) is 246 on both sides.

## Files

The paper stack uses gray side rules and a 14 pt center icon box.
The final filename begins at (107,398.5) vs (108,397.5) pt. Retry
ink occupies 51 vs 52 pt, with a 0.5 pt top difference. The entire
row pitch of 66 pt collapses over 220 ms. Reduced motion keeps a
short monotone height transition using the fast token and a fade,
with no slide. The test measures the following row during and after.

## Profile photo

Both sides are taken at 2× with the crop open ("Adjust photo" on screen) before any frame counts, light and dark.

| Measured | Reference | Here |
| --- | --- | --- |
| Example card, at rest / cropping | 317.8 / 626.0 pt | 317.8 / 625.8 pt |
| Card height while it opens, cancels or saves, largest difference in a frame | | 3.9 / 1.0 / 1.0 pt |
| Stage, circle | 464.6 × 248 r 26, 184 | the same |
| Zoom row | 32 + 8 + 200 + 8 + 32, thumb 18, track 4 | the same |
| Zoom step, most | 0.25, 4× | the same |
| Button at the end of its range | alpha 0.4 | the same |
| Photo round the mask, at rest / in hand | 0.24 / 0.42 | the same |
| Pull of 24 pt past the edge at 1× | 15.77 pt | 15.77 pt |
| Scrim over the photo while it uploads | 0.306 | the same |

One smooth spring carries the circle, the stage, the words and the room they take, in both directions. The new photo
fades over 180 ms, the avatar's own, drawn above it, over 140 ms.
The published specification closes an upload with a second ring, wider by 12% and faded over 480 ms. The live component
never shows it: its element is mounted already at opacity 0 and scale 1.12 and nothing animates it (read on every
frame after two saves in a row, light and dark, on the page's own clock without reduced motion). What is on screen
wins, so there is no second ring here.

Kept: the words' last 4 pt of travel (frames 13 to 20) end up to 5.5 pt ahead of the reference, whose words slow down
there while its card does not. Title and hint lines are 19 and 17 pt (18.84 and 17.39), so the buttons' hairlines
under them stay on whole pixels. "Uploading 100%" goes at once where the reference blurs it out under "Photo updated"
for five frames: words are not drawn over words here. A small button rounds by 12 pt (13), the shared button's own.
