# Orbit Logos, 24 December 2026

The desktop preview is 1226 × 1748 pixels at 2×. The offscreen runs use the
same 14 brands, theme, viewport and fonts. Only the capture copy sets the
two initial angles to the angles measured in each theme. Rest uses the
rest angles. Motion starts from the click angles in the reference trace.

| Theme | State | Mean absolute RGB error, previous → current | Pixels over 16 now |
|---|---|---:|---:|
| Light | All | 1.278 → 1.106 | 0.986% |
| Light | Payments, 1 s | 0.939 → 0.838 | 0.817% |
| Dark | All | 1.125 → 0.927 | 0.993% |
| Dark | Payments, 1 s | 0.825 → 0.697 | 0.782% |

The shared marks include transparent Linear stripes. The core uses the fill
accent. The moving category pill sits below medium labels. Filtered faces
scale to 86% on a critically damped spring of stiffness 1110. The whole face,
including its connection check, desaturates and fades to 32% opacity over
180 ms on a (0.22, 1, 0.36, 1) cubic Bezier. Hit areas remain 52 pt.

Stripe and Shopify park at six o'clock on separate critically damped springs
of stiffness 676. A new target preserves both the current angle and angular
velocity, as measured when switching from Payments to Dev after 48 ms. All resumes
from the parked angles. Reduced motion stops autoplay and snaps the rings
and faces. The test interrupts Payments with Dev after 48 ms and checks both
positions and the face width and opacity before and immediately after.

Each ring has a fixed angular spacing. Measure its anchor by the centroid
of the flat brand colour, compensating the logo's offset at the parked frame.
Relative to the reference button centres at 60 Hz, peak angular errors in
light are 0.13° inner and 0.20° outer. In dark they are 0.18° and 0.20°.
The residual pixel differences include the brand paths, text rasterization,
shadow falloff and the title change on the first frame. The first offscreen
sample has the old caption. The reference already shows Payments.

The Linear path fits the brand view box and the Shopify S reveals the disc.
The 78 pt centre has a 1 pt rim and a 26.5 pt mark. The count group exposes
a single sentence even when the digits use a different ink.

Run `pionc test --json packages/arc_fx` to reproduce the remaining failure.
On the pinned framework the 48 ms reversal trips sizes_steady on a projected
coordinate of the outer ring. Both translation axes declare the same angular
driver. The test and continuous spring remain in place pending projection
support in the framework.
