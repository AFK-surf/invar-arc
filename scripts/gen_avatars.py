#!/usr/bin/env python3
"""Fit the sample glass portraits to N x N colour grids (12 by default).

Each portrait is drawn as an N x N grid upscaled with Catmull-Rom (the same filter
`arc_parts` uses at run time), clipped to a circle, under one glass layer shared by
every portrait: concentric rings whose grey and alpha are fitted here too.

    python3 scripts/gen_avatars.py --src <dir of <slug>-96.webp> [--report]

writes packages/arc_parts/src/avatar_gen.pion. The source pictures are not kept in
the repository.

    python3 scripts/gen_avatars.py --src <dir> --add <slug> [--report]

fits one more portrait under the glass already in that file and appends it, leaving
every other line as it is.
"""
import argparse, pathlib, re
import numpy as np
from PIL import Image

import os
N = int(os.environ.get("AVATAR_GRID", "12"))
UP = 112          # run-time upscale (36 pt at 3x)
SHEEN = 32        # the shared sheen's grid
RINGS = 16        # shared glass rings, outermost first
CORE = 0.70       # radius (of 1) inside which the grid alone is fitted
PEOPLE = ["diane-foster", "nathan-cole", "jasmine-brooks", "daniel-kim", "chloe-nguyen",
          "emma-collins", "marcus-johnson", "sofia-ramirez", "ava-mitchell", "hannah-walsh", "tyler-hayes",
          "ryan-sullivan", "andre-williams", "jordan-reyes", "olivia-bennett", "mateo-alvarez"]


def cubic(t):
    t = abs(t)
    if t < 1: return 1.5 * t**3 - 2.5 * t**2 + 1
    if t < 2: return -0.5 * t**3 + 2.5 * t**2 - 4 * t + 2
    return 0.0


def weights(n_out, n_in=N):
    w = np.zeros((n_out, n_in))
    for o in range(n_out):
        s = (o + 0.5) * n_in / n_out - 0.5
        b = int(np.floor(s))
        for k in range(b - 1, b + 3):
            w[o, min(max(k, 0), n_in - 1)] += cubic(s - k)
    return w


def radius(n):
    c = (np.arange(n) + 0.5) / n * 2 - 1
    x, y = np.meshgrid(c, c)
    return np.sqrt(x * x + y * y)


def ring_masks(n):
    r = radius(n)
    edges = np.linspace(1.0, CORE, RINGS + 1)
    return [(r <= edges[i]) & (r > edges[i + 1]) for i in range(RINGS)], edges


LAM = 0.002       # smoothness between neighbouring cells


def fit_grid(img, lam=LAM, core=CORE):
    n = img.shape[0]
    w = weights(n)
    a = np.einsum('yi,xj->yxij', w, w).reshape(n * n, N * N)
    m = (radius(n) < core).reshape(-1)
    # smoothness keeps cells outside the circle tame
    lap = []
    for i in range(N):
        for j in range(N):
            for di, dj in ((0, 1), (1, 0)):
                if i + di < N and j + dj < N:
                    row = np.zeros(N * N); row[i * N + j] = 1; row[(i + di) * N + j + dj] = -1
                    lap.append(row)
    lap = np.array(lap) * lam * np.sqrt(m.sum())
    out = np.zeros((N * N, 3))
    for c in range(3):
        aa = np.vstack([a[m], lap]); bb = np.concatenate([img.reshape(-1, 3)[m, c], np.zeros(len(lap))])
        out[:, c] = np.linalg.lstsq(aa, bb, rcond=None)[0]
    return np.clip(np.round(out), 0, 255).astype(int).reshape(N, N, 3)


def upscale(grid, n):
    w = weights(n)
    return np.clip(np.einsum('yi,ijc,xj->yxc', w, grid.astype(float), w), 0, 255)


def fit_rings(srcs, grids, direct=False):
    n = srcs[0].shape[0]
    masks, edges = ring_masks(n)
    rings = []
    for mk in masks:
        up = np.concatenate([(g if direct else upscale(g, n))[mk].reshape(-1) for g in grids])
        orig = np.concatenate([s[mk].reshape(-1) for s in srcs])
        best = None
        for grey in (0, 255):
            # orig = up * (1 - a) + grey * a, least squares in a
            d = grey - up
            a = float(np.clip(np.dot(orig - up, d) / max(np.dot(d, d), 1e-9), 0.0, 1.0))
            err = float(np.mean((up + a * d - orig) ** 2))
            if best is None or err < best[0]:
                best = (err, round(a, 3), grey)
        rings.append(best[1:])
    return rings, edges


def compose(grid, rings, edges, n, sheen=None):
    img = upscale(grid, n)
    if sheen is not None:
        a, c = sheen_maps(sheen, n)
        img = img * (1 - a[..., None]) + (a * c)[..., None]
    masks = [(radius(n) <= edges[i]) & (radius(n) > edges[i + 1]) for i in range(RINGS)]
    for (a, g), mk in zip(rings, masks):
        img[mk] = img[mk] * (1 - a) + g * a
    return img


def upscale1(grid, n):
    w = weights(n, grid.shape[0])
    return np.einsum('yi,ij,xj->yx', w, grid.astype(float), w)


def sheen_maps(sheen, n):
    a = np.clip(upscale1(sheen[0], n), 0, 255) / 255.0
    c = np.clip(upscale1(sheen[1], n), 0, 255)
    return a, c


def fit_sheen(srcs, grids, rings, edges):
    """One soft light and shade over every portrait: per pixel, orig = up * (1 - a) + a * c across all of them,
    then each map fitted to a SHEEN x SHEEN grid."""
    n = srcs[0].shape[0]
    under = [unveil(s, rings, edges) for s in srcs]
    ups = np.stack([upscale(g, n) for g in grids])          # p, y, x, 3
    org = np.stack(under)
    u = ups.transpose(1, 2, 0, 3).reshape(n, n, -1)
    o = org.transpose(1, 2, 0, 3).reshape(n, n, -1)
    um = u.mean(-1, keepdims=True); om = o.mean(-1, keepdims=True)
    slope = ((u - um) * (o - om)).sum(-1) / np.maximum(((u - um) ** 2).sum(-1), 1e-6)
    a = np.clip(1 - slope, 0, 0.9)
    k = (om[..., 0] - slope * um[..., 0])
    c = np.where(a > 1e-3, k / np.maximum(a, 1e-3), 0)
    c = np.clip(c, 0, 255)
    disk = radius(n) < 1.0
    w = weights(n, SHEEN)
    basis = np.einsum('yi,xj->yxij', w, w).reshape(n * n, SHEEN * SHEEN)[disk.reshape(-1)]
    out = []
    for m in (a * 255, c):
        out.append(np.clip(np.round(np.linalg.lstsq(basis, m[disk], rcond=None)[0]), 0, 255).astype(int).reshape(SHEEN, SHEEN))
    return out


def unsheen(img, sheen):
    a, c = sheen_maps(sheen, img.shape[0])
    return np.clip((img - (a * c)[..., None]) / np.maximum(1 - a, 0.1)[..., None], 0, 255)


def unveil(img, rings, edges):
    """The picture as it would be under no rings (inverse of compose's ring step)."""
    n = img.shape[0]
    out = img.copy()
    r = radius(n)
    for i, (a, g) in enumerate(rings):
        mk = (r <= edges[i]) & (r > edges[i + 1])
        out[mk] = (img[mk] - g * a) / max(1 - a, 0.05)
    return np.clip(out, 0, 255)


def load(src, slug):
    return np.array(Image.open(f"{src}/{slug}-96.webp").convert('RGB')).astype(float)


def grid_line(slug, grid):
    cells = ", ".join(f"0x{r:02X}{g:02X}{b:02X}" for r, g, b in grid.reshape(-1, 3))
    return f'  ("{slug}", [{cells}]),'


def report(slug, src, grid, rings, edges, sheen):
    m = radius(96) < 0.98
    d = np.abs(compose(grid, rings, edges, 96, sheen) - src)[m]
    print(f"{slug}: mean {d.mean():.1f} p95 {np.percentile(d, 95):.1f} (0-255)")


def add(o):
    """Fits one portrait under the rings and sheen the file already has."""
    out = pathlib.Path(o.out)
    text = out.read_text()
    if f'("{o.add}",' in text:
        raise SystemExit(f"{o.add} is already there")
    head, rest = text.split("let avatar_rings", 1)
    ring_text, sheen_text = rest.split("let avatar_sheen", 1)
    rows = re.findall(r"\(([\d.]+), ([\d.]+), ([\d.]+), (\d+)\)", ring_text)
    rings = [(float(a), int(g)) for _, _, a, g in rows]
    edges = [float(rows[0][0])] + [float(row[1]) for row in rows]
    cells = np.array([int(c, 16) for c in re.findall(r"0x([0-9A-F]{4})\b", sheen_text)]).reshape(SHEEN, SHEEN)
    sheen = [cells >> 8, cells & 0xFF]
    src = load(o.src, o.add)
    grid = fit_grid(unsheen(unveil(src, rings, edges), sheen), core=0.99)
    grids, after = head.split("\n]\n", 1)
    out.write_text(grids + "\n" + grid_line(o.add, grid) + "\n]\n" + after + "let avatar_rings" + rest)
    if o.report:
        report(o.add, src, grid, rings, edges, sheen)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--out', default=str(pathlib.Path(__file__).resolve().parent.parent / 'packages/arc_parts/src/avatar_gen.pion'))
    ap.add_argument('--add', metavar='SLUG', help='fit this portrait alone and append it')
    ap.add_argument('--report', action='store_true')
    o = ap.parse_args()
    if o.add:
        return add(o)
    srcs = [load(o.src, p) for p in PEOPLE]
    grids = [fit_grid(s) for s in srcs]
    rings, edges = fit_rings(srcs, grids)
    # refit the grids under the rings, the rings over the new grids
    sheen = None
    for _ in range(4):
        grids = [fit_grid(unveil(s, rings, edges) if sheen is None else unsheen(unveil(s, rings, edges), sheen), core=0.99) for s in srcs]
        sheen = fit_sheen(srcs, grids, rings, edges)
        rings, edges = fit_rings(srcs, [np.clip(compose(g, [], edges, 96, sheen), 0, 255) for g in grids], direct=True)
    lines = ["// Generated by scripts/gen_avatars.py: do not edit.", "",
             f"/// Sample portraits: a {N}x{N} grid of 0xRRGGBB cells each, row by row.",
             "let avatar_grids : Array[(String, FixedArray[Int])] = ["]
    for p, g in zip(PEOPLE, grids):
        lines.append(grid_line(p, g))
    lines += ["]", "", "/// The shared glass rings, outermost first: (outer and inner radius of 1, alpha, grey).",
              "let avatar_rings : Array[(Double, Double, Double, Int)] = ["]
    for i, (a, g) in enumerate(rings):
        lines.append(f"  ({edges[i]:.4f}, {edges[i + 1]:.4f}, {a}, {g}),")
    lines += ["]", "", f"/// The shared sheen: {SHEEN}x{SHEEN} cells of (alpha << 8 | grey), row by row.",
              "let avatar_sheen : FixedArray[Int] = ["]
    cells = [f"0x{int(a):02X}{int(c):02X}" for a, c in zip(sheen[0].reshape(-1), sheen[1].reshape(-1))]
    for i in range(0, len(cells), SHEEN):
        lines.append("  " + ", ".join(cells[i:i + SHEEN]) + ",")
    lines += ["]", ""]
    pathlib.Path(o.out).write_text("\n".join(lines))
    if o.report:
        for p, s, g in zip(PEOPLE, srcs, grids):
            report(p, s, g, rings, edges, sheen)
        print("rings", rings)


if __name__ == '__main__':
    main()
