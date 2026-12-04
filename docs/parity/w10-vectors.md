# Catalogue symbols and hardware at 3×

The specimen contains 116 labelled cells and 99 distinct names. The five package tables account for 112 cells (44 surfaces, 41 AI, 14 rich text, nine pickers and four AI extras). The last row covers the monitor, reaction, gift and trash marks used outside those tables. Each group uses its production entry point. Framework symbols keep their original contours. The extra 24-unit paths use the framework SVG sampler at three device pixels per point, including the small interior arcs in the face, hand and brain symbols.

## Capture

```sh
mkdir -p review/glyphs review/hardware
ARC_SHOTS_SET=w10-glyphs ARC_SHOTS_OUT=review/glyphs pionc run packages/arc_shots
ARC_SHOTS_SET=w7b-px ARC_SHOTS_ONLY=arming-switch,padlock-toggle ARC_SHOTS_SCALE=3 \
  ARC_SHOTS_OUT=review/hardware pionc run packages/arc_shots
```

For a driven frame, supply the input script in `ARC_SHOTS_DRIVE` and the frame number in `ARC_SHOTS_FRAME`. To capture the armed switch, tap “Lift safety cover”, tap “Arm switch”, then move the pointer off the plate and let the springs settle. To capture the locked padlock, tap its body at (314, 234) in the preview. The review includes the real browser preview at device scale 3, the baseline at `b380619` and the revised native rendering. All three columns use integer-pixel crops at their original resolution. The two native interaction recordings use the same inputs at 60 fps.

## Hardware measurements

Mean absolute RGB error per channel, on a 0–255 scale. The fixed rectangles cover 1338 × 852 device pixels on the switch and 364 × 596 on the padlock. They exclude the surrounding preview card and its heading. The same rectangle and alignment are used on both versions in each comparison.

| Component | Theme | State | Baseline | Revised |
| --- | --- | --- | ---: | ---: |
| Arming switch | Light | Cover closed | 19.82 | 13.75 |
| Arming switch | Light | Cover lifted | 20.78 | 13.72 |
| Arming switch | Light | Armed | 21.96 | 14.13 |
| Arming switch | Dark | Cover closed | 18.16 | 14.27 |
| Arming switch | Dark | Cover lifted | 17.33 | 11.66 |
| Arming switch | Dark | Armed | 19.58 | 13.08 |
| Padlock | Light | Unlocked | 8.27 | 7.24 |
| Padlock | Light | Locked | 7.73 | 7.50 |
| Padlock | Dark | Unlocked | 7.93 | 6.67 |
| Padlock | Dark | Locked | 7.13 | 7.08 |

The smoked guard reveals the ball and shaft through its face when shut. Its bevel, latch and hinge sweep across the well as it opens. The metal socket, shaft, ball and faceted lens share the plate pass. The padlock has a narrower moving reflection, a bevel on the shackle and a recessed keyway. Both controls alternate two owned targets when their paint changes so a retained frame can present the new texture during interaction. Both targets are released with the control.

The switch's remaining differences are most visible on the lifted guard's free edge, the reflections across the lamp and the engraved text. The padlock's remaining differences are in the brush streaks and the shape of the glow within the keyway. The darkest locked face has the smallest measured change (0.05 levels). The native materials generate their grain and highlights procedurally.

## Other artwork

Light and dark comparisons cover the pebble, spark, ghost, gesture hand, charger socket and cable, wheel pointer and rim, and two provider marks. The spark rays now have consistent winding at their bases. One closed contour defines the palm and fingers. The wheel pointer pivots around its mounting hole. The pixel mascot retains its square cells, and the cube retains its projected planar faces.
