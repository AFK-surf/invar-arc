# Arc v2 corners and input borders

The reference draws ordinary round corners: computed styles read on 2026-12-24 over the light previews of all 347
entries report round (superellipse(1)) wherever a radius is set. Arc keeps Invar's smooth corners instead, a continuous
curve at the same radius, on every control, card and floating surface. This difference is kept on purpose: the radii
themselves are the reference's, only the curve differs. The regression test checks drawn nodes in a dialog, drawer,
popover, dropdown menu, select and tooltip.

The v2 Project name input has a 14 pt radius and a 1 pt border. With a blue accent,
the measured OKLCH triples in light and dark were as follows.

| State | Light | Dark | Token |
|---|---|---|---|
| Rest and hover | .885 0 0 | .33 .002 286 | border_strong |
| Focus | .54 .20 259 | .60 .19 258 | accent |
| Invalid, including focus | .54 .21 25 | .72 .18 23 | danger |

Hover and focus previously used foreground. For the error measurement the preview
input was forced to aria-invalid=true. A live Blue to Violet change is tested while
the field retains focus.

## Border sampling

In a 613 by 520 pt preview at 2x, centering a 522.63 pt field puts its left edge
at 45.185 pt. The light rest edge spans three red-channel samples (228, 217, 241).
At 523 pt the same edge spans two (217, 217), matching Chrome. The top still spans
three. Changing a centered card height from 246.6 to 246 pt likewise takes the top
from three samples (240, 236, 247) to two (236, 236). These straight-edge results
are the same whichever way a corner is drawn. Fractional layout differs by element and axis.
A global translation would disturb already aligned edges. Keep the preview origin
unchanged and compare individual layout bounds before changing component sizes.
