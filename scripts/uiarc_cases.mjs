// The parity cases of each Arc component: which control of the live uiarc.dev preview to look at, and how to bring
// it into the state (clicks, holds, keyboard focus, or an attribute the published CSS already styles, marked
// `forced`). `slow` stretches the demo's own timers so a short state holds still; `box` measures a part of the
// control instead of its root. Class names are matched by their stable prefix (`[class*="button_primary"]`).
//
// Every case id here has a twin cell in packages/arc_shots (the parity sheet) drawn with the same label, icon,
// variant, size and state.

const FIT = '[data-fit-layer]';

const btn = (cls) => `button[class*="${cls}"]`;

export const CASES = {
  button: {
    rules: ['button_'],
    cases: [
      { id: 'primary-md', find: { text: 'Save changes' } },
      { id: 'secondary-md', find: { text: 'Secondary' } },
      { id: 'ghost-md', find: { text: 'Ghost' } },
      { id: 'danger-md', find: { text: 'Delete' } },
      { id: 'secondary-sm-leading', find: { text: 'Add item' } },
      { id: 'primary-md-trailing', find: { text: 'Continue' } },
      { id: 'ghost-sm-icon-only', find: { sel: `${btn('button_ghost')}[class*="button_sm"]` } },
      { id: 'secondary-lg', find: { text: 'Large' } },
      { id: 'secondary-sm', find: { text: 'Upload file' } },
      {
        id: 'secondary-sm-loading', find: { text: 'Upload file' }, slow: 20,
        steps: [{ click: true }, { until: "el.getAttribute('aria-busy') === 'true'" }, { wait: 400 }],
        settle: 0, note: 'spinner phase differs by when the picture is taken',
      },
      { id: 'secondary-sm-disabled', find: { text: 'Disabled' } },
      { id: 'primary-md-disabled', find: { text: 'Save changes' }, steps: [{ attr: ['disabled', ''] }], forced: 'disabled attribute' },
      { id: 'ghost-md-disabled', find: { text: 'Ghost' }, steps: [{ attr: ['disabled', ''] }], forced: 'disabled attribute' },
      { id: 'danger-md-disabled', find: { text: 'Delete' }, steps: [{ attr: ['disabled', ''] }], forced: 'disabled attribute' },
      { id: 'primary-md-focus', find: { text: 'Save changes' }, steps: [{ focus: true }] },
      { id: 'primary-md-hover', find: { text: 'Save changes' }, steps: [{ hover: true }, { wait: 300 }] },
      { id: 'secondary-md-hover', find: { text: 'Secondary' }, steps: [{ hover: true }, { wait: 300 }] },
      { id: 'ghost-md-hover', find: { text: 'Ghost' }, steps: [{ hover: true }, { wait: 300 }] },
      { id: 'danger-md-hover', find: { text: 'Delete' }, steps: [{ hover: true }, { wait: 300 }] },
    ],
  },
  'action-button': {
    rules: ['action-button_'],
    cases: [
      { id: 'idle', find: { sel: btn('action-button_button') } },
      {
        id: 'pending', find: { sel: btn('action-button_button') }, slow: 20,
        steps: [{ click: true }, { until: "el.dataset.state === 'pending'" }], note: 'spinner phase differs by when the picture is taken',
      },
      {
        id: 'success', find: { sel: btn('action-button_button') }, slow: 20,
        steps: [{ click: true }, { until: "el.dataset.state === 'success'", timeout: 20000 }, { wait: 500 }],
      },
      { id: 'focus', find: { sel: btn('action-button_button') }, steps: [{ focus: true }] },
    ],
  },
  'copy-button': {
    rules: ['copy-button_'],
    cases: [
      { id: 'outline', find: { sel: btn('copy-button_button') } },
      {
        id: 'outline-copied', find: { sel: btn('copy-button_button') }, slow: 20,
        steps: [{ click: true }, { until: "el.dataset.copyState === 'copied'" }, { wait: 500 }],
      },
      { id: 'plain-icon-only', find: { sel: btn('copy-button_plain') } },
      { id: 'outline-disabled', find: { sel: btn('copy-button_button') }, steps: [{ attr: ['disabled', ''] }], forced: 'disabled attribute' },
      { id: 'outline-focus', find: { sel: btn('copy-button_button') }, steps: [{ focus: true }] },
    ],
  },
  'confirm-morph': {
    rules: ['confirm-morph_'],
    cases: [
      { id: 'idle', find: { sel: 'div[class*="confirm-morph_root"]' } },
      {
        id: 'confirming', find: { sel: 'div[class*="confirm-morph_root"]' },
        steps: [{ click: { sel: btn('confirm-morph_trigger') } }, { until: "el.dataset.face === 'confirming'" }, { wait: 600 }],
      },
      {
        id: 'pending', find: { sel: 'div[class*="confirm-morph_root"]' }, slow: 20,
        steps: [
          { click: { sel: btn('confirm-morph_trigger') } }, { until: "el.dataset.face === 'confirming'" }, { wait: 500 },
          { click: { sel: btn('confirm-morph_confirm') } }, { until: "el.dataset.state === 'pending'" },
        ],
        note: 'spinner phase differs by when the picture is taken',
      },
      {
        id: 'done', find: { sel: 'div[class*="confirm-morph_root"]' }, slow: 20,
        steps: [
          { click: { sel: btn('confirm-morph_trigger') } }, { until: "el.dataset.face === 'confirming'" }, { wait: 500 },
          { click: { sel: btn('confirm-morph_confirm') } }, { until: "el.dataset.state === 'done' || el.dataset.state === 'success'", timeout: 30000 }, { wait: 600 },
        ],
      },
      {
        id: 'counting', find: { sel: 'div[class*="confirm-morph_root"]' },
        steps: [
          { click: { sel: 'button', text: 'Countdown', within: 'body' } }, { wait: 300 },
          { click: { sel: btn('confirm-morph_trigger') } }, { until: "el.dataset.face === 'confirming'" }, { wait: 500 },
          { click: { sel: btn('confirm-morph_confirm') } }, { until: "el.dataset.state === 'counting' || el.dataset.face === 'counting'" }, { wait: 400 },
        ],
        settle: 0, note: 'the ring runs down continuously: its arc depends on when the picture is taken',
      },
      {
        id: 'error', find: { sel: 'div[class*="confirm-morph_root"]' }, slow: 20,
        steps: [
          { click: { sel: 'button', text: 'Fails', within: 'body' } }, { wait: 300 },
          { click: { sel: btn('confirm-morph_trigger') } }, { until: "el.dataset.face === 'confirming'" }, { wait: 500 },
          { click: { sel: btn('confirm-morph_confirm') } }, { until: "el.dataset.state === 'error'", timeout: 30000 }, { wait: 600 },
        ],
      },
    ],
  },
  'hold-to-confirm': {
    rules: ['hold-to-confirm_'],
    // The published preview's button uses an "accent" tone the specification does not have; the specification's tones
    // (danger, the default, and neutral) are set on it with the attribute its styles already read.
    cases: [
      { id: 'rest', find: { sel: btn('hold-to-confirm_button') }, steps: [{ attr: ['data-tone', 'danger'] }], forced: 'data-tone="danger" (the specification\'s default)' },
      {
        id: 'half-held', find: { sel: btn('hold-to-confirm_button') }, steps: [{ attr: ['data-tone', 'danger'] }, { hold: 600 }], settle: 0,
        forced: 'data-tone="danger"', note: 'held 600 ms of 1200 ms with the pointer',
      },
      {
        id: 'confirmed', find: { sel: btn('hold-to-confirm_button') }, slow: 20, forced: 'data-tone="danger"',
        steps: [{ attr: ['data-tone', 'danger'] }, { hold: 1500 }, { release: true }, { until: "el.dataset.state === 'confirmed' || el.dataset.state === 'done'" }, { wait: 600 }],
      },
      { id: 'neutral', find: { sel: btn('hold-to-confirm_button') }, steps: [{ attr: ['data-tone', 'neutral'] }], forced: 'data-tone="neutral"' },
      { id: 'focus', find: { sel: btn('hold-to-confirm_button') }, steps: [{ attr: ['data-tone', 'danger'] }, { focus: true }], forced: 'data-tone="danger"' },
      {
        id: 'disabled', find: { sel: btn('hold-to-confirm_button') }, steps: [{ attr: ['data-tone', 'danger'] }, { attr: ['disabled', ''] }],
        forced: 'data-tone="danger", disabled attribute',
      },
    ],
  },
};

export { FIT };
