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

## Measured from the live page

Read from the page's computed styles and compared frame by frame (60 a second), light and dark: a menu opened and
closed, a copy, a save, a segment's word changed.

| Where | Now, as measured |
| --- | --- |
| Menu panels | split button 192 × 108, dropdown 176 × 109, context menu 208 × 114, account menu 248 × 287; rows 32 / 30 / 34 / 36 pt |
| Menus come | `SplitButton` from .96 and 6 pt up over 280 ms, `DropdownMenu` from .98 and 4 pt up over 140 ms, `ContextMenu` from .95 at its point over 280 ms; clear in 140 ms |
| Account menu comes | from .94 on the snappy spring, about a quarter of its width; its words over 140 ms after its panel |
| Menus go | in 80 ms, clear before they have moved far (.985 and 2–3 pt up; the account menu .97, slowly at first) |
| Chevrons | the split button's and the account menu's turn on the snappy spring, the dropdown's over 140 ms |
| Escape | the trigger shows its focus ring once the menu is gone, however it was opened; the split halves' rings are square where the halves meet |
| An opened trigger | keeps the strong border and the muted ground of the pointer over it |
| Account menu's plan and chosen theme | the link accent, lighter than the accent on a dark page |
| `ButtonGroup`, solid | the lit segment in the strong accent, light and dark |
| `CopyButton` | the copy glyph shrinks by a quarter as it fades in 80 ms; the check's stroke draws itself over 170 ms |
| `ActionButton` | eight rays turning for the wait (from 6 to 9 of 24 out), a lighter check when saved; the button narrows with its new words |

## Differences Kept

- **Words over words:** the reference fades a new word in over the old one; ours hand over, so a new word shows 2–3 frames
  later (`ActionButton`, `CopyButton`, `ButtonGroup`).
- **Settled account menu:** the reference lands 1 pt lower while it moves and jumps up as it settles; ours stays put.
- **Hit targets:** controls drawn at 32 pt are wrapped in at least 36 pt pointer targets to preserve touch and pointer
  ergonomics.
- **Reduced motion:** spring transitions and clip sweeps snap immediately while preserving final contrast and state
  feedback.
