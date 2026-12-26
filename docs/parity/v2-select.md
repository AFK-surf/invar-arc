# Select, v2 reference from 2026-12-24

Run arc_shots with ARC_SHOTS_SET=v2-components, ARC_SHOTS_ONLY=select and the
verified ARC_FONT_DIR. The six 2× frames cover the closed trigger, 100 ms after
opening and the open menu at 800 ms in both themes. The starting render uses the
same preview scene and the old control.

|Measurement|Before|After|Reference|
|---|---|---|---|
|Trigger icon count|0|1|1|
|Design ink x in pt|59.5|83.5|83.5|
|Open chevron|Down|Up|Up|
|Design ink at 100 ms, light / dark red channel|198 / 74|23 / 235|23 / 235|
|Selected at 100 ms, light / dark|#f4f5f8 / #1e2023|#e1ecfd / #232e40|#e1ecfd / #232e40|
|Selected at rest after opening|#edf3fe / #202731|#e1ecfd / #232e40|#e1ecfd / #232e40|
|First solid selected pixel, pt|50.5|52|52|
|Last shadow pixel at center, pt|470 / 468.5|421.5 / 434|421.5 / 434|

The selected row sample is at (315, 305) pt. The first full pixel can differ
from the antialiased edge by 1 pt. Shadow extent at 100 ms is 1 pt shorter in
light and 3 pt shorter in dark as the shadow follows the popup spring. Icon
outlines follow the shared library. The team block owns its custom role trigger. The standard trigger shares the Input hover edge.

## Selection and dismissal

Both menus open in 140 ms with ease_enter, from 6 pt above the anchor at
0.97 scale. The standard list keeps the left edge fixed and Team keeps the
right edge fixed. Both shrink to 0.98 on dismissal. A reversal before settling
uses a critically damped spring from the current opacity, offset and scale.

At 60 Hz the first four opening alphas are .559, .811, .918 and .966.
The standard exit measures .537, .255 and .113 over the first three frames
of a 140 ms ease_standard tween. Team measures .309, .073 and .013 over an
80 ms exit. Both translate up 3 pt. Fixed 2× crops of Research and Admin
show the glyphs moving up 5 and 7 pixels (standard) and 5 and 6 pixels
(Team) on the first two exit frames, including the scale contribution.
These displacements use row contrast correlation against the open frame.
The average of the brightest 55 absolute luminance changes relative to the
closed frame, normalized to the open frame, differs from DOM alpha by up to
.011 on entry and .006 on exit across both themes. Contrast becomes too low
to locate individual letters near the end of the fade.

The trigger keeps its baseline and fades through one caption in 150 ms.
The reference overlaps two captions during that transition. Keeping one text
run prevents overlapping glyphs. Reduced motion switches the caption and
hides the panel immediately.

For menus above the trigger, the standard reference in both themes has
a bottom-left origin. Its 122 pt panel ends at 522.5 pt, with the trigger at
526.25 pt. Translation runs from +6 pt to zero and exits to +3 pt. A trailing
Team menu above the trigger uses the inferred bottom-right counterpart. No
above-trigger Team recording was available. During a reversal the transform
spring keeps its velocity while the exit fade runs from its current opacity
to zero within the mount lifetime. The 50 ms open followed by an 80 ms close
test checks the last drawn opacity is below .02.
