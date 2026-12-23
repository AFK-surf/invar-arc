# Wave 2B parity: feedback

Clean-room parity record for the 12 feedback components in `packages/arc_feedback` (`alert`, `toast`, `toast-stack`,
`announcement-bar`, `cookie-consent`, `undo-toast`, `progress`, `skeleton`, `stepper`, `countdown`, `usage-meter`,
`onboarding-checklist`).

## Method

- **Reference:** published specifications at <https://uiarc.dev/components/<slug>/markdown> paired with stage captures
  (`ARC_SHOTS_SET=w2b-stages`) and overview sheets (`shots/w2b-light.png`, `shots/w2b-dark.png`).
- **Verification:** `ui::Tester` suites in `packages/arc_feedback/src/*_test.pion` covering live-region roles,
  timers/dismissal, undo commit/restore, focus guards, reduced motion, and `assert_ui_craft` in light and dark modes.

## Components

| Slug | Tag | Key Parity Notes |
| --- | --- | --- |
| `alert` | `Alert` | Semantic tones paired with icon and text, optional dismiss and action |
| `toast` | `Toast` | Inline notification card with tone icon and action button |
| `toast-stack` | `ToastStack` | Managed queue (`ArcToaster`, `ToastStackProvider`), stacked peek offsets, hover fan-out |
| `announcement-bar` | `AnnouncementBar` | Rotating banner messages with action link and dismissal |
| `cookie-consent` | `CookieConsent` | Category toggles, accept/reject/customize actions, persisted state |
| `undo-toast` | `UndoToast` | Deferred removal with slide-out animation, keyboard shortcut and undo restore |
| `progress` | `Progress` | Determinate and indeterminate track with optional tabular percentage |
| `skeleton` | `Skeleton` | Placeholder lines respecting reduced motion |
| `stepper` | `Stepper` | Compact and full step indicators with clickable completed steps |
| `countdown` | `Countdown` | Compact and card countdown timers with tabular numerals |
| `usage-meter` | `UsageMeter` | Segmented proportional bar with legend and limit warning |
| `onboarding-checklist` | `OnboardingChecklist` | Progress summary with expandable step rows and completion state |

## Differences Kept

- **Live regions:** state changes announce through polite status semantics paired with visible icons and copy rather
  than color alone.
- **Reduced motion:** toasts, bars, and skeleton placeholders avoid continuous shimmer or slide travel while preserving
  final state feedback.
