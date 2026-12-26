// The parity cases of each Arc component: which control of the live uiarc.dev preview to look at, and how to bring
// it into the state (clicks, holds, keyboard focus, or an attribute the published CSS already styles, marked
// `forced`). `slow` stretches the demo's own timers so a short state holds still; `box` measures a part of the
// control instead of its root. Class names are matched by their stable prefix (`[class*="button_primary"]`).
//
// Every case id here has a twin cell in packages/arc_shots (the parity sheet) drawn with the same label, icon,
// variant, size and state.

const FIT = '[data-fit-layer]';

// The rich text editor's demo word picked through the page's own selection.
const RTE_PICK = "const b = document.querySelector('[contenteditable] strong'); const e = b.closest('[contenteditable]'); e.focus(); const r = document.createRange(); r.selectNodeContents(b); const s = getSelection(); s.removeAllRanges(); s.addRange(r); document.dispatchEvent(new Event('selectionchange'))";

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
  'rich-text-editor': {
    // The whole preview in each state (take it with --cell 627.5x786.5): at rest, "Thursday" picked (the floating
    // toolbar over it), its link face, and the slash menu on a new line after the quote. The picks and the caret are
    // set through the page's own selection (forced: no pointer path is replayed).
    rules: ['rich-text-editor_'],
    cases: [
      { id: 'rest', find: { within: 'body', sel: '#preview-canvas' } },
      {
        // Under a scripted selection the preview places its toolbar but leaves it hidden (it shows for a person's
        // pick): shown where it was placed.
        id: 'toolbar', find: { within: 'body', sel: '#preview-canvas' }, forced: 'selection set by script, toolbar shown in place',
        steps: [{ eval: RTE_PICK }, { wait: 900 }, { eval: "document.querySelector('[role=toolbar]').style.visibility = 'visible'" }, { wait: 300 }],
      },
      {
        id: 'link', find: { within: 'body', sel: '#preview-canvas' }, forced: 'selection set by script',
        steps: [{ eval: RTE_PICK }, { wait: 700 }, { eval: "document.querySelector('[role=toolbar] button[aria-label=Link]').click()" }, { wait: 900 }],
      },
      {
        id: 'slash', find: { within: 'body', sel: '#preview-canvas' }, forced: 'caret set by script',
        steps: [
          { eval: "const q = document.querySelector('[contenteditable] blockquote'); const r = document.createRange(); r.selectNodeContents(q); r.collapse(false); q.closest('[contenteditable]').focus(); const s = getSelection(); s.removeAllRanges(); s.addRange(r)" },
          { wait: 200 }, { key: ['Enter', 'Enter', 13, '\r'] }, { wait: 200 }, { key: ['Enter', 'Enter', 13, '\r'] }, { wait: 300 },
          { insert: '/' }, { wait: 900 },
        ],
      },
    ],
  },
  // Wave 3B (pickers): the whole live preview of each (preview.png) is the reference; the audit frames are
  // packages/arc_shots/src/w3b_px.pion (ARC_SHOTS_SET=w3b-px).
  'checkbox': { rules: ['checkbox_'], cases: [] },
  'radio-group': { rules: ['radio-group_'], cases: [] },
  'switch': { rules: ['switch_'], cases: [] },
  'segmented-control': { rules: ['segmented-control_'], cases: [] },
  'rating': { rules: ['rating_'], cases: [] },
  'toggle-group': { rules: ['toggle-group_'], cases: [] },
  'slider': { rules: ['slider_'], cases: [] },
  'elastic-slider': { rules: ['elastic-slider_'], cases: [] },
  'range-histogram-slider': { rules: ['range-histogram-slider_'], cases: [] },
  'ruler-slider': { rules: ['ruler-slider_'], cases: [] },
  'window-range': { rules: ['window-range_'], cases: [] },
  'lens-range': { rules: ['lens-range_'], cases: [] },
  'calendar': { rules: ['calendar_'], cases: [] },
  'date-picker': { rules: ['date-picker_'], cases: [] },
  'date-range-picker': { rules: ['date-range-picker_'], cases: [] },
  'time-picker': { rules: ['time-picker_'], cases: [] },
  'color-picker': { rules: ['color-picker_'], cases: [] },
  'emoji-picker': { rules: ['emoji-picker_'], cases: [] },
  'signature-pad': { rules: ['signature-pad_'], cases: [] },
  'file-dropzone': { rules: ['file-dropzone_'], cases: [] },
  'avatar-upload': { rules: ['avatar-upload_'], cases: [] },
  // Wave 4B charts: each compared as its whole live preview (preview.png) against the same scene drawn by Invar Arc
  // at the same size, so no per-control cases; the preview, the served rules and the chart's own geometry are kept.
  'line-chart': { rules: ['line-chart_'], cases: [] },
  'bar-chart': { rules: ['bar-chart_'], cases: [] },
  'donut-chart': { rules: ['donut-chart_'], cases: [] },
  'streamgraph': { rules: ['streamgraph_'], cases: [] },
  'brush-chart': { rules: ['brush-chart_'], cases: [] },
  'waffle-chart': { rules: ['waffle-chart_'], cases: [] },
  'slope-chart': { rules: ['slope-chart_'], cases: [] },
  'sparkline': { rules: ['sparkline_'], cases: [] },
  'gauge': { rules: ['gauge_'], cases: [] },
  'activity-heatmap': { rules: ['activity-heatmap_'], cases: [] },
  'ridgeline': { rules: ['ridgeline_'], cases: [] },
  'treemap': { rules: ['treemap_'], cases: [] },
  'split-bar': { rules: ['split-bar_'], cases: [] },
  'beeswarm': { rules: ['beeswarm_'], cases: [] },
  'sunburst': { rules: ['sunburst_'], cases: [] },
  'sankey-flow': { rules: ['sankey-flow_'], cases: [] },
  'funnel-chart': { rules: ['funnel-chart_'], cases: [] },
  'radar-chart': { rules: ['radar-chart_'], cases: [] },
  'realtime-stream': { rules: ['realtime-stream_'], cases: [] },
  'race-bar-chart': { rules: ['race-bar-chart_'], cases: [] },

  // Wave 6A (AI): each preview whole at rest (take it with --cell 628x520), compared with the twin frame of
  // packages/arc_shots (ARC_SHOTS_SET=w6a-px).
  'agent-status': { rules: ['agent-status_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  'tool-call': { rules: ['tool-call_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  'agent-plan': { rules: ['agent-plan_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  'agent-timeline': { rules: ['agent-timeline_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 30000 }] }] },
  'context-window': { rules: ['context-window_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  'source-cards': { rules: ['source-cards_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  'model-card': { rules: ['model-card_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  'ai-workflow': { rules: ['ai-workflow_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  'code-suggestion': { rules: ['code-suggestion_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  'image-generation': { rules: ['image-generation_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  'dictation-button': { rules: ['dictation-button_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  'pii-redaction': { rules: ['pii-redaction_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  'response-feedback': { rules: ['response-feedback_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  'llm-cost-calculator': { rules: ['llm-cost-calculator_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  'provider-keys': { rules: ['provider-keys_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  'generation-stats': { rules: ['generation-stats_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  'ai-translate': { rules: ['ai-translate_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  'connector-setup': { rules: ['connector-setup_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1000 }] }] },
  'enrich-column': { rules: ['enrich-column_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  'ticket-router': { rules: ['ticket-router_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  'ask-your-data': { rules: ['ask-your-data_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 9000 }] }] },
  'agent-cursor': { rules: ['agent-cursor_'], cases: [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1800 }] }] },
  // Wave 7C-3 (microphone): the whole live preview in each state (a session live, a take recording, a take in
  // review); headless Chrome has no microphone, so the live preview runs its simulated level, as a refused one does.
  // The audit frames are packages/arc_shots/src/w7c3.pion (ARC_SHOTS_SET=w7c3-px). Capture with --cell 640x560.
  'voice-orb': {
    rules: ['voice-orb_'],
    cases: [
      { id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1200 }] },
      { id: 'live', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ click: { sel: 'button[class*="voice-orb_start"]' } }, { wait: 2600 }] },
    ],
  },
  'voice-recorder': {
    rules: ['voice-recorder_'],
    cases: [
      { id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1200 }] },
      { id: 'recording', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ click: { sel: 'button[class*="voice-recorder_mic"]' } }, { wait: 2400 }] },
      {
        id: 'review', find: { within: 'body', sel: '#preview-canvas' },
        steps: [{ click: { sel: 'button[class*="voice-recorder_mic"]' } }, { wait: 3200 }, { click: { sel: 'button[class*="voice-recorder_stop"]' } }, { wait: 1200 }],
      },
    ],
  },
  // Wave 7C-1 (3D perspective showcase): the whole live preview of each (preview.png) is the reference; the audit
  // frames are packages/arc_shots/src/w7c1.pion (ARC_SHOTS_SET=w7c1-px).
  'holo-card': { rules: ['holo-card_'], cases: [] },
  'cover-flow': { rules: ['cover-flow_'], cases: [] },
  // Wave 7B (effects): the whole live preview of each (preview.png) is the reference; the audit frames are
  // packages/arc_shots/src/w7b.pion (ARC_SHOTS_SET=w7b-px).
  'celebrate-button': { rules: ['celebrate-button_'], cases: [] },
  'slide-to-confirm': { rules: ['slide-to-confirm_'], cases: [] },
  'dot-matrix-loader': { rules: ['dot-matrix-loader_'], cases: [] },
  'ticket-tear': { rules: ['ticket-tear_'], cases: [] },
  'orbit-logos': { rules: ['orbit-logos_'], cases: [] },
  'prize-wheel': { rules: ['prize-wheel_'], cases: [] },
  'image-trail': { rules: ['image-trail_'], cases: [] },
  'cursor-trail-draw': { rules: ['cursor-trail-draw_'], cases: [] },
  // Wave 7C-2 (GPU shaders): the whole live preview of each (preview.png) is the reference; the audit frames are
  // packages/arc_shots/src/w7c2.pion (ARC_SHOTS_SET=w7c2-px).
  'spoiler-dust': { rules: ['spoiler-dust_'], cases: [] },
  // Wave 6B (AI extras): the whole live preview of each (preview.png) is the reference; the audit frames are
  // packages/arc_shots/src/w6b_px.pion (ARC_SHOTS_SET=w6b-px).
  'provider-status': { rules: ['provider-status_'], cases: [] },
  'training-run': { rules: ['training-run_'], cases: [] },
  'ai-command': { rules: ['ai-command_'], cases: [] },
  'ai-mascot': { rules: ['ai-mascot_'], cases: [] },
  'upgrade-prompt': { rules: ['upgrade-prompt_'], cases: [] },
  'referral-card': { rules: ['referral-card_'], cases: [] },
  'trial-banner': { rules: ['trial-banner_'], cases: [] },
  'team-switcher': { rules: ['team-switcher_'], cases: [] },
  'live-visitors': { rules: ['live-visitors_'], cases: [] },
  'social-proof-toast': { rules: ['social-proof-toast_'], cases: [] },
  'install-snippet': { rules: ['install-snippet_'], cases: [] },
  'data-flow': { rules: ['data-flow_'], cases: [] },
  'dns-resolution': { rules: ['dns-resolution_'], cases: [] },
  'branch-graph': { rules: ['branch-graph_'], cases: [] },
  'prompt-cache': { rules: ['prompt-cache_'], cases: [] },
  // Wave 7A surfaces: each compared as its whole live preview (preview.png) against the same demo drawn by Invar Arc
  // in a frame of the preview's size, so no per-control cases; the preview and the served rules are kept.
  'share-sheet': { rules: ['share-sheet_'], cases: [] },
  'action-morph': { rules: ['action-morph_'], cases: [] },
  'liquid-tab-bar': { rules: ['liquid-tab-bar_'], cases: [] },
  'orbit-menu': { rules: ['orbit-menu_'], cases: [] },
  'gooey-menu': { rules: ['gooey-menu_'], cases: [] },
  'sheet-stack': { rules: ['sheet-stack_'], cases: [] },
  'wallet-stack': { rules: ['wallet-stack_'], cases: [] },
  'control-center': { rules: ['control-center_'], cases: [] },
  'card-to-article': { rules: ['card-to-article_'], cases: [] },
  'link-unfurl': { rules: ['link-unfurl_'], cases: [] },
  'product-gallery': { rules: ['product-gallery_'], cases: [] },
  'infinite-moodboard': { rules: ['infinite-moodboard_'], cases: [] },
  'now-playing': { rules: ['now-playing_'], cases: [] },
  'booking-pill': { rules: ['booking-pill_'], cases: [] },
  'activity-rings': { rules: ['activity-rings_'], cases: [] },
  'time-dial': { rules: ['time-dial_'], cases: [] },
  'date-reel': { rules: ['date-reel_'], cases: [] },
  'keycap-keyboard': { rules: ['keycap-keyboard_'], cases: [] },
  'code-magic-move': { rules: ['code-magic-move_'], cases: [] },
  'typewriter-terminal': { rules: ['typewriter-terminal_'], cases: [] },
  'stretch-refresh': { rules: ['stretch-refresh_'], cases: [] },
  'feedback-morph': { rules: ['feedback-morph_'], cases: [] },
  'morph-loader': { rules: ['morph-loader_'], cases: [] },
  'skeleton-morph': { rules: ['skeleton-morph_'], cases: [] },
  // Arc v2 additions (PR #38): status-dot, glass-magnifier, agent-console (whole previews, ARC_SHOTS_SET=v2-new3-px).
  'status-dot': {
    rules: ['status-dot_'],
    cases: [
      { id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 800 }] },
      { id: 'away_settled', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ click: { sel: 'button', text: 'Away', within: 'body' } }, { wait: 600 }] },
      { id: 'busy_settled', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ click: { sel: 'button', text: 'Busy', within: 'body' } }, { wait: 600 }] },
      { id: 'offline_settled', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ click: { sel: 'button', text: 'Offline', within: 'body' } }, { wait: 600 }] },
    ],
  },
  'glass-magnifier': {
    rules: ['glass-magnifier_'],
    cases: [
      { id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 800 }] },
      { id: 'hover_settled', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ hover: { sel: '[role="group"]' } }, { wait: 500 }] },
    ],
  },
  'agent-console': {
    rules: ['agent-console_'],
    cases: [
      { id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1400 }] },
      { id: 'stopped', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ click: { sel: 'button', text: 'Stop', within: 'body' } }, { wait: 600 }] },
      { id: 'expanded', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1400 }, { click: { sel: 'button', text: 'List refunds', within: 'body' } }, { wait: 600 }] },
    ],
  },
  // Arc v2 Wave 13 additions: plan-matrix, model-race (exact stage widths, whole card crops, ARC_SHOTS_PARITY=1).
  'plan-matrix': {
    rules: ['plan-matrix_'],
    cases: [
      {
        id: 'rest',
        find: { within: '[data-fit-layer]', sel: 'section' },
        stageWidth: 654,
        cropCard: true,
        steps: [{ wait: 600 }],
      },
      {
        id: 'diff',
        find: { within: '[data-fit-layer]', sel: 'section' },
        stageWidth: 654,
        cropCard: true,
        steps: [
          { wait: 400 },
          { eval: `const sw = document.querySelector('[data-fit-layer] section [role="switch"]'); if (!sw) throw new Error('missing switch'); sw.click();` },
          { wait: 850 },
        ],
        expect: `el.querySelector('[role="switch"]')?.getAttribute('aria-checked') === 'true'`,
      },
      {
        id: 'mid',
        find: { within: '[data-fit-layer]', sel: 'section' },
        stageWidth: 506,
        cropCard: true,
        steps: [{ wait: 600 }],
        expect: `!!el.querySelector('[role="tablist"]')`,
      },
      {
        id: 'narrow',
        find: { within: '[data-fit-layer]', sel: 'section' },
        stageWidth: 342,
        cropCard: true,
        steps: [{ wait: 600 }],
        expect: `!!el.querySelector('[role="tablist"]')`,
      },
    ],
  },
  'model-race': {
    rules: ['model-race_'],
    cases: [
      {
        id: 'rest',
        find: { within: '[data-fit-layer]', sel: 'section' },
        stageWidth: 522,
        cropCard: true,
        steps: [
          { until: "[...el.querySelectorAll('article button')].filter(b => /^Keep/i.test(b.innerText.trim())).length >= 3 && [...el.querySelectorAll('article button')].filter(b => /^Keep/i.test(b.innerText.trim())).every(b => !b.disabled)", timeout: 12000 },
          { wait: 450 },
        ],
        expect: `[...el.querySelectorAll('article button')].filter(b => /^Keep/i.test(b.innerText.trim())).length >= 3 && [...el.querySelectorAll('article button')].filter(b => /^Keep/i.test(b.innerText.trim())).every(b => !b.disabled)`,
      },
      {
        id: 'keep',
        find: { within: '[data-fit-layer]', sel: 'section' },
        stageWidth: 522,
        cropCard: true,
        steps: [
          { until: "[...el.querySelectorAll('article button')].filter(b => /^Keep/i.test(b.innerText.trim())).length >= 3 && [...el.querySelectorAll('article button')].filter(b => /^Keep/i.test(b.innerText.trim())).every(b => !b.disabled)", timeout: 12000 },
          { wait: 400 },
          { eval: `const b = [...document.querySelectorAll('[data-fit-layer] section article button')].find(x => /^Keep/i.test(x.innerText.trim()) && !x.disabled); if (!b) throw new Error('Keep button missing or disabled'); b.click();` },
          { until: "[...el.querySelectorAll('article button')].some(b => /^Kept/i.test(b.innerText.trim()) && b.getAttribute('aria-pressed') === 'true')", timeout: 5000 },
          { wait: 800 },
        ],
        expect: `[...el.querySelectorAll('article button')].some(b => b.getAttribute('aria-pressed') === 'true' && /^Kept/i.test(b.innerText.trim()))`,
      },
      {
        id: 'blind',
        find: { within: '[data-fit-layer]', sel: 'section' },
        stageWidth: 522,
        cropCard: true,
        steps: [
          { until: "[...el.querySelectorAll('article button')].filter(b => /^Keep/i.test(b.innerText.trim())).length >= 3 && [...el.querySelectorAll('article button')].filter(b => /^Keep/i.test(b.innerText.trim())).every(b => !b.disabled)", timeout: 12000 },
          { wait: 450 },
          { eval: `const b = document.querySelector('[data-fit-layer] section button[aria-label="Blind"]'); if (!b) throw new Error('missing Blind button'); b.click();` },
          { wait: 600 },
        ],
        expect: `el.querySelector('button[aria-label="Blind"]')?.getAttribute('aria-pressed') === 'true'`,
      },
      {
        id: 'narrow',
        find: { within: '[data-fit-layer]', sel: 'section' },
        stageWidth: 342,
        cropCard: true,
        steps: [
          { until: "[...el.querySelectorAll('article button')].filter(b => /^Keep/i.test(b.innerText.trim())).length >= 3 && [...el.querySelectorAll('article button')].filter(b => /^Keep/i.test(b.innerText.trim())).every(b => !b.disabled)", timeout: 12000 },
          { wait: 450 },
        ],
        expect: `(() => { const a = [...el.querySelectorAll('article')]; const ks = [...el.querySelectorAll('article button')].filter(b => /^Keep/i.test(b.innerText.trim())); return a.length >= 2 && a[1].getBoundingClientRect().top > a[0].getBoundingClientRect().bottom - 2 && ks.length >= 3 && ks.every(b => !b.disabled); })()`,
      },
    ],
  },
  // Wave 3 (Arc v2 blocks and screens, ARC_SHOTS_SET=v2-blocks / v2-blocks-1..4). Whole-preview
  // rest, act1_mid (~140-150ms post-tap), and act1_settled (~500-600ms post-tap) captures.
  ...Object.fromEntries([
    ['account-health', '30d'],
    ['activity-feed', 'Mark all read'],
    ['activity-terrain', 'Sessions'],
    ['agent-approvals', 'Rules  2'],
    ['agent-orchestrator', 'Run again'],
    ['agent-routines', '+ New routine'],
    ['agent-run', '2 earlier steps'],
    ['agent-tasks', 'arc-ui/web'],
    ['ai-answer', 'Share'],
    ['ai-chat', 'Add region to orders'],
    ['ai-composer', '+'],
    ['ai-feature-launch', 'Pause tour'],
    ['ai-inline-edit', 'Suggest'],
    ['ai-insight-card', 'Hide'],
    ['ai-search-bar', 'Clear search'],
    ['ai-side-panel', 'Collapse assistant'],
    ['api-keys', 'Create key'],
    ['billing-overview', 'Upgrade'],
    ['budget-variance', 'Quarter'],
    ['call-insights', ''],
    ['cancel-flow', 'Too expensive'],
    ['checkout-live', 'Apple Pay'],
    ['checkout-summary', 'Apply'],
    ['choropleth-explorer', 'United States'],
    ['code-review', 'Approve'],
    ['cohort-retention', 'All'],
    ['command-palette', 'Open command palette'],
    ['comparison-table', 'Only differences'],
    ['connected-scatter', 'Organic'],
    ['contact-section', 'Form'],
    ['crm-contacts', 'Toggle sidebar'],
    ['cta-section', 'Centered'],
    ['customer-galaxy', 'All'],
    ['delivery-tracker', 'Next update'],
    ['docs-sidebar', 'Collapse sidebar'],
    ['docs-site', 'Toggle sidebar'],
    ['document-extract', 'JSON'],
    ['domain-verify', ''],
    ['empty-states', 'No results'],
    ['env-variables', 'Import .env'],
    ['eval-suite', 'Run'],
    ['exploded-view', 'Surface'],
    ['faq-section', 'Accordion'],
    ['feature-voting', 'Suggest a feature'],
    ['feedback-board', 'New request'],
    ['gantt-timeline', 'Toggle sidebar'],
    ['glass-split-signin', 'Google'],
    ['goal-tracker', 'Previous quarter, Q3 2026'],
    ['help-center', 'Toggle sidebar'],
    ['horizon-chart', 'Name'],
    ['import-wizard', 'Load sample CSV'],
    ['inbox-sidebar', 'Compose'],
    ['inbox-triage', 'Toggle sidebar'],
    ['invite-people', 'Sample list'],
    ['invoice-studio', 'Toggle sidebar'],
    ['journey-flow', 'All users'],
    ['kanban-board', 'Toggle sidebar'],
    ['knowledge-base', 'Retrieval settings'],
    ['kpi-drilldown', '90 days'],
    ['layout-morph', 'Masonry'],
    ['lead-scoring', 'Newest'],
    ['line-replay', 'Replay'],
    ['login-centered', 'Sign up'],
    ['login-split', 'Sign up'],
    ['logo-field', 'Figma: read case study'],
    ['logo-marquee', 'Pause'],
    ['magic-link', 'Google'],
    ['manifesto-scroll', ''],
    ['market-terminal', 'Expand sidebar'],
    ['mcp-servers', 'Add server'],
    ['metric-explorer', 'Active accounts'],
    ['metrics-dashboard', 'Toggle sidebar'],
    ['model-arena', 'Leaderboard'],
    ['model-picker', 'Model: Claude Opus 5.5, Medium effort'],
    ['month-calendar', 'Toggle sidebar'],
    ['mrr-waterfall', 'Jul'],
    ['multi-step-form', 'Continue'],
    ['notification-center', 'Notifications, 3 unread'],
    ['notification-preferences', 'Project overrides'],
    ['offices-map', 'New York'],
    ['onboarding-illustration', 'Skip'],
    ['onboarding-survey', 'Skip'],
    ['onboarding-tour', 'Notifications, 3 unread'],
    ['otp-input', ''],
    ['page-header', 'Issues'],
    ['pivot-builder', 'Swap'],
    ['plan-comparison', 'Yearly'],
    ['pricing-calculator', 'Decrease seats'],
    ['product-listing', 'Toggle sidebar'],
    ['profile-page', 'Share'],
    ['project-board', 'Toggle sidebar'],
    ['prompt-studio', 'Run'],
    ['release-readiness', 'Product brief approved'],
    ['revenue-explorer', '3M'],
    ['revenue-globe', 'Replay today'],
    ['roles-permissions', 'Duplicate role'],
    ['seat-manager', 'Remove one seat'],
    ['seat-map', 'Premium $148, 15 left'],
    ['security-settings', 'Enable'],
    ['selection-toolbar', 'Select Atlas redesign'],
    ['semantic-zoom', 'Take the tour'],
    ['settings-command', 'Search settings'],
    ['sidebar-rail', 'Home'],
    ['signup-form', 'Google'],
    ['site-footer', 'Columns'],
    ['small-multiples', 'Latest'],
    ['smart-scheduler', 'Find times'],
    ['spend-alert', 'Hard stop at 100%'],
    ['stats-band', ''],
    ['support-conversation', 'Toggle sidebar'],
    ['support-widget', 'Close help'],
    ['team-directory', 'Toggle sidebar'],
    ['team-members', 'Role'],
    ['team-showcase', 'Gallery'],
    ['testimonial-stage', 'Emma Collins'],
    ['turntable-viewer', 'Frosted'],
    ['two-factor-setup', 'Copy key'],
    ['uptime-status', 'API'],
    ['usage-billing', 'Upgrade to Scale'],
    ['usage-forecast', 'API calls'],
    ['wallet-card', 'Switch wallet, Main wallet'],
    ['webhook-tester', 'Reveal signing secret'],
    ['webhooks', 'Add endpoint'],
    ['week-calendar', 'Northwind'],
    ['workspace-sidebar', 'Northwind Business · 24 members'],
  ].map(([slug, label]) => [
    slug,
    {
      rules: [`${slug}_`],
      cases: label
        ? [
            { id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1000 }] },
            { id: 'act1_mid', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1000 }, { click: { sel: 'button', text: label, within: 'body' } }, { wait: 140 }] },
            { id: 'act1_settled', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1000 }, { click: { sel: 'button', text: label, within: 'body' } }, { wait: 500 }] },
          ]
        : [{ id: 'rest', find: { within: 'body', sel: '#preview-canvas' }, steps: [{ wait: 1000 }] }],
    },
  ])),
};

export { FIT };
