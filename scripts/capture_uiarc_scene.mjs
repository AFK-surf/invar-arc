#!/usr/bin/env node
// Capture what a wave's whole-preview audit reads from the live https://uiarc.dev/components/<slug> preview. Plain
// Node 22+ and a local Chrome over the DevTools protocol (scripts/cdp_lib.mjs); no npm packages.
//
//   node scripts/capture_uiarc_scene.mjs <slug> [<slug> ...]
//   node scripts/capture_uiarc_scene.mjs --preview --slugs input,textarea [--theme light|dark|both] [--accent neutral]
//        [--out <dir>] [--force]
//
// Scene (the default): where the demo card, its words, segmented switches and switches sit (relative to the preview),
// where the chart's figure is, and the demo's data as the chart's screen reader table and labels publish it. Writes
// $HOME/.cache/invar-arc-ref/<slug>/scene.json; `python3 scripts/parity_px.py frames --wave w4b` turns them into
// packages/arc_shots/src/w4b_px.pion.
//
// Preview (`--preview`): for each slug and theme, preview.png (the preview box at 2x, as shown at rest), the
// component's own CSS rules (rules.css, for reading only) and the computed geometry of everything the preview draws
// (preview.json), compared by `python3 scripts/parity_px.py --wave w3a`. Output:
// $HOME/.cache/invar-arc-ref/<slug>/<theme>-<accent>/ (or `--out`/<slug>/<theme>-<accent>/); a capture already on disk
// is reused unless --force.

import { mkdirSync, existsSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { launch } from './cdp_lib.mjs';

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const argv = process.argv.slice(2);
const preview = argv.includes('--preview');
const a = { theme: 'both', accent: 'neutral', force: false, slugs: [] };
if (preview) {
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    if (k === '--preview') continue;
    else if (k === '--slugs') a.slugs = argv[++i].split(',').filter(Boolean);
    else if (k === '--theme') a.theme = argv[++i];
    else if (k === '--accent') a.accent = argv[++i];
    else if (k === '--out') a.out = argv[++i];
    else if (k === '--force') a.force = true;
    else throw new Error(`unknown argument ${k}`);
  }
} else {
  a.slugs = argv;
}
if (!a.slugs.length) {
  process.stderr.write('usage: capture_uiarc_scene.mjs <slug> [<slug> ...]\n' +
    '       capture_uiarc_scene.mjs --preview --slugs a,b [--theme both] [--accent neutral] [--out dir] [--force]\n');
  process.exit(2);
}

const DUMP = `(() => {
  const root = document.querySelector('#preview-canvas');
  const rb = root.getBoundingClientRect();
  const px = (s) => parseFloat(s) || 0;
  const out = [];
  const walk = (n, depth) => {
    for (const c of n.children) {
      const cs = getComputedStyle(c);
      if (cs.display === 'none' || cs.visibility === 'hidden') continue;
      const b = c.getBoundingClientRect();
      if (b.width < 1 || b.height < 1) { walk(c, depth + 1); continue; }
      const own = [...c.childNodes].filter((t) => t.nodeType === 3).map((t) => t.textContent.trim()).join(' ').trim();
      out.push({ d: depth, tag: c.tagName.toLowerCase(), cls: String(c.getAttribute('class') || '').slice(0, 80),
        role: c.getAttribute('role') || undefined, text: own || undefined, ph: c.getAttribute('placeholder') || undefined,
        box: [b.x - rb.x, b.y - rb.y, b.width, b.height].map((v) => +v.toFixed(2)),
        font: own || c.tagName === 'INPUT' || c.tagName === 'TEXTAREA' ? [px(cs.fontSize), cs.fontWeight, cs.letterSpacing, cs.lineHeight, cs.color] : undefined,
        bg: cs.backgroundColor !== 'rgba(0, 0, 0, 0)' ? cs.backgroundColor : undefined,
        border: px(cs.borderTopWidth) > 0 ? [px(cs.borderTopWidth), cs.borderTopColor] : undefined,
        radius: cs.borderTopLeftRadius !== '0px' ? cs.borderTopLeftRadius : undefined,
        pad: cs.paddingTop + ' ' + cs.paddingRight + ' ' + cs.paddingBottom + ' ' + cs.paddingLeft,
        shadow: cs.boxShadow !== 'none' ? cs.boxShadow : undefined,
        opacity: cs.opacity !== '1' ? cs.opacity : undefined,
        stroke: c.tagName === 'svg' ? (c.querySelector('path,circle,rect,line,polyline') ? getComputedStyle(c.querySelector('path,circle,rect,line,polyline')).strokeWidth : undefined) : undefined });
      if (c.tagName !== 'svg') walk(c, depth + 1);
    }
  };
  walk(root, 0);
  return { box: [rb.width, rb.height], parts: out };
})()`;

const themes = a.theme === 'both' ? ['light', 'dark'] : [a.theme];

async function captureScenes(page, slugs) {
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
}

async function capturePreviews(page) {
  for (const slug of a.slugs) {
    for (const theme of themes) {
      const dir = a.out ? join(a.out, slug, `${theme}-${a.accent}`) : join(homedir(), '.cache', 'invar-arc-ref', slug, `${theme}-${a.accent}`);
      if (!a.force && existsSync(join(dir, 'preview.json'))) { process.stderr.write(`${slug} ${theme}: cached\n`); continue; }
      mkdirSync(dir, { recursive: true });
      await page.send('Page.addScriptToEvaluateOnNewDocument', { source: `try { localStorage.setItem('arc-accent', ${JSON.stringify(a.accent)}); localStorage.setItem('arc-theme', ${JSON.stringify(theme)}); } catch {}` });
      await page.goto(`https://uiarc.dev/components/${slug}?embed&theme=${theme}`);
      await page.eval('document.fonts.ready.then(() => true)');
      await page.eval(`new Promise((r) => { const t0 = performance.now(); const tick = () => document.querySelector('[data-fit-layer] *') || performance.now() - t0 > 8000 ? r(true) : requestAnimationFrame(tick); tick(); })`);
      await sleep(1500);
      const pv = await page.eval(`(() => { const e = document.querySelector('#preview-canvas'); if (!e) return null; e.scrollIntoView({ block: 'center' }); const b = e.getBoundingClientRect(); return [b.x, b.y, b.width, b.height]; })()`);
      if (!pv) { process.stderr.write(`${slug} ${theme}: no preview\n`); continue; }
      await sleep(200);
      writeFileSync(join(dir, 'preview.png'), await page.shot({ x: pv[0], y: pv[1], width: pv[2], height: pv[3] }));
      writeFileSync(join(dir, 'preview.json'), JSON.stringify(await page.eval(DUMP), null, 1));
      const css = await page.eval(`(() => { const out = []; for (const sh of document.styleSheets) { let rules; try { rules = sh.cssRules; } catch { continue; } for (const r of rules) { const t = r.cssText; if (t.includes(${JSON.stringify('.' + slug + '_')})) out.push(t); } } return out.join('\\n'); })()`);
      writeFileSync(join(dir, 'rules.css'), css);
      process.stderr.write(`${slug} ${theme}: ${pv[2]}x${pv[3]}\n`);
    }
  }
}

const page = await launch({ width: 1280, height: 900, scale: 2 });
try {
  if (preview) await capturePreviews(page);
  else await captureScenes(page, a.slugs);
} finally {
  await page.close();
}
