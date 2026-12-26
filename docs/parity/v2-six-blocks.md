# Six interactive v2 previews

Reference date 2026-12-24, 2× raster. Set ARC_FONT_DIR to a directory outside the checkout.
Install Pillow, then use the shared preview tool with the directory holding one set of v2
metadata and the rest, act1_mid and act1_settled PNGs per preview.

```sh
python3 scripts/parity_px.py fonts --download
python3 scripts/parity_px.py block cta-section light --ref "$REF" --out "$OUT"
```

Repeat with dark and the other slugs below. The shared tool locks the small integer-pixel
translation found at rest across all three frames. The table compares light resting
previews against the same Inter baseline, counting pixels where at least one channel
differs by more than 24 levels. The search radius is four device pixels per axis.

|Preview|Initial light (%)|Revised light (%)|
|---|---:|---:|
|billing-overview|7.3730|3.7929|
|cta-section|3.4850|1.1185|
|invite-people|5.4016|3.2153|
|mrr-waterfall|7.2115|3.3214|
|team-members|7.9477|4.2475|
|two-factor-setup|5.1709|3.6488|

Across all 125 light previews the median moved from 6.5462% to 6.3059%.
84 improved, 12 were unchanged and 29 got worse. 81 remain above 5%, down from 87.
The largest increases are revenue-explorer (+0.9781 percentage points), delivery-tracker
(+0.1557) and small-multiples (+0.1093). The first and last include the revised shared
segmented control. Delivery tracking has a narrower stage. The remaining increases
are at most 0.033 points, including changes to palette and edge coverage.

## Desktop motion at 60 Hz

Frame zero denotes the last unchanged sample and frame one the first visible change.
The measurements cover both themes, with 1,230 browser samples across the six previews.
The sample counts below include each action's captured lead-in where available.

- Team (170 per theme) uses a custom three-option list with descriptions. The
  36 pt invite row sets the menu anchor. The sequence opens the list, hovers
  Admin, Member and Viewer, then selects Viewer and verifies closure. The trigger
  shows the selected value. Email addresses use reserved domains.
- Billing (61 per theme) measures the collapsed and expanded content and reveals
  the actions after the layout starts. The sampled dark button edge settles at
  530.5 pt versus 532 pt. The amount and period share a baseline.
- CTA (61 per theme) switches to Banner. Each variant supplies its own copy.
  The shared segmented thumb is still in motion at browser frame six. Portraits
  use drawn reflections. The exact color transitions differ from the originals.
- Two-factor (61 light, 73 dark) scales and fades the copy confirmation. The
  provider mark uses fixed brand colors. The QR symbol encodes a sample account,
  which changes its module pattern.
- MRR (61 each for Jul, Aug and Sep per theme) keys ticks by amount. An outgoing
  tick that would obscure incoming labels disappears immediately, including
  $425k between $420k and $430k. Other departing ticks move and fade. A rapid
  three-way change exercises interrupted transitions. Totals roll by digit.
- Invite (73 per theme) follows the measured input height. The clean dark trace
  expands from 40 to 154 pt. Repeated recordings restarted at inconsistent points
  even with the same target. Both themes use one uninterrupted spring. Relative to
  the clean trace the card height has 0.142 pt mean absolute error, 0.899 pt maximum
  and a final height of 721.80 pt versus 721.703 pt. Chips clip inside the field to
  prevent overlap with helper text (raw frames 000–014 dark and 000–021 in the
  interrupted light recording). The tens column opens and fades while units roll.
  Reset reverses the column change. The seat count and Send label animate together.
  The hidden Send digit starts at one. Both rolls use a 0.30 s visual spring.
  Seats lock between 96.68% and 97.41% progress (frames 18 and 19),
  Send between 99.980% and 99.986% (38 and 39). Remaining travel differs
  too, about 0.166 and 0.0008 digits on the last moving frames.

### Invite diagnostic limits

The 759 × 600 animation is pending framework support. The centered card reaches
its 55 pt inset and the motion checker flags the resulting stop. Static layout
tests cover both sides of this boundary. Dynamic tests use a taller host with
checks enabled. Diagnostic images use a 759 × 932 capture cropped per frame to
the 600 pt viewport using the measured height and the same centering constraint.
The full-height end comparison aligns the card tops and excludes the page below
840 pt. Cropping cannot reproduce the original pointer path. The current framework
rechecks a stationary pointer at spring completion, leaving the Sample list hover
visible through raw frame 023 instead of clearing by 007. No local hover reset or
motion-check exemption is applied.

### Follow-up outside the six previews

Workspace Sidebar uses a stronger border on hover. Support, MCP and Docs search
use foreground. Docs was measured with forced hover because content obscured the
target. The monospace file is also needed by copy-button, security-settings and
toc-progress. These cases are outside this comparison.

The original Team capture used a text search for Viewer, which also matched a
pending invitation. To reproduce the corrected selection set ARC_SHOTS_ONLY
to team-members, ARC_SHOTS_TEAM_CHOOSE to 1 and ARC_SHOTS_V2_DYN_FRAME to 315.
The pointer selects the menu row at (489, 284). The pointer does not request
a keyboard focus outline. The selection test checks the trigger text bounds.

### MRR motion measurements

At 60 Hz each theme has 61 samples per switch, starting with the first
changed period control. The first sample still shows the previous amount.
For each digit column, read the glyph with the largest opacity. Include
a growing or shrinking column once its own opacity is at least 0.5.
For Jul the fourth, eighth and thirteenth frames read $454,440, $442,120
and $431,910 on both sides. All 3,294 readings across nine rolling fields
match. The seven compact bar labels differ on 92 of 2,562 readings as the
sampled spring positions round to tenths of a thousand.

Rows retain their identity by account name. The bar and row keep their
own motion even when text must yield to a nearer retained row. This hides
text in 48 row samples per theme. The maximum measured difference in row
position is 0.53 pt or less and the maximum bar length difference is 1.10 pt
or less. The native track is 609 pt wide versus 607.8125 pt. The secondary
line changes without overlapping text, so its switch can lag by one frame.
Reversing Jul back to Q3 after seven frames tests both the text collision
check and the final positions of all three retained rows.

### Select chevrons

Standard Select opens and closes over 140 ms with the entrance curve.
At 2×, the principal axis of the rendered strokes stays within 0.56 degrees
of the measured DOM rotation across frames 0 through 12 in both themes.
Of 48 v2 captures (seven blocks and Select, two themes, three states),
only the two standard Select opening midpoints changed. The other callers
are Checkout Live, Env Variables, Import Wizard, Multi Step Form,
Notification Preferences, Settings Command and Team Members. The block
captures do not exercise every nested menu.

Team uses its own 240 ms chevron interpolation in both directions. Its
37 evenly spaced control points match the role picker animation. The
measured maximum difference was 0.39 degrees or less. When selecting
Viewer, the invite trigger returns to the surface color in four frames.
The underlying row waits for the 80 ms menu exit and fades over 180 ms,
starting at frame six. Sampled background channels can differ by one
level. Pointer selection omits the keyboard ring and its associated fill.
The full preview uses the measured 15 pt vertical inset.
