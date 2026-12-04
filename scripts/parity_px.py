#!/usr/bin/env python3
"""Whole-preview parity: each component's live preview against its Invar audit frame. Standard library only.

  python3 scripts/parity_px.py --wave w3b --ref <captures> --cand <arc_shots out> [--out <dir>] [--only <slug>]
                               [--json <file>]

`--ref` holds `<slug>/<theme>-neutral/preview.png` (node scripts/capture_uiarc_ref.mjs --slug <slug> --out
<captures>/<slug>); `--cand` holds `px-<slug>-<theme>.png` (ARC_SHOTS_SET=<wave>-px ARC_SHOTS_OUT=<cand> $PIONC run
packages/arc_shots). The demos place a component a little differently from our frames, so the candidate is moved
onto the reference first: by the offset between the two pictures' content boxes (inside the frame's edge), then
refined by the best match within a few pixels. Then scripts/pixel_compare.py's metrics, a triple picture per slug and
theme (<out>/<slug>-<theme>.png: reference | Invar | heat map, half size) and a summary table.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pixel_compare as pc  # noqa: E402

WAVES = {
    "w3b": [
        "checkbox", "radio-group", "switch", "segmented-control", "rating", "toggle-group", "slider",
        "elastic-slider", "range-histogram-slider", "ruler-slider", "window-range", "lens-range", "calendar",
        "date-picker", "date-range-picker", "time-picker", "color-picker", "emoji-picker", "signature-pad",
        "file-dropzone", "avatar-upload",
    ],
}

INSET = 24  # pixels kept off the preview frame's edge when looking for content


def content_box(img, bg, tol=10):
    x0, y0, x1, y1 = img.w, img.h, -1, -1
    for y in range(INSET, img.h - INSET, 2):
        for x in range(INSET, img.w - INSET, 2):
            if pc.delta(img.get(x, y), bg) > tol:
                x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x), max(y1, y)
    return None if x1 < 0 else (x0, y0, x1, y1)


def shifted(img, w, h, dx, dy, fill):
    out = pc.Img(w, h, fill=fill)
    out.blit(img, dx, dy)
    return out


def score(a, b, dx, dy, box):
    x0, y0, x1, y1 = box
    s = 0
    for y in range(y0, y1, 6):
        for x in range(x0, x1, 6):
            bx, by = x - dx, y - dy
            if 0 <= bx < b.w and 0 <= by < b.h:
                s += pc.delta(a.get(x, y), b.get(bx, by))
            else:
                s += 255
    return s


def halve(img):
    out = pc.Img(img.w // 2, img.h // 2)
    for y in range(out.h):
        for x in range(out.w):
            out.put(x, y, img.get(x * 2, y * 2))
    return out


def one(ref_path, cand_path, sbs):
    ref = pc.Img.load(ref_path)
    cand = pc.Img.load(cand_path, ground=ref.corner())
    bg_r, bg_c = ref.get(ref.w // 2, INSET), cand.get(cand.w // 2, INSET)
    br, bc = content_box(ref, bg_r), content_box(cand, bg_c)
    dx = dy = 0
    if br and bc:
        dx, dy = br[0] - bc[0], br[1] - bc[1]
        best = None
        for ddy in range(-6, 7, 2):
            for ddx in range(-6, 7, 2):
                s = score(ref, cand, dx + ddx, dy + ddy, br)
                if best is None or s < best[0]:
                    best = (s, dx + ddx, dy + ddy)
        _, dx, dy = best
        for ddy in (-1, 0, 1):
            for ddx in (-1, 0, 1):
                s = score(ref, cand, dx + ddx, dy + ddy, br)
                if s < best[0]:
                    best = (s, dx + ddx, dy + ddy)
        _, dx, dy = best
    moved = shifted(cand, ref.w, ref.h, dx, dy, ref.corner())
    heat = pc.Img(ref.w, ref.h)
    res, a, b = pc.compare(ref, moved, heat=heat, loose=24)
    halve(pc.triple(a, b, heat)).save(sbs)
    res["offset"] = [dx, dy]
    res["sbs"] = sbs
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--wave", required=True)
    ap.add_argument("--ref", required=True)
    ap.add_argument("--cand", required=True)
    ap.add_argument("--out", default="shots/parity")
    ap.add_argument("--only")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    rows = {}
    for slug in WAVES[a.wave]:
        if a.only and slug != a.only:
            continue
        for theme in ("light", "dark"):
            ref = os.path.join(a.ref, slug, f"{theme}-neutral", "preview.png")
            cand = os.path.join(a.cand, f"px-{slug}-{theme}.png")
            if not (os.path.exists(ref) and os.path.exists(cand)):
                print(f"{slug} {theme}: missing {'reference' if not os.path.exists(ref) else 'candidate'}")
                continue
            r = one(ref, cand, os.path.join(a.out, f"{slug}-{theme}.png"))
            rows.setdefault(slug, {})[theme] = r
            print(f"{slug:24} {theme:5} changed>24: {r['changed_pct']['t24']:6.2f} %  rmse {r['rmse']:6.2f}  offset {r['offset']}")
    if a.json:
        with open(a.json, "w") as f:
            json.dump(rows, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
