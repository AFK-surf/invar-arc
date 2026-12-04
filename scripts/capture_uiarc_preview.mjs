#!/usr/bin/env node
// Capture the whole live preview of Arc components (the reference a wave's audit frames are compared with): for each
// slug and theme, preview.png (the preview box at 2x, as shown at rest), the component's own CSS rules (rules.css,
// for reading only) and the computed geometry of everything the preview draws (preview.json). Plain Node 22+ and a
// local Chrome over the DevTools protocol (scripts/cdp_lib.mjs); no npm packages.
//
//   node scripts/capture_uiarc_preview.mjs --slugs input,textarea [--theme light|dark|both] [--accent neutral]
//        [--out <dir>] [--force]
//
// Output: $HOME/.cache/invar-arc-ref/<slug>/<theme>-<accent>/{preview.png,preview.json,rules.css}. A capture already
// on disk is reused unless --force.

import { mkdirSync, existsSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { launch } from './cdp_lib.mjs';

const a = { theme: 'both', accent: 'neutral', force: false, slugs: [] };
const argv = process.argv.slice(2);
for (let i = 0; i < argv.length; i++) {
  const k = argv[i];
  if (k === '--slugs') a.slugs = argv[++i].split(',').filter(Boolean);
  else if (k === '--theme') a.theme = argv[++i];
  else if (k === '--accent') a.accent = argv[++i];
  else if (k === '--out') a.out = argv[++i];
  else if (k === '--force') a.force = true;
  else throw new Error(`unknown argument ${k}`);
}
if (!a.slugs.length) {
  process.stderr.write('usage: capture_uiarc_preview.mjs --slugs a,b [--theme both] [--accent neutral] [--out dir] [--force]\n');
  process.exit(2);
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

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
const page = await launch({ width: 1280, height: 900, scale: 2 });
try {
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
} finally {
  await page.close();
}
