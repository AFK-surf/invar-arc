#!/usr/bin/env node
// Capture a chart preview's scene from https://uiarc.dev/components/<slug> for the Wave 4B pixel frames: where the demo
// card, its words, segmented switches and switches sit (relative to the preview), where the chart's figure is, and the
// demo's data as the chart's screen reader table and labels publish it. Plain Node 22+ and a local Chrome over the
// DevTools protocol (scripts/cdp_lib.mjs); no npm packages.
//
//   node scripts/capture_uiarc_scene.mjs <slug> [<slug> ...]
//
// Writes $HOME/.cache/invar-arc-ref/<slug>/scene.json; scripts/gen_w4b_px.py turns them into
// packages/arc_shots/src/w4b_px.pion.

import { mkdirSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { launch } from './cdp_lib.mjs';

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const slugs = process.argv.slice(2);
if (!slugs.length) {
  process.stderr.write('usage: node scripts/capture_uiarc_scene.mjs <slug> [<slug> ...]\n');
  process.exit(2);
}
const page = await launch({ width: 1280, height: 900, scale: 2 });
try {
  for (const slug of slugs) {
    await page.goto(`https://uiarc.dev/components/${slug}?embed&theme=light`);
    await sleep(2500);
    const data = await page.eval(`(() => {
    const root = document.querySelector('#preview-canvas') || document.body;
    const tables = [...root.querySelectorAll('table')].map(t => [...t.querySelectorAll('tr')].map(r => [...r.querySelectorAll('th,td')].map(c => c.textContent.trim())));
    const texts = [...root.querySelectorAll('*')].filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())).map(e => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return { t: e.childNodes.length && [...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent.trim()).join(' '), x: +r.x.toFixed(1), y: +r.y.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1), fs: cs.fontSize, fw: cs.fontWeight, c: cs.color, vis: r.width > 1 && cs.visibility !== 'hidden' && cs.opacity !== '0' }; }).filter(x => x.vis);
    const pv = root.getBoundingClientRect();
    const labels = [...root.querySelectorAll('[aria-label]')].map(e => [e.tagName, e.getAttribute('role'), e.getAttribute('aria-label')]);
    return { preview: [pv.x, pv.y, pv.width, pv.height], tables, texts, labels };
  })()`);
    const layout = await page.eval(`(() => {
    const pv = document.querySelector('#preview-canvas');
    pv.scrollIntoView({ block: 'center' });
    const P = pv.getBoundingClientRect();
    const rel = (e) => { const r = e.getBoundingClientRect(); return [+(r.x - P.x).toFixed(1), +(r.y - P.y).toFixed(1), +r.width.toFixed(1), +r.height.toFixed(1)]; };
    const card = pv.querySelector('section') || pv.querySelector('[class*="_card__"]');
    const fig = pv.querySelector('figure');
    const vis = (e) => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 1 && cs.visibility !== 'hidden' && +cs.opacity > 0.01 && !e.closest('[class*="srOnly"]'); };
    const texts = [...(card || pv).querySelectorAll('*')].filter(e => !(fig && fig.contains(e)) && vis(e) && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())).map(e => { const cs = getComputedStyle(e); return { t: [...e.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join(' '), r: rel(e), fs: parseFloat(cs.fontSize), fw: +cs.fontWeight, c: cs.color }; });
    const groups = [...(card || pv).querySelectorAll('[role="radiogroup"],[role="tablist"],[class*="segment"],[class*="Segment"]')].filter(e => !(fig && fig.contains(e)) && vis(e)).map(g => ({ r: rel(g), items: [...g.querySelectorAll('button,[role="radio"],[role="tab"]')].map(b => ({ t: (b.innerText||'').trim(), r: rel(b), on: b.getAttribute('aria-checked') === 'true' || b.getAttribute('aria-selected') === 'true' || b.getAttribute('aria-pressed') === 'true' || b.dataset.state === 'active' || b.hasAttribute('data-active') })) }));
    const switches = [...(card || pv).querySelectorAll('[role="switch"]')].filter(e => !(fig && fig.contains(e))).map(s => ({ r: rel(s), on: s.getAttribute('aria-checked') === 'true' }));
    const cardStyle = card ? (() => { const cs = getComputedStyle(card); return { radius: cs.borderTopLeftRadius, pad: cs.paddingTop, gap: cs.rowGap }; })() : null;
    return { preview: [P.width, P.height], card: card ? rel(card) : null, cardStyle, figure: fig ? rel(fig) : null, texts, groups, switches };
  })()`);
    const dir = join(homedir(), '.cache', 'invar-arc-ref', slug);
    mkdirSync(dir, { recursive: true });
    writeFileSync(join(dir, 'scene.json'), JSON.stringify({ slug, data, layout }, null, 1));
    process.stderr.write(`${slug}: ${data.tables.map((x) => x.length)} table rows, figure ${JSON.stringify(layout.figure)}\n`);
  }
} finally {
  await page.close();
}
