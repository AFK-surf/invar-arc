#!/usr/bin/env python3
"""Compare a wave's parity cells with the live uiarc.dev reference and build the evidence. Standard library only.

  python3 scripts/parity_report.py --wave w0 --cand <arc_shots parity dir> [--ref ~/.cache/invar-arc-ref]
                                   [--accent neutral] [--out shots/parity] [--json <file>]

For every component of the wave, theme (light, dark) and case: scripts/pixel_compare.py's metrics (the control box
from the reference's metrics.json), a triple picture under <out>/<wave>/<slug>-<theme>-<accent>.png (one row per
case: reference | Invar | heat map), and one sheet per theme, <out>/<wave>-parity-<theme>.png. The JSON summary
holds every case's metrics and the reference's measured geometry beside it.

Draw the cells first:  ARC_SHOTS_PARITY=1 ARC_SHOTS_OUT=<dir> $PIONC run packages/arc_shots
Take the reference:    node scripts/capture_uiarc_ref.mjs --slug <slug>   (once; it is cached)
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pixel_compare as pc  # noqa: E402

WAVES = {
    "w0": ["button", "action-button", "copy-button", "confirm-morph", "hold-to-confirm"],
}

# A 5x7 bitmap font for the sheet's captions (upper case, digits, a little punctuation).
GLYPHS = {
    "A": "01110100011000111111100011000110001", "B": "11110100011000111110100011000111110",
    "C": "01110100011000010000100001000101110", "D": "11110100011000110001100011000111110",
    "E": "11111100001000011110100001000011111", "F": "11111100001000011110100001000010000",
    "G": "01110100011000010111100011000101111", "H": "10001100011000111111100011000110001",
    "I": "01110001000010000100001000010001110", "J": "00111000100001000010000101001001100",
    "K": "10001100101010011000101001001010001", "L": "10000100001000010000100001000011111",
    "M": "10001110111010110101100011000110001", "N": "10001100011100110101100111000110001",
    "O": "01110100011000110001100011000101110", "P": "11110100011000111110100001000010000",
    "Q": "01110100011000110001101011001001101", "R": "11110100011000111110101001001010001",
    "S": "01111100001000001110000010000111110", "T": "11111001000010000100001000010000100",
    "U": "10001100011000110001100011000101110", "V": "10001100011000110001100010101000100",
    "W": "10001100011000110101101011010101010", "X": "10001100010101000100010101000110001",
    "Y": "10001100010101000100001000010000100", "Z": "11111000010001000100010001000011111",
    "0": "01110100011001110101110011000101110", "1": "00100011000010000100001000010001110",
    "2": "01110100010000100010001000100011111", "3": "11111000100010000010000011000101110",
    "4": "00010001100101010010111110001000010", "5": "11111100001111000001000011000101110",
    "6": "00110010001000011110100011000101110", "7": "11111000010001000100010000100001000",
    "8": "01110100011000101110100011000101110", "9": "01110100011000101111000010001001100",
    "-": "00000000000000011111000000000000000", ".": "00000000000000000000000000110001100",
    "/": "00001000010001000100010001000010000", ":": "00000011000110000000011000110000000",
    "%": "11000110010001000100010001001100011", "=": "00000000001111100000111110000000000",
    "(": "00010001000100001000010000010000010", ")": "01000001000001000010000100010001000",
    "_": "00000000000000000000000000000011111", "+": "00000001000010011111001000010000000",
    ",": "00000000000000000000001100010001000", " ": "0" * 35,
}


def text(img, x, y, s, colour=(30, 30, 30), scale=2):
    for ch in s.upper():
        g = GLYPHS.get(ch, GLYPHS[" "])
        for i, bit in enumerate(g):
            if bit == "1":
                img.fill_rect(x + (i % 5) * scale, y + (i // 5) * scale, scale, scale, colour)
        x += 6 * scale
    return x


def caption(res, ref_case):
    c = res["changed_pct"]
    keys = list(c.keys())
    rw = ref_case.get("box", {}).get("w")
    rh = ref_case.get("box", {}).get("h")
    cb = res.get("cand_box")
    geo = ""
    if rw and cb:
        geo = f"  REF {rw:.1f}X{rh:.1f}  INVAR {cb[2] / 2:.1f}X{cb[3] / 2:.1f}"
    return f"RMSE {res['rmse']:.1f}  MAX {res['max_delta']}  CHANGED {c[keys[0]]:.2f}% / {c[keys[1]]:.2f}%{geo}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--wave", default="w0", choices=sorted(WAVES))
    ap.add_argument("--cand", required=True, help="the arc_shots parity output directory")
    ap.add_argument("--ref", default=os.path.join(os.path.expanduser("~"), ".cache", "invar-arc-ref"))
    ap.add_argument("--accent", default="neutral")
    ap.add_argument("--out", default="shots/parity")
    ap.add_argument("--json", dest="json_out")
    ap.add_argument("--themes", default="light,dark")
    a = ap.parse_args(argv)
    slugs = WAVES[a.wave]
    os.makedirs(os.path.join(a.out, a.wave), exist_ok=True)
    summary = {"wave": a.wave, "accent": a.accent, "cases": []}
    missing = []
    for theme in a.themes.split(","):
        sheet_rows = []
        for slug in slugs:
            ref_dir = os.path.join(a.ref, slug, f"{theme}-{a.accent}")
            mpath = os.path.join(ref_dir, "metrics.json")
            if not os.path.exists(mpath):
                missing.append(f"{slug} {theme}-{a.accent}: no reference (run capture_uiarc_ref.mjs --slug {slug})")
                continue
            with open(mpath) as f:
                meta = json.load(f)
            rows = []
            for cid, rc in meta["cases"].items():
                rp = os.path.join(ref_dir, f"{cid}.png")
                cp = os.path.join(a.cand, f"{theme}-{a.accent}", slug, f"{cid}.png")
                if rc.get("error") or not os.path.exists(rp):
                    missing.append(f"{slug}/{cid} {theme}: reference failed ({rc.get('error')})")
                    continue
                if not os.path.exists(cp):
                    missing.append(f"{slug}/{cid} {theme}: no Invar cell at {cp}")
                    continue
                at = rc["cell"]["controlAt"]
                box = (int(round(at["x"] * 2)), int(round(at["y"] * 2)), int(round(rc["box"]["w"] * 2)), int(round(rc["box"]["h"] * 2)))
                ref = pc.Img.load(rp)
                cand = pc.Img.load(cp, ground=ref.corner())
                w, h = max(ref.w, cand.w), max(ref.h, cand.h)
                heat = pc.Img(w, h)
                # Words and icons as the reference draws them (and the spinner, which turns): 3 px of room round each
                # for the candidate's own advances.
                glyphs = []
                for part in rc.get("parts", []):
                    if part["kind"] in ("text", "icon") or "spinner" in part.get("cls", "") or "ring" in part.get("cls", ""):
                        bx = part["box"]
                        glyphs.append((int((at["x"] + bx["x"]) * 2) - 6, int((at["y"] + bx["y"]) * 2) - 6, int(bx["w"] * 2) + 12, int(bx["h"] * 2) + 12))
                res, ra, cb = pc.compare(ref, cand, box=box, heat=heat, glyphs=glyphs or None)
                res.update({"slug": slug, "case": cid, "theme": theme, "forced": rc.get("forced"), "note": rc.get("note")})
                res["ref_metrics"] = {k: rc.get(k) for k in ("box", "style", "parts", "iconTextGap")}
                summary["cases"].append(res)
                rows.append((f"{slug}/{cid}", res, rc, pc.triple(ra, cb, heat)))
            if not rows:
                continue
            # One picture per component: a caption bar above each triple.
            bar = 34
            W = max(r[3].w for r in rows)
            H = sum(r[3].h + bar for r in rows)
            img = pc.Img(W, H, fill=(250, 250, 250))
            y = 0
            for name, res, rc, tri in rows:
                img.fill_rect(0, y, W, bar, (236, 236, 236))
                x = text(img, 8, y + 10, name + ("  (FORCED)" if rc.get("forced") else ""), (20, 20, 20))
                text(img, max(x + 24, 700), y + 10, caption(res, rc), (90, 90, 90))
                img.blit(tri, 0, y + bar)
                y += tri.h + bar
            path = os.path.join(a.out, a.wave, f"{slug}-{theme}-{a.accent}.png")
            img.save(path)
            sheet_rows.append(img)
        if sheet_rows:
            W = max(r.w for r in sheet_rows)
            head = 44
            H = head + sum(r.h + 12 for r in sheet_rows)
            sheet = pc.Img(W, H, fill=(200, 200, 200))
            sheet.fill_rect(0, 0, W, head, (255, 255, 255))
            text(sheet, 10, 12, f"INVAR ARC {a.wave.upper()} PARITY  {theme.upper()} / {a.accent.upper()}   UIARC.DEV  |  INVAR METAL  |  DIFF X4 (RED >16, AMBER >2)", (20, 20, 20), 2)
            y = head
            for r in sheet_rows:
                sheet.blit(r, 0, y)
                y += r.h + 12
            sp = os.path.join(a.out, f"{a.wave}-parity-{theme}.png" if a.accent == "neutral" else f"{a.wave}-parity-{theme}-{a.accent}.png")
            sheet.save(sp)
            summary.setdefault("sheets", []).append(sp)
    summary["missing"] = missing
    if a.json_out:
        with open(a.json_out, "w") as f:
            json.dump(summary, f, indent=1)
    # A one-line-per-case table on stdout.
    for r in summary["cases"]:
        c = list(r["changed_pct"].values())
        og = r.get("outside_glyphs") or {}
        print(f"{r['theme']:<5} {r['slug'] + '/' + r['case']:<40} rmse {r['rmse']:6.2f}  max {r['max_delta']:3d}  t2 {c[0]:6.2f}%  t16 {c[1]:6.2f}%  outside-glyphs t16 {og.get('t16', 0):6.3f}% ({og.get('pixels', 0)} px) {og.get('bbox')}")
    for m in missing:
        print("MISSING", m)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
