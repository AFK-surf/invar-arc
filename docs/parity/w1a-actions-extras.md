# Wave 1A parity: actions, menus and groups

Clean-room parity record for the 15 Wave 1A action components in `packages/arc_actions` (`split-button`, `button-group`,
`floating-button-group`, `expanding-button-group`, `action-swap`, `icon-morph`, `swipe-actions`, `reactions`,
`dropdown-menu`, `context-menu`, `user-menu`, `theme-switch`, `theme-switch-eclipse`, `theme-switch-split`,
`theme-switch-rise`).

## Method

- **Reference:** published interaction, keyboard, accessibility and motion specifications at
  <https://uiarc.dev/components/<slug>/markdown> paired with local offscreen captures (`ARC_SHOTS_SET=w1a-audit`).
- **Verification:** `ui::Tester` suites in `packages/arc_actions/src/*_test.pion` covering pointer, keyboard, focus
  guards (`key_guard_test.pion`), disabled paths, reduced motion, and `assert_ui_craft` in light and dark modes.
- **Facade:** every tag, preset icon tag (`MenuIcon`, `PlayPauseIcon`, `PlusCheckIcon`, `CopyCheckIcon`, `SunMoonIcon`,
  `ChevronIcon`, `BellIcon`, `HeartIcon`), and `user_menu_sheet_below` helper is re-exported through `packages/arc/src/arc.pion`.

## Components

| Slug | Tag | Key Parity Notes |
| --- | --- | --- |
| `split-button` | `SplitButton` | Joined primary action + chevron menu trigger, keyboard arrow navigation, focus outline inside clipping |
| `button-group` | `ButtonGroup` | Segmented border joining, optional overflow menu, horizontal and vertical orientations |
| `floating-button-group` | `FloatingButtonGroup` | Elevated toolbar pill tray, separators, tooltips and 36 pt pointer targets |
| `expanding-button-group` | `ExpandingButtonGroup` | Width-spring reveal of secondary actions on focus/press |
| `action-swap` | `ActionSwap` | Crossfade/morph label swap keeping width stable across states |
| `icon-morph` | `IconMorph` | Interpolated vector strokes plus 8 preset convenience tags |
| `swipe-actions` | `SwipeActions` | Leading/trailing reveal with spring settle and threshold commit |
| `reactions` | `Reactions` | Toggle counts with tabular numerals and pop feedback |
| `dropdown-menu` | `DropdownMenu` | Typeahead, submenus, separators, headings, Escape unwind |
| `context-menu` | `ContextMenu` | Pointer-anchored menu with keyboard fallback and focus return |
| `user-menu` | `UserMenu` | Presence dot, theme preference control, responsive sheet fallback below `user_menu_sheet_below` |
| `theme-switch` | `ThemeSwitch` | Animated sun/moon toggle synced with `ArcProvider` |
| `theme-switch-eclipse` | `ThemeSwitchEclipse` | Eclipse reveal transition between light and dark |
| `theme-switch-split` | `ThemeSwitchSplit` | Split-plane theme transition |
| `theme-switch-rise` | `ThemeSwitchRise` | Rising sweep theme transition |

## Differences Kept

- **Hit targets:** controls drawn at 32 pt are wrapped in at least 36 pt pointer targets to preserve touch and pointer
  ergonomics.
- **Reduced motion:** spring transitions and clip sweeps snap immediately while preserving final contrast and state
  feedback.
