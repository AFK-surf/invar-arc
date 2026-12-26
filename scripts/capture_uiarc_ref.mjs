#!/usr/bin/env node
// Capture the live reference of an Arc component from https://uiarc.dev/components/<slug>: for every case of the
// slug (a control in a state), a 2x crop of the control alone on the theme's background, centred in a fixed cell,
// and its computed styles and geometry (metrics.json). Plain Node 22+ and a local Chrome over the DevTools protocol;
// no npm packages.
//
//   node scripts/capture_uiarc_ref.mjs --slug button [--theme light|dark|both] [--accent neutral|violet|...]
//        [--out <dir>] [--cell 320x96] [--force] [--only <case-id>]
//
// Output (default $HOME/.cache/invar-arc-ref/<slug>/<theme>-<accent>/): <case>.png (cell at 2x), preview.png (the
// whole live preview), metrics.json, rules.css (the component's own CSS rules as served, for reading only). A
// capture already on disk is reused unless --force: the reference is taken once and compared many times.
//
// Cases come from scripts/uiarc_cases.mjs; a slug without cases there gets one case per button in its preview.
// The reference's typeface (Inter 400 / 500 / 600 / 700, the same file the preview sets its words in) is kept in
// $HOME/.cache/invar-arc-ref/fonts for the Invar parity cells (packages/arc_shots/src/parity.pion).

import { mkdirSync, existsSync, writeFileSync, readFileSync, openSync, readSync, closeSync } from 'node:fs';
import { homedir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { launch } from './cdp_lib.mjs';
import { CASES } from './uiarc_cases.mjs';


function parseArgs(argv) {
  const a = { theme: 'both', accent: 'neutral', cell: '320x96', force: false };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    const next = () => argv[++i];
    if (k === '--slug') a.slug = next();
    else if (k === '--theme') a.theme = next();
    else if (k === '--accent') a.accent = next();
    else if (k === '--out') a.out = next();
    else if (k === '--cell') a.cell = next();
    else if (k === '--only') a.only = next();
    else if (k === '--force') a.force = true;
    else if (k === '--help' || k === '-h') a.help = true;
    else throw new Error(`unknown argument ${k}`);
  }
  return a;
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// Before any page script: the theme's accent, and demo timers of 200 ms or more stretched (x `slow`) so short
// async states (pending, saving) hold still long enough to be measured. Springs and CSS run at their own pace.
function initScript(accent, theme, slow) {
  return `(() => {
    try { localStorage.setItem('arc-accent', ${JSON.stringify(accent)}); localStorage.setItem('arc-theme', ${JSON.stringify(theme)}); } catch {}
    const slow = ${slow};
    if (slow > 1) {
      const st = window.setTimeout.bind(window);
      window.setTimeout = (fn, ms, ...rest) => st(fn, (ms || 0) >= 200 ? ms * slow : ms, ...rest);
    }
  })();`;
}

// Page-side helpers, installed once per load.
const HELPERS = `(() => {
  const vis = (el) => { const cs = getComputedStyle(el); const r = el.getBoundingClientRect();
    return cs.visibility !== 'hidden' && cs.display !== 'none' && r.width > 1.5 && r.height > 1.5; };
  const firstLine = (el) => (el.innerText || '').split('\\n').map((s) => s.trim()).filter(Boolean)[0] || '';
  window.__arcFind = (spec) => {
    const scope = document.querySelector(spec.within || '[data-fit-layer]') || document;
    const all = [...scope.querySelectorAll(spec.sel || 'button')];
    const hits = all.filter((el) => (spec.text == null || firstLine(el) === spec.text || el.getAttribute('aria-label') === spec.text) && (spec.hidden || vis(el)));
    return hits[spec.nth || 0] || null;
  };
  window.__arcMark = (spec, name) => { const el = window.__arcFind(spec); if (el) el.setAttribute('data-arc-' + name, ''); return !!el; };
  const px = (s) => parseFloat(s) || 0;
  const box = (el) => { const r = el.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; };
  const style = (el) => { const c = getComputedStyle(el); return {
    display: c.display, width: px(c.width), height: px(c.height),
    padding: [c.paddingTop, c.paddingRight, c.paddingBottom, c.paddingLeft].map(px),
    borderRadius: c.borderTopLeftRadius, borderWidth: px(c.borderTopWidth), borderColor: c.borderTopColor,
    backgroundColor: c.backgroundColor, backgroundImage: c.backgroundImage !== 'none' ? c.backgroundImage : undefined,
    color: c.color, opacity: c.opacity, fontFamily: c.fontFamily, fontSize: px(c.fontSize), fontWeight: c.fontWeight,
    letterSpacing: c.letterSpacing, lineHeight: c.lineHeight, boxShadow: c.boxShadow, gap: c.columnGap,
    outline: c.outlineStyle !== 'none' ? c.outlineWidth + ' ' + c.outlineStyle + ' ' + c.outlineColor + ' offset ' + c.outlineOffset : 'none',
    transform: c.transform } };
  window.__arcMetrics = (el) => {
    const root = box(el);
    const rel = (b) => ({ x: +(b.x - root.x).toFixed(2), y: +(b.y - root.y).toFixed(2), w: +b.w.toFixed(2), h: +b.h.toFixed(2) });
    const parts = [];
    const walk = (n, depth) => {
      for (const c of n.children) {
        const cs = getComputedStyle(c);
        if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) continue;
        if (c.getBoundingClientRect().width <= 1.5) continue;
        if (c.tagName.toLowerCase() === 'svg') {
          const shape = c.querySelector('path,circle,rect,line,polyline');
          const sw = shape ? getComputedStyle(shape).strokeWidth : cs.strokeWidth;
          const vb = c.viewBox && c.viewBox.baseVal ? c.viewBox.baseVal.width : 24;
          const b = box(c);
          parts.push({ kind: 'icon', cls: String(c.getAttribute('class') || ''), box: rel(b), stroke: px(sw), strokeDrawn: +(px(sw) * b.w / (vb || 24)).toFixed(3), color: cs.color });
          continue;
        }
        const own = [...c.childNodes].some((t) => t.nodeType === 3 && t.textContent.trim());
        if (own) {
          const s = style(c);
          parts.push({ kind: 'text', text: c.textContent.trim(), box: rel(box(c)), fontSize: s.fontSize, fontWeight: s.fontWeight, letterSpacing: s.letterSpacing, lineHeight: s.lineHeight, color: s.color, opacity: s.opacity });
        } else if (depth < 8) {
          const s = style(c);
          if (s.backgroundColor !== 'rgba(0, 0, 0, 0)' || s.borderWidth > 0 || s.boxShadow !== 'none') {
            parts.push({ kind: 'surface', tag: c.tagName.toLowerCase(), cls: String(c.getAttribute('class') || ''), box: rel(box(c)), ...s });
          }
        }
        walk(c, depth + 1);
      }
    };
    walk(el, 0);
    const icons = parts.filter((p) => p.kind === 'icon');
    const texts = parts.filter((p) => p.kind === 'text');
    let gap = null;
    if (icons.length && texts.length) {
      const i = icons[0].box, t = texts[0].box;
      gap = +(i.x < t.x ? t.x - (i.x + i.w) : i.x - (t.x + t.w)).toFixed(2);
    }
    return { box: { w: +root.w.toFixed(2), h: +root.h.toFixed(2) }, style: style(el), parts, iconTextGap: gap,
      dataset: { ...el.dataset }, disabled: !!el.disabled, ariaBusy: el.getAttribute('aria-busy'),
      focusVisible: el.matches(':focus-visible') || !!el.querySelector(':focus-visible') };
  };
  window.__arcRules = (prefixes) => { const out = [];
    for (const sh of document.styleSheets) { let rules; try { rules = sh.cssRules; } catch { continue; }
      for (const r of rules) { const t = r.cssText; if (prefixes.some((p) => t.includes(p))) out.push(t); } }
    return out.join('\\n'); };
  window.__arcIsolate = (el) => {
    // The control alone on the theme's background: every sibling along its ancestor chain hidden, the ancestors'
    // own paint (grounds, edges, shadows, pseudo elements) dropped. The control itself is untouched.
    const st = document.createElement('style');
    st.textContent = 'html,body{background:var(--background)!important}' +
      '.arc-iso-anc{background:transparent!important;border-color:transparent!important;box-shadow:none!important;outline:none!important;backdrop-filter:none!important;-webkit-backdrop-filter:none!important;filter:none!important}' +
      '.arc-iso-anc::before,.arc-iso-anc::after{display:none!important}' +
      '.arc-iso-off{visibility:hidden!important}' +
      'nextjs-portal{display:none!important}';
    document.head.appendChild(st);
    let n = el;
    while (n && n !== document.body) {
      const parent = n.parentElement;
      if (!parent) break;
      for (const s of parent.children) if (s !== n && s.tagName !== 'STYLE' && s.tagName !== 'SCRIPT') s.classList.add('arc-iso-off');
      if (parent !== document.body) parent.classList.add('arc-iso-anc');
      n = parent;
    }
  };
  return true;
})()`;

async function runCase(page, c, opts) {
  const ctl = { ...c.find };
  const pointerAt = async (spec) => {
    const r = await page.eval(`(() => { const e = window.__arcFind(${JSON.stringify(spec)}); if (!e) return null; const b = e.getBoundingClientRect(); return [b.x + b.width / 2, b.y + b.height / 2]; })()`);
    if (!r) throw new Error(`${c.id}: nothing matches ${JSON.stringify(spec)}`);
    return r;
  };
  if (c.stageWidth) {
    const resizeTo = async (targetW) => {
      await page.eval(`(() => {
        const cv = document.querySelector('#preview-canvas');
        if (!cv) throw new Error('missing #preview-canvas');
        cv.style.width = ${(targetW + 106).toFixed(2)} + 'px';
        return true;
      })()`);
      await sleep(500);
      for (let i = 0; i < 2; i++) {
        const info = await page.eval(`(() => {
          const cv = document.querySelector('#preview-canvas');
          const el = window.__arcFind(${JSON.stringify({ ...ctl, hidden: true })});
          if (!cv || !el) return null;
          return { cvW: parseFloat(cv.style.width) || cv.getBoundingClientRect().width, elW: el.getBoundingClientRect().width };
        })()`);
        if (!info) throw new Error(`${c.id}: missing #preview-canvas or target for stageWidth ${targetW}`);
        const diff = targetW - info.elW;
        if (Math.abs(diff) <= 1) break;
        await page.eval(`(() => { const cv = document.querySelector('#preview-canvas'); cv.style.width = ${(info.cvW + diff).toFixed(2)} + 'px'; return true; })()`);
        await sleep(300);
      }
      await page.eval(`(() => { const el = window.__arcFind(${JSON.stringify({ ...ctl, hidden: true })}); if (el) el.scrollIntoView({ block: 'center', behavior: 'instant' }); return true; })()`);
      await sleep(240);
    };
    await resizeTo(c.stageWidth);
  }
  const mouse = (type, x, y) => page.send('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1, buttons: type === 'mouseReleased' ? 0 : 1 });
  const key = async (k, code, keyCode) => {
    await page.send('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: k, code, windowsVirtualKeyCode: keyCode });
    await page.send('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: keyCode });
  };
  let held = null;
  for (const step of c.steps || []) {
    if (step.wait) await sleep(step.wait);
    if (step.click) {
      const [x, y] = await pointerAt(step.click === true ? ctl : { ...ctl, ...step.click });
      await page.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y });
      await mouse('mousePressed', x, y);
      await mouse('mouseReleased', x, y);
      await page.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: 2, y: 2 });
    }
    if (step.hold) {
      const [x, y] = await pointerAt(ctl);
      await page.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y });
      await mouse('mousePressed', x, y);
      held = [x, y];
      await sleep(step.hold);
    }
    if (step.release && held) {
      await mouse('mouseReleased', held[0], held[1]);
      held = null;
      await page.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: 2, y: 2 });
    }
    if (step.hover) {
      const [x, y] = await pointerAt(ctl);
      await page.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y });
    }
    if (step.focus) {
      // Keyboard modality first (a Shift press), then focus: :focus-visible follows the keyboard.
      await key('Shift', 'ShiftLeft', 16);
      await page.eval(`(() => { const e = window.__arcFind(${JSON.stringify(step.focus === true ? ctl : { ...ctl, ...step.focus })}); e.focus(); return true; })()`);
    }
    if (step.eval) {
      // A state the preview reaches by the text's own selection or caret (no pointer path to it): set by script.
      await page.eval(`(() => { ${step.eval}; return true; })()`);
    }
    if (step.key) {
      const [k, code, keyCode, text] = step.key;
      await page.send('Input.dispatchKeyEvent', { type: text ? 'keyDown' : 'rawKeyDown', key: k, code, windowsVirtualKeyCode: keyCode, text });
      await page.send('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: keyCode });
    }
    if (step.insert) {
      await page.send('Input.insertText', { text: step.insert });
    }
    if (step.attr) {
      const [name, value] = step.attr;
      await page.eval(`(() => { const e = window.__arcFind(${JSON.stringify(ctl)}); if (${JSON.stringify(value)} === null) e.removeAttribute(${JSON.stringify(name)}); else e.setAttribute(${JSON.stringify(name)}, ${JSON.stringify(value)}); return true; })()`);
    }
    if (step.until) {
      const t0 = Date.now();
      for (;;) {
        const ok = await page.eval(`(() => { const el = window.__arcFind(${JSON.stringify({ ...ctl, hidden: true })}); return !!el && !!(${step.until}); })()`);
        if (ok) break;
        if (Date.now() - t0 > (step.timeout || 8000)) throw new Error(`${c.id}: timed out waiting for ${step.until}`);
        await sleep(30);
      }
    }
  }
  // Settle: the control's box unchanged over a few frames (springs at rest).
  let last = '';
  let same = 0;
  const t0 = Date.now();
  while (same < (c.settle ?? 4) && Date.now() - t0 < 4000) {
    await sleep(c.settleGap ?? 60);
    const now = await page.eval(`(() => { const e = window.__arcFind(${JSON.stringify({ ...ctl, hidden: true })}); if (!e) return 'none'; const b = (${JSON.stringify(c.box || null)} ? e.querySelector(${JSON.stringify(c.box || 'x')}) : e).getBoundingClientRect(); return [b.x, b.y, b.width, b.height].map((v) => v.toFixed(2)).join(','); })()`);
    same = now === last ? same + 1 : 0;
    last = now;
  }
  const metrics = await page.eval(`(() => { const e = window.__arcFind(${JSON.stringify({ ...ctl, hidden: true })}); return window.__arcMetrics(${c.box ? `e.querySelector(${JSON.stringify(c.box)})` : 'e'}); })()`);
  if (c.stageWidth) {
    const actualW = await page.eval(`(() => { const e = window.__arcFind(${JSON.stringify({ ...ctl, hidden: true })}); return e ? e.getBoundingClientRect().width : -1; })()`);
    if (Math.abs(actualW - c.stageWidth) > 3) {
      throw new Error(`${c.id}: expected stageWidth ${c.stageWidth} (±3), got ${actualW.toFixed(2)}`);
    }
  }
  if (c.expect) {
    const ok = await page.eval(`(() => { const el = window.__arcFind(${JSON.stringify({ ...ctl, hidden: true })}); return !!el && !!(${c.expect}); })()`);
    if (!ok) throw new Error(`${c.id}: expect failed: ${c.expect}`);
  }
  await sleep(c.shotDelay ?? 0);
  let png;
  if (c.cropCard) {
    await page.eval(`(() => { const e = window.__arcFind(${JSON.stringify({ ...ctl, hidden: true })}); if (e) e.scrollIntoView({ block: 'center', behavior: 'instant' }); return true; })()`);
    await sleep(120);
    const rect = await page.eval(`(() => { const e = window.__arcFind(${JSON.stringify({ ...ctl, hidden: true })}); const b = e.getBoundingClientRect(); return [b.x, b.y, b.width, b.height, scrollX, scrollY]; })()`);
    if (rect[1] < -1 || rect[1] + rect[3] > opts.viewportH + 1) {
      throw new Error(`${c.id}: card rect [${rect.slice(0, 4).map((v) => v.toFixed(1)).join(', ')}] outside viewport height ${opts.viewportH}`);
    }
    png = await page.shot({ x: rect[0] + rect[4], y: rect[1] + rect[5], width: rect[2], height: rect[3] });
    metrics.cell = { w: +rect[2].toFixed(2), h: +rect[3].toFixed(2), cropCard: true };
  } else {
    const rect = await page.eval(`(() => { const e = window.__arcFind(${JSON.stringify({ ...ctl, hidden: true })}); const t = ${c.box ? `e.querySelector(${JSON.stringify(c.box)})` : 'e'}; window.__arcIsolate(e); const b = t.getBoundingClientRect(); return [b.x, b.y, b.width, b.height]; })()`);
    const [cw, ch] = opts.cell;
    // Snap the cell to device pixels (2x): centred on the control's box.
    const cx = rect[0] + rect[2] / 2;
    const cy = rect[1] + rect[3] / 2;
    const x = Math.round((cx - cw / 2) * 2) / 2;
    const y = Math.round((cy - ch / 2) * 2) / 2;
    png = await page.shot({ x, y, width: cw, height: ch });
    metrics.cell = { w: cw, h: ch, controlAt: { x: +(rect[0] - x).toFixed(2), y: +(rect[1] - y).toFixed(2) } };
  }
  if (held) await mouse('mouseReleased', held[0], held[1]);
  return { png, metrics };
}

async function captureTheme(slug, theme, accent, outDir, opts) {
  const all = CASES[slug] || null;
  mkdirSync(outDir, { recursive: true });
  const metricsPath = join(outDir, 'metrics.json');
  let previous = {};
  if (!(opts.force && !opts.only) && existsSync(metricsPath)) {
    try {
      previous = JSON.parse(readFileSync(metricsPath, 'utf8')).cases || {};
    } catch {
      previous = {};
    }
  }
  const useCard = !!(all && all.cases && all.cases.some((c) => c.cropCard));
  const viewportW = useCard ? 1600 : 1280;
  const viewportH = useCard ? 1300 : 900;
  const page = await launch({ width: viewportW, height: viewportH, scale: 2 });
  try {
    await page.send('Browser.grantPermissions', { permissions: ['clipboardReadWrite', 'clipboardSanitizedWrite'], origin: 'https://uiarc.dev' }).catch(() => {});
    let initId = null;
    const load = async (slow) => {
      if (initId) await page.send('Page.removeScriptToEvaluateOnNewDocument', { identifier: initId });
      initId = (await page.send('Page.addScriptToEvaluateOnNewDocument', { source: initScript(accent, theme, slow) })).identifier;
      await page.goto(`https://uiarc.dev/components/${slug}?embed&theme=${theme}`);
      await page.eval('document.fonts.ready.then(() => true)');
      await page.eval(`new Promise((r) => { const t0 = performance.now(); const tick = () => document.querySelector('[data-fit-layer] *') || performance.now() - t0 > 8000 ? r(true) : requestAnimationFrame(tick); tick(); })`);
      await sleep(900);
      await page.eval(HELPERS);
    };
    await load(1);
    // The whole live preview, as shown.
    const pv = await page.eval(`(() => { const e = document.querySelector('#preview-canvas'); if (!e) return null; e.scrollIntoView({ block: 'center' }); const b = e.getBoundingClientRect(); return [b.x, b.y, b.width, b.height]; })()`);
    if (pv) writeFileSync(join(outDir, 'preview.png'), await page.shot({ x: pv[0], y: pv[1], width: pv[2], height: pv[3] }));
    const css = await page.eval(`window.__arcRules(${JSON.stringify((all && all.rules) || [slug + '_'])})`);
    writeFileSync(join(outDir, 'rules.css'), css);
    let list = all ? all.cases : null;
    if (!list) {
      const n = await page.eval(`[...document.querySelectorAll('[data-fit-layer] button')].map((b) => (b.innerText || b.getAttribute('aria-label') || '').split('\\n')[0].trim())`);
      list = n.map((text, i) => ({ id: `${slug}-${i}`, find: { sel: 'button', text: text || null, nth: text ? 0 : i } }));
    }
    const out = { slug, theme, accent, url: `https://uiarc.dev/components/${slug}`, capturedAt: new Date().toISOString(), cell: opts.cell, cases: opts.only ? { ...previous } : {} };
    for (const c of list) {
      if (opts.only && c.id !== opts.only) continue;
      await load(c.slow || 1);
      try {
        const { png, metrics } = await runCase(page, c, { ...opts, viewportH });
        writeFileSync(join(outDir, `${c.id}.png`), png);
        out.cases[c.id] = { note: c.note || '', forced: c.forced || null, ...metrics };
        process.stderr.write(`  ${slug}/${theme}-${accent}/${c.id}: ${metrics.box.w}x${metrics.box.h}\n`);
      } catch (e) {
        out.cases[c.id] = { error: String(e.message || e) };
        process.stderr.write(`  ${slug}/${theme}-${accent}/${c.id}: FAILED ${e.message}\n`);
      }
    }
    writeFileSync(metricsPath, JSON.stringify(out, null, 2));
    return out;
  } finally {
    await page.close();
  }
}

// Inter's static faces as TrueType (what Core Text and the other hosts take), fetched once.
async function ensureFonts(dir) {
  const weights = [400, 500, 600, 700];
  if (weights.every((w) => existsSync(join(dir, `Inter-${w}.ttf`)))) return;
  mkdirSync(dir, { recursive: true });
  // A plain user agent is served TrueType rather than WOFF2.
  const cssRes = await fetch(`https://fonts.googleapis.com/css2?family=Inter:wght@${weights.join(';')}`, { headers: { 'user-agent': 'Wget/1.21' } });
  if (!cssRes.ok) throw new Error(`fonts: the stylesheet answered ${cssRes.status}`);
  const css = await cssRes.text();
  for (const block of css.split('@font-face').slice(1)) {
    const w = (block.match(/font-weight:\s*(\d+)/) || [])[1];
    const url = (block.match(/url\(([^)]+)\)/) || [])[1];
    if (!w || !url) continue;
    const res = await fetch(url);
    if (!res.ok) throw new Error(`fonts: ${url} answered ${res.status}`);
    writeFileSync(join(dir, `Inter-${w}.ttf`), Buffer.from(await res.arrayBuffer()));
  }
  const missing = weights.filter((w) => !existsSync(join(dir, `Inter-${w}.ttf`)));
  if (missing.length) throw new Error(`fonts: Inter ${missing.join(', ')} not fetched into ${dir}`);
  process.stderr.write(`fonts: Inter kept in ${dir}\n`);
}

function pngWidth(path) {
  let fd;
  try {
    fd = openSync(path, 'r');
    const buf = Buffer.alloc(24);
    const n = readSync(fd, buf, 0, 24, 0);
    if (n < 24 || buf[0] !== 0x89 || buf[1] !== 0x50 || buf[2] !== 0x4e || buf[3] !== 0x47) return -1;
    return buf.readUInt32BE(16);
  } catch {
    return -1;
  } finally {
    if (fd !== undefined) {
      try {
        closeSync(fd);
      } catch {}
    }
  }
}

function isThemeCached(slug, dir) {
  const metricsPath = join(dir, 'metrics.json');
  if (!existsSync(metricsPath)) return false;
  let metrics;
  try {
    metrics = JSON.parse(readFileSync(metricsPath, 'utf8'));
  } catch {
    return false;
  }
  const cases = metrics && metrics.cases;
  if (!cases || typeof cases !== 'object') return false;
  const spec = CASES[slug];
  if (spec && Array.isArray(spec.cases) && spec.cases.length > 0) {
    return spec.cases.every((c) => {
      const entry = cases[c.id];
      const pngPath = join(dir, `${c.id}.png`);
      if (!entry || entry.error || !existsSync(pngPath)) return false;
      if (Boolean(entry.cell?.cropCard) !== Boolean(c.cropCard)) return false;
      const expectedW = c.stageWidth || c.width;
      if (c.cropCard && expectedW && pngWidth(pngPath) !== Math.round(expectedW * 2)) return false;
      return true;
    });
  }
  const entries = Object.entries(cases);
  return entries.length > 0 && entries.every(([id, entry]) => !!entry && !entry.error && existsSync(join(dir, `${id}.png`)));
}

async function main() {
  const a = parseArgs(process.argv.slice(2));
  if (a.help || !a.slug) {
    process.stdout.write(readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').slice(1, 17).map((l) => l.replace(/^\/\/ ?/, '')).join('\n') + '\n');
    process.exit(a.slug ? 0 : 2);
  }
  await ensureFonts(join(homedir(), '.cache', 'invar-arc-ref', 'fonts'));
  const [cw, ch] = a.cell.split('x').map(Number);
  const themes = a.theme === 'both' ? ['light', 'dark'] : [a.theme];
  const results = [];
  for (const theme of themes) {
    const dir = a.out ? join(a.out, `${theme}-${a.accent}`) : join(homedir(), '.cache', 'invar-arc-ref', a.slug, `${theme}-${a.accent}`);
    if (!a.force && !a.only && isThemeCached(a.slug, dir)) {
      process.stderr.write(`${a.slug} ${theme}-${a.accent}: cached at ${dir} (--force to take it again)\n`);
      results.push({ theme, dir, cached: true });
      continue;
    }
    const out = await captureTheme(a.slug, theme, a.accent, dir, { cell: [cw, ch], only: a.only, force: a.force });
    const failed = Object.entries(out.cases).filter(([, v]) => v.error).map(([k]) => k);
    results.push({ theme, dir, cases: Object.keys(out.cases).length, failed });
  }
  process.stdout.write(JSON.stringify({ ok: results.every((r) => !r.failed || r.failed.length === 0), slug: a.slug, accent: a.accent, results }, null, 2) + '\n');
}

main().catch((e) => { process.stderr.write(String(e.stack || e) + '\n'); process.exit(1); });
