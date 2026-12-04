#!/usr/bin/env python3
"""Compare whole-preview audit frames with the live uiarc.dev previews and build the evidence. Standard library only.

  python3 scripts/preview_parity.py --wave w3a --cand <dir of px-<slug>-<theme>.png> [--ref ~/.cache/invar-arc-ref]
                                    [--out shots/parity] [--json <file>] [--slugs a,b] [--search 24]

Reference: `node scripts/capture_uiarc_preview.mjs --slugs ...` (preview.png and preview.json per slug and theme).
Ours: `ARC_SHOTS_SET=<wave>-px ARC_SHOTS_OUT=<dir> $PIONC run packages/arc_shots` (each component alone in a frame
the preview's size). The demos place components their own way, so the candidate is first aligned to the reference by
the integer offset (2x pixels, within `--search`) that differs least over the reference's drawn region; then
scripts/pixel_compare.py's metrics are taken, with the reference's words and icons (preview.json) set apart so what
shapes, colours and geometry leave is counted alone (`outside_glyphs`). One triple per slug and theme
(reference | Invar | heat map) under <out>/<wave>/, one sheet per theme <out>/<wave>-parity-<theme>.png.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pixel_compare as pc  # noqa: E402
from parity_report import text  # noqa: E402

WAVES = {
    "w3a": ["input", "textarea", "password-field", "password-strength", "search-field", "expanding-search", "inline-edit",
            "number-field", "money-input", "phone-input", "scrub-input", "tag-input", "mention-input",
            "shortcut-recorder", "select", "combobox", "multi-select", "morph-select", "chip-group", "radio-cards",
            "billing-toggle"],
}


# Components whose reference demo wraps them in a scene of its own (a card, a form, an inspector): the audit frame draws
# the component alone where the demo draws it (packages/arc_shots/src/w3a_px.pion, `w3a_px_place`), and only its box
# (left, top, width, height in points, padded 12 pt) is compared; the scene around it is the reference's in both.
FOCUS = {
    "inline-edit": (105.8, 151.7, 407.0, 34.0),
    "number-field": (197.8, 146.7, 232.0, 91.0),
    "money-input": (104.8, 132.0, 418.0, 169.0),
    "phone-input": (123.8, 85.0, 380.0, 91.0),
    "scrub-input": (68.0, 342.0, 241.8, 32.0),
    "tag-input": (103.8, 147.0, 420.0, 95.0),
    "mention-input": (66.8, 103.0, 494.0, 48.0),
    "shortcut-recorder": (74.0, 130.0, 479.6, 66.2),
    "select": (45.0, 197.5, 537.6, 91.0),
    "combobox": (45.0, 209.9, 537.6, 66.2),
    "multi-select": (45.0, 197.5, 537.6, 91.0),
    "morph-select": (406.6, 165.6, 147.0, 40.0),
    "chip-group": (53.0, 96.0, 521.6, 72.0),
    "radio-cards": (53.0, 81.2, 521.6, 219.6),
    "billing-toggle": (318.2, 128.2, 235.4, 42.0),
}


def lum(c):
    return (c[0] * 3 + c[1] * 6 + c[2]) // 10


def best_offset(ref, cand, region, search):
    """The (dx, dy) moving `cand` onto `ref` that differs least over `region` (x0, y0, x1, y1), coarse then fine."""
    x0, y0, x1, y1 = region

    def cost(dx, dy, step):
        s = 0
        n = 0
        for y in range(y0, y1, step):
            cy = y - dy
            if cy < 0 or cy >= cand.h:
                s += 64
                n += 1
                continue
            for x in range(x0, x1, step):
                cx = x - dx
                if cx < 0 or cx >= cand.w:
                    s += 64
                else:
                    s += abs(lum(ref.get(x, y)) - lum(cand.get(cx, cy)))
                n += 1
        return s / max(n, 1)

    best = (0, 0)
    bc = cost(0, 0, 6)
    for dy in range(-search, search + 1, 4):
        for dx in range(-search, search + 1, 4):
            c = cost(dx, dy, 6)
            if c < bc:
                bc, best = c, (dx, dy)
    bx, by = best
    for dy in range(by - 4, by + 5):
        for dx in range(bx - 4, bx + 5):
            c = cost(dx, dy, 3)
            if c < bc or (dx, dy) == best:
                if c <= bc:
                    bc, best = c, (dx, dy)
    return best


def shifted(img, dx, dy, ground):
    out = pc.Img(img.w, img.h, fill=ground)
    out.blit(img, dx, dy)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--wave", default="w3a", choices=sorted(WAVES))
    ap.add_argument("--cand", required=True)
    ap.add_argument("--ref", default=os.path.join(os.path.expanduser("~"), ".cache", "invar-arc-ref"))
    ap.add_argument("--out", default="shots/parity")
    ap.add_argument("--json", dest="json_out")
    ap.add_argument("--slugs", default="")
    ap.add_argument("--themes", default="light,dark")
    ap.add_argument("--search", type=int, default=48)
    a = ap.parse_args(argv)
    slugs = [s for s in a.slugs.split(",") if s] or WAVES[a.wave]
    os.makedirs(os.path.join(a.out, a.wave), exist_ok=True)
    summary = {"wave": a.wave, "cases": []}
    missing = []
    for theme in a.themes.split(","):
        rows = []
        for slug in slugs:
            rd = os.path.join(a.ref, slug, f"{theme}-neutral")
            rp, jp = os.path.join(rd, "preview.png"), os.path.join(rd, "preview.json")
            cp = os.path.join(a.cand, f"px-{slug}-{theme}.png")
            if not os.path.exists(rp) or not os.path.exists(jp):
                missing.append(f"{slug} {theme}: no reference (capture_uiarc_preview.mjs --slugs {slug})")
                continue
            if not os.path.exists(cp):
                missing.append(f"{slug} {theme}: no candidate at {cp}")
                continue
            meta = json.load(open(jp))
            ref = pc.Img.load(rp)
            cand = pc.Img.load(cp, ground=ref.corner())
            # The drawn region: the preview's fit layer (inside the frame's border and padding).
            region = (90, 90, min(ref.w, cand.w) - 90, min(ref.h, cand.h) - 90)
            if slug in FOCUS:
                fx, fy, fw, fh = FOCUS[slug]
                region = (max(0, int((fx - 12) * 2)), max(0, int((fy - 12) * 2)), min(ref.w, int((fx + fw + 12) * 2)), min(ref.h, int((fy + fh + 12) * 2)))
            dx, dy = best_offset(ref, cand, region, a.search if slug not in FOCUS else 16)
            cand = shifted(cand, dx, dy, ref.corner())
            # The frame (border and padding band) is the reference's own in both: only what the frame holds moved.
            x0, y0, x1, y1 = region
            if slug in FOCUS:
                # The scene's own ground (the demo's card) where the audit frame shows its plain preview ground.
                sx, sy = x0 + 12, (y0 + y1) // 2
                scene, plain = ref.get(sx, sy), cand.get(sx, sy)
                if scene != plain:
                    for y in range(y0, min(y1, cand.h)):
                        for x in range(x0, min(x1, cand.w)):
                            if cand.get(x, y) == plain:
                                cand.put(x, y, scene)
            for y in range(min(ref.h, cand.h)):
                for x in range(min(ref.w, cand.w)):
                    if x < x0 or x >= x1 or y < y0 or y >= y1:
                        cand.put(x, y, ref.get(x, y))
            glyphs = []
            for p in meta["parts"]:
                if (p.get("text") or p.get("ph")) or p["tag"] in ("svg", "img", "input", "textarea", "kbd"):
                    x, y, w, h = p["box"]
                    glyphs.append((int(x * 2) - 6, int(y * 2) - 6, int(w * 2) + 12, int(h * 2) + 12))
            heat = pc.Img(max(ref.w, cand.w), max(ref.h, cand.h))
            res, ra, cb = pc.compare(ref, cand, box=(0, 0, ref.w, ref.h), heat=heat, glyphs=glyphs or None)
            res.update({"slug": slug, "theme": theme, "offset": [dx, dy]})
            summary["cases"].append(res)
            tri = pc.triple(ra, cb, heat)
            bar = 34
            img = pc.Img(tri.w, tri.h + bar, fill=(250, 250, 250))
            img.fill_rect(0, 0, tri.w, bar, (236, 236, 236))
            c = list(res["changed_pct"].values())
            og = res.get("outside_glyphs") or {}
            x = text(img, 8, 10, f"{slug}  {theme}", (20, 20, 20))
            text(img, max(x + 24, 520), 10, f"RMSE {res['rmse']:.1f}  CHANGED {c[0]:.2f}% / {c[1]:.2f}%  OUTSIDE WORDS {og.get('t16', 0):.2f}%  SHIFT {dx},{dy}", (90, 90, 90))
            img.blit(tri, 0, bar)
            img.save(os.path.join(a.out, a.wave, f"{slug}-{theme}.png"))
            rows.append(img)
        if rows:
            W = max(r.w for r in rows)
            head = 44
            H = head + sum(r.h + 12 for r in rows)
            sheet = pc.Img(W, H, fill=(200, 200, 200))
            sheet.fill_rect(0, 0, W, head, (255, 255, 255))
            text(sheet, 10, 12, f"INVAR ARC {a.wave.upper()} PARITY  {theme.upper()}   UIARC.DEV  |  INVAR METAL  |  DIFF X4 (RED >16, AMBER >2)", (20, 20, 20), 2)
            y = head
            for r in rows:
                sheet.blit(r, 0, y)
                y += r.h + 12
            sp = os.path.join(a.out, f"{a.wave}-parity-{theme}.png")
            sheet.save(sp)
            summary.setdefault("sheets", []).append(sp)
    summary["missing"] = missing
    if a.json_out:
        with open(a.json_out, "w") as f:
            json.dump(summary, f, indent=1)
    for r in summary["cases"]:
        c = list(r["changed_pct"].values())
        og = r.get("outside_glyphs") or {}
        print(f"{r['theme']:<5} {r['slug']:<20} rmse {r['rmse']:6.2f}  t2 {c[0]:6.2f}%  t16 {c[1]:6.2f}%  outside-words t16 {og.get('t16', 0):6.3f}%  shift {r['offset']}")
    for m in missing:
        print("MISSING", m)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
