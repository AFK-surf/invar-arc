#!/usr/bin/env python3
"""Verify side-by-side comparison videos have synced motion onset, enough motion, and matching keyframe structure.

Standard library only (plus ffmpeg/ffprobe on PATH). Reuses pixel_compare.Img/encode_png so CI needs no Pillow.

Checks every *.mp4 in the target directory (or explicitly passed files):
  - Splits frame width in half (left = reference, right = candidate), skipping a 4px center divider.
  - Finds L_first_change_frame and R_first_change_frame (first frame differing from frame 0).
  - Counts L_motion_frames and R_motion_frames (consecutive frame pairs with visible motion).
  - At keyframes (25%, 50%, 75%, 100% of clip), computes:
      * non-background content bbox height_ratio = min(lh, rh) / max(lh, rh) (or 1.0 when both empty)
      * downscaled grayscale Pearson correlation (`corr`) between left and right content crops
      * downscaled grayscale mean |diff| > 24/255 percentage (`diff24`)
  - Asserts:
      |L_first_change_frame - R_first_change_frame| <= max_onset_diff (default 2)
      L_motion_frames >= min_motion (default 3)
      R_motion_frames >= min_motion (default 3)
      min(height_ratio) >= min_height_ratio (default 0.72)
      min(corr) >= min_corr (default 0.45)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixel_compare import Img  # noqa: E402


def _rgb_to_gray(px: bytearray, w: int, h: int) -> bytearray:
    """Convert RGB bytearray to 8-bit Rec.601 luma bytearray."""
    n = w * h
    out = bytearray(n)
    mv = memoryview(px)
    r = mv[0::3]
    g = mv[1::3]
    b = mv[2::3]
    for i in range(n):
        out[i] = (r[i] * 299 + g[i] * 587 + b[i] * 114 + 500) // 1000
    return out


def _crop_img(im: Img, box: tuple[int, int, int, int]) -> Img:
    x0, y0, x1, y1 = box
    x0 = max(0, min(im.w, int(x0)))
    y0 = max(0, min(im.h, int(y0)))
    x1 = max(x0, min(im.w, int(x1)))
    y1 = max(y0, min(im.h, int(y1)))
    cw = x1 - x0
    ch = y1 - y0
    out = bytearray(cw * ch * 3)
    src_stride = im.w * 3
    dst_stride = cw * 3
    xs = x0 * 3
    for y in range(ch):
        so = (y0 + y) * src_stride + xs
        do = y * dst_stride
        out[do:do + dst_stride] = im.px[so:so + dst_stride]
    return Img(cw, ch, out)


def _resize_box_gray(gray: bytearray | list[float], sw: int, sh: int, dw: int, dh: int) -> list[float]:
    """Area-averaged box downsample of single-channel buffer (sw, sh) -> (dw, dh)."""
    if sw <= 0 or sh <= 0 or dw <= 0 or dh <= 0:
        return []
    # Build integer/float horizontal pass when scaling down cleanly.
    xs_0 = [int(x * sw / dw) for x in range(dw)]
    xs_1 = [max(xs_0[x] + 1, int((x + 1) * sw / dw)) for x in range(dw)]
    ys_0 = [int(y * sh / dh) for y in range(dh)]
    ys_1 = [max(ys_0[y] + 1, int((y + 1) * sh / dh)) for y in range(dh)]
    out = [0.0] * (dw * dh)
    for y in range(dh):
        y0 = ys_0[y]
        y1 = min(sh, ys_1[y])
        ycount = y1 - y0
        row_acc = [0.0] * dw
        for sy in range(y0, y1):
            base = sy * sw
            for x in range(dw):
                x0 = xs_0[x]
                x1 = min(sw, xs_1[x])
                s = 0.0
                for sx in range(x0, x1):
                    s += gray[base + sx]
                row_acc[x] += s / (x1 - x0)
        do = y * dw
        for x in range(dw):
            out[do + x] = row_acc[x] / ycount
    return out


def _resize_bilinear_gray(gray: bytearray, sw: int, sh: int, dw: int, dh: int) -> list[int]:
    """Fast bilinear resample of single-channel bytes (sw, sh) -> (dw, dh) ints."""
    if sw <= 0 or sh <= 0 or dw <= 0 or dh <= 0:
        return []
    if sw == dw and sh == dh:
        return list(gray)
    # Sample at bin centers matching standard graphics bilinear interpolation.
    x_map = []
    for dx in range(dw):
        fx = (dx + 0.5) * sw / dw - 0.5
        if fx < 0.0:
            fx = 0.0
        elif fx > sw - 1:
            fx = float(sw - 1)
        x0 = int(fx)
        x1 = min(sw - 1, x0 + 1)
        x_map.append((x0, x1, fx - x0))
    out = [0] * (dw * dh)
    for dy in range(dh):
        fy = (dy + 0.5) * sh / dh - 0.5
        if fy < 0.0:
            fy = 0.0
        elif fy > sh - 1:
            fy = float(sh - 1)
        y0 = int(fy)
        y1 = min(sh - 1, y0 + 1)
        wy = fy - y0
        iwy = 1.0 - wy
        b0 = y0 * sw
        b1 = y1 * sw
        do = dy * dw
        for dx, (x0, x1, wx) in enumerate(x_map):
            iwx = 1.0 - wx
            top = gray[b0 + x0] * iwx + gray[b0 + x1] * wx
            bot = gray[b1 + x0] * iwx + gray[b1 + x1] * wx
            out[do + dx] = int(top * iwy + bot * wy + 0.5)
    return out


def _box_blur_3x3(vals: list[float], w: int, h: int) -> list[float]:
    """Separable 3-tap [1, 2, 1]/4 smoothing pass."""
    tmp = [0.0] * (w * h)
    for y in range(h):
        row = y * w
        for x in range(w):
            xl = x - 1 if x > 0 else 0
            xr = x + 1 if x + 1 < w else w - 1
            tmp[row + x] = (vals[row + xl] + 2.0 * vals[row + x] + vals[row + xr]) * 0.25
    out = [0.0] * (w * h)
    for y in range(h):
        yl = (y - 1 if y > 0 else 0) * w
        yc = y * w
        yr = (y + 1 if y + 1 < h else h - 1) * w
        for x in range(w):
            out[yc + x] = (tmp[yl + x] + 2.0 * tmp[yc + x] + tmp[yr + x]) * 0.25
    return out


def _median_corner_bg(im: Img) -> tuple[int, int, int]:
    """Estimate background RGB from median of 4 inset corner samples."""
    w, h = im.w, im.h
    m = min(8, max(0, w // 25), max(0, h // 25))
    pts = [
        (m, m),
        (max(0, w - 1 - m), m),
        (m, max(0, h - 1 - m)),
        (max(0, w - 1 - m), max(0, h - 1 - m)),
    ]
    pxs = [im.get(x, y) for x, y in pts]
    rs = sorted(p[0] for p in pxs)
    gs = sorted(p[1] for p in pxs)
    bs = sorted(p[2] for p in pxs)
    return (rs[1], gs[1], bs[1])


def content_bbox(im: Img, bg_tol: int = 24) -> tuple[int, int, int, int] | None:
    """Find the tallest contiguous non-background band, ignoring 2px edges and detached badges."""
    w, h = im.w, im.h
    if w <= 4 or h <= 4:
        inner = im
        ox, oy = 0, 0
    else:
        inner = _crop_img(im, (2, 2, w - 2, h - 2))
        ox, oy = 2, 2
    iw, ih = inner.w, inner.h
    bg_r, bg_g, bg_b = _median_corner_bg(inner)
    px = inner.px
    stride = iw * 3
    # Row projection: count non-background pixels per row; require mean mask >= 1/255 (same as BOX->1px >= 1).
    min_hits = max(1, (iw + 254) // 255)
    active_rows: list[int] = []
    # Stride sampling only across ultra-wide rows is avoided; direct integer loop is fast on 4 keyframes.
    for y in range(ih):
        row_off = y * stride
        hits = 0
        for o in range(row_off, row_off + stride, 3):
            if (
                abs(px[o] - bg_r) > bg_tol
                or abs(px[o + 1] - bg_g) > bg_tol
                or abs(px[o + 2] - bg_b) > bg_tol
            ):
                hits += 1
                if hits >= min_hits:
                    active_rows.append(y)
                    break
    if not active_rows:
        return None
    gap_merge = max(96, ih // 8)
    bands: list[tuple[int, int]] = []
    start = prev = active_rows[0]
    for y in active_rows[1:]:
        if y - prev <= gap_merge:
            prev = y
        else:
            bands.append((start, prev + 1))
            start = prev = y
    bands.append((start, prev + 1))
    y0, y1 = max(bands, key=lambda b: b[1] - b[0])
    x_min = iw
    x_max = -1
    for y in range(y0, y1):
        row_off = y * stride
        for x in range(iw):
            o = row_off + x * 3
            if (
                abs(px[o] - bg_r) > bg_tol
                or abs(px[o + 1] - bg_g) > bg_tol
                or abs(px[o + 2] - bg_b) > bg_tol
            ):
                if x < x_min:
                    x_min = x
                break
        for x in range(iw - 1, -1, -1):
            o = row_off + x * 3
            if (
                abs(px[o] - bg_r) > bg_tol
                or abs(px[o + 1] - bg_g) > bg_tol
                or abs(px[o + 2] - bg_b) > bg_tol
            ):
                if x > x_max:
                    x_max = x
                break
    if x_max < 0:
        return None
    return (x_min + ox, y0 + oy, x_max + 1 + ox, y1 + oy)


def content_bbox_height(im: Img, bg_tol: int = 24) -> int:
    """Estimate non-background content bounding-box height."""
    bb = content_bbox(im, bg_tol=bg_tol)
    if bb is None:
        return 0
    return max(0, bb[3] - bb[1])


def grayscale_corr_and_diff24(
    left_img: Img,
    right_img: Img,
    left_bbox: tuple[int, int, int, int] | None = None,
    right_bbox: tuple[int, int, int, int] | None = None,
) -> tuple[float, float]:
    """Return (coarse_pearson_corr, diff24_pct) on smoothed downscaled halves/content crops."""
    dw = min(left_img.w, right_img.w, 160)
    dh = min(left_img.h, right_img.h, 160)
    lg_full = _rgb_to_gray(left_img.px, left_img.w, left_img.h)
    rg_full = _rgb_to_gray(right_img.px, right_img.w, right_img.h)
    la_d = _resize_bilinear_gray(lg_full, left_img.w, left_img.h, max(1, dw), max(1, dh))
    ra_d = _resize_bilinear_gray(rg_full, right_img.w, right_img.h, max(1, dw), max(1, dh))
    n_d = len(la_d)
    diff24 = (sum(1 for x, y in zip(la_d, ra_d) if abs(x - y) > 24) / n_d * 100.0) if n_d else 0.0

    # Structural correlation compares the main content crops with light smoothing so
    # small text-baseline shifts or wide margins around a tiny control do not dominate.
    lc = _crop_img(left_img, left_bbox) if left_bbox is not None else left_img
    rc = _crop_img(right_img, right_bbox) if right_bbox is not None else right_img
    lcg = _rgb_to_gray(lc.px, lc.w, lc.h)
    rcg = _rgb_to_gray(rc.px, rc.w, rc.h)
    mid_w, mid_h = min(lc.w, 64), min(lc.h, 64)
    if mid_w > 0 and mid_h > 0:
        lm = _box_blur_3x3(_resize_box_gray(lcg, lc.w, lc.h, mid_w, mid_h), mid_w, mid_h)
        rm = _box_blur_3x3(_resize_box_gray(rcg, rc.w, rc.h, mid_w, mid_h), mid_w, mid_h)
        la = _resize_box_gray(lm, mid_w, mid_h, 32, 32)
        ra = _resize_box_gray(rm, mid_w, mid_h, 32, 32)
    else:
        la = []
        ra = []
    n = len(la)
    if n == 0:
        return 1.0, diff24
    ml = sum(la) / n
    mr = sum(ra) / n
    num = 0.0
    dl = 0.0
    dr = 0.0
    for x, y in zip(la, ra):
        dx = x - ml
        dy = y - mr
        num += dx * dy
        dl += dx * dx
        dr += dy * dy
    denom = math.sqrt(dl * dr)
    if denom < 1e-9:
        corr = 1.0 if abs(ml - mr) <= 12.0 else 0.0
    else:
        corr = max(-1.0, min(1.0, num / denom))
    return corr, diff24


def keyframe_indices(n_frames: int) -> list[tuple[int, int]]:
    """Return deduplicated (pct, frame_index) pairs for 25%, 50%, 75%, 100%."""
    if n_frames <= 0:
        return []
    out: list[tuple[int, int]] = []
    seen: set[int] = set()
    for pct in (25, 50, 75, 100):
        idx = min(n_frames - 1, max(0, round((n_frames - 1) * (pct / 100.0))))
        if idx not in seen:
            seen.add(idx)
            out.append((pct, idx))
    return out


def _probe_video_size(mp4_path: str) -> tuple[int, int]:
    proc = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height",
            "-of",
            "json",
            mp4_path,
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    info = json.loads(proc.stdout.decode("utf-8"))
    stream = info["streams"][0]
    return int(stream["width"]), int(stream["height"])


def _inset_corner_median_gray(buf: bytes | bytearray | list[int], w: int, h: int) -> int:
    """Estimate grayscale background from the median of 4 inset corner samples."""
    m = min(8, max(0, w // 25), max(0, h // 25))
    pts = [
        (m, m),
        (max(0, w - 1 - m), m),
        (m, max(0, h - 1 - m)),
        (max(0, w - 1 - m), max(0, h - 1 - m)),
    ]
    vals = sorted(buf[y * w + x] for x, y in pts)
    return vals[1]


def _foreground_centroid(
    buf: bytes | bytearray | list[int],
    w: int,
    h: int,
    bg: int,
    tol: int,
) -> tuple[float, float] | None:
    """Compute centroid of pixels differing from `bg` by more than `tol` in the full half canvas."""
    sx = 0
    sy = 0
    cnt = 0
    for y in range(h):
        base = y * w
        for x in range(w):
            d = buf[base + x] - bg
            if d > tol or d < -tol:
                sx += x
                sy += y
                cnt += 1
    if cnt == 0:
        return None
    return (sx / cnt, sy / cnt)


def _motion_window_stats(
    l_moved: list[bool],
    r_moved: list[bool],
    min_motion_window: int,
) -> tuple[int, float | None, int]:
    """Measure candidate active ratio and max freeze length inside reference continuous-motion windows."""
    n = min(len(l_moved), len(r_moved))
    total_win = 0
    total_active = 0
    worst_freeze = 0
    i = 0
    while i < n:
        if not l_moved[i]:
            i += 1
            continue
        start = i
        while i < n and l_moved[i]:
            i += 1
        length = i - start
        if length < min_motion_window:
            continue
        total_win += length
        cur_freeze = 0
        for k in range(start, i):
            if r_moved[k]:
                total_active += 1
                cur_freeze = 0
            else:
                cur_freeze += 1
                if cur_freeze > worst_freeze:
                    worst_freeze = cur_freeze
    if total_win == 0:
        return 0, None, 0
    return total_win, total_active / total_win, worst_freeze


def _changed_centroid(
    prev: bytes | bytearray | list[int],
    curr: bytes | bytearray | list[int],
    w: int,
    h: int,
    delta_thresh: int,
    min_px: float,
) -> tuple[float, float, float, float] | None:
    """Compute (cx, cy, norm_spread_x, norm_spread_y) of pixels changing by at least `delta_thresh`."""
    sx = 0
    sy = 0
    sxx = 0
    syy = 0
    cnt = 0
    for y in range(h):
        base = y * w
        yy = y * y
        for x in range(w):
            d = curr[base + x] - prev[base + x]
            if d >= delta_thresh or d <= -delta_thresh:
                sx += x
                sy += y
                sxx += x * x
                syy += yy
                cnt += 1
    if cnt == 0 or cnt <= min_px:
        return None
    cx = sx / cnt
    cy = sy / cnt
    spread_x = math.sqrt(max(0.0, sxx / cnt - cx * cx)) / max(1, w)
    spread_y = math.sqrt(max(0.0, syy / cnt - cy * cy)) / max(1, h)
    return (cx, cy, spread_x, spread_y)


def _motion_delta_4d(
    a: tuple[float, ...],
    b: tuple[float, ...],
    w: int,
    h: int,
) -> tuple[float, float, float, float]:
    dx = (a[0] - b[0]) / w
    dy = (a[1] - b[1]) / h
    dsx = (a[2] - b[2]) if len(a) >= 4 and len(b) >= 4 else 0.0
    dsy = (a[3] - b[3]) if len(a) >= 4 and len(b) >= 4 else 0.0
    return (dx, dy, dsx, dsy)


def _displacement_cos_stats(
    l_centroids: list[tuple[float, ...] | None],
    r_centroids: list[tuple[float, ...] | None],
    half_w_l: int,
    half_w_r: int,
    half_h: int,
    min_disp: float,
) -> tuple[float | None, float | None]:
    """Return (endpoint_cos, mean_trajectory_cos) over 4D (cx, cy, spread_x, spread_y) deltas from first paired frame."""
    n = min(len(l_centroids), len(r_centroids))
    t0: int | None = None
    for t in range(n):
        if l_centroids[t] is not None and r_centroids[t] is not None:
            t0 = t
            break
    if t0 is None or t0 >= n - 1:
        return None, None
    l0 = l_centroids[t0]
    r0 = r_centroids[t0]
    assert l0 is not None and r0 is not None
    wl = max(1, half_w_l)
    wr = max(1, half_w_r)
    hh = max(1, half_h)
    cos_vals: list[float] = []
    end_cos: float | None = None
    for t in range(t0 + 1, n):
        lc = l_centroids[t]
        rc = r_centroids[t]
        if lc is None or rc is None:
            continue
        ldx, ldy, ldsx, ldsy = _motion_delta_4d(lc, l0, wl, hh)
        rdx, rdy, rdsx, rdsy = _motion_delta_4d(rc, r0, wr, hh)
        lm = math.sqrt(ldx * ldx + ldy * ldy + ldsx * ldsx + ldsy * ldsy)
        rm = math.sqrt(rdx * rdx + rdy * rdy + rdsx * rdsx + rdsy * rdsy)
        if lm >= min_disp and rm >= min_disp:
            dot = ldx * rdx + ldy * rdy + ldsx * rdsx + ldsy * rdsy
            c = max(-1.0, min(1.0, dot / (lm * rm)))
            cos_vals.append(c)
            end_cos = c
    mean_cos = (sum(cos_vals) / len(cos_vals)) if cos_vals else None
    return end_cos, mean_cos


def _displacement_undetermined(
    l_centroids: list[tuple[float, ...] | None],
    r_centroids: list[tuple[float, ...] | None],
    half_w_l: int,
    half_w_r: int,
    half_h: int,
    min_disp: float,
) -> bool:
    """True when at least one side shows significant 4D motion signature change yet no paired cosine could be formed."""
    wl = max(1, half_w_l)
    wr = max(1, half_w_r)
    hh = max(1, half_h)

    def max_span(seq: list[tuple[float, ...] | None], w: int) -> float:
        first = next((c for c in seq if c is not None), None)
        if first is None:
            return 0.0
        best = 0.0
        for c in seq:
            if c is None:
                continue
            dx, dy, dsx, dsy = _motion_delta_4d(c, first, w, hh)
            m = math.sqrt(dx * dx + dy * dy + dsx * dsx + dsy * dsy)
            if m > best:
                best = m
        return best

    return max(max_span(l_centroids, wl), max_span(r_centroids, wr)) >= min_disp


def _stream_motion_details(
    mp4_path: str,
    full_w: int,
    full_h: int,
    delta_thresh: int,
    area_pct: float,
    bg_tol: int = 24,
) -> tuple[
    int,
    int | None,
    int,
    int | None,
    int,
    list[bool],
    list[bool],
    list[tuple[float, float] | None],
    list[tuple[float, float] | None],
    int,
    int,
    int,
]:
    """Stream downscaled grayscale frames from ffmpeg, collecting motion sequences and centroids."""
    hw = full_w // 2
    lw_full = max(1, hw - 2)
    rx0_full = min(full_w - 1, hw + 2)
    sh = max(1, full_h // 2)
    sw_tot = max(2, full_w // 2)
    l_end = max(1, (lw_full * sw_tot) // full_w)
    r_start = min(sw_tot - 1, (rx0_full * sw_tot) // full_w)
    actual_lw = l_end
    actual_rw = max(1, sw_tot - r_start)
    frame_bytes = sw_tot * sh
    min_px_l = actual_lw * sh * (area_pct / 100.0)
    min_px_r = actual_rw * sh * (area_pct / 100.0)

    with tempfile.TemporaryFile() as stderr_file:
        proc = subprocess.Popen(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                mp4_path,
                "-vf",
                f"scale={sw_tot}:{sh}:flags=bilinear",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "gray",
                "-",
            ],
            stdout=subprocess.PIPE,
            stderr=stderr_file,
        )
        assert proc.stdout is not None
        n_frames = 0
        l0: bytearray | None = None
        r0: bytearray | None = None
        lp: bytearray | None = None
        rp: bytearray | None = None
        l_first: int | None = None
        r_first: int | None = None
        l_mot = 0
        r_mot = 0
        l_moved_seq: list[bool] = []
        r_moved_seq: list[bool] = []
        l_centroids: list[tuple[float, float] | None] = []
        r_centroids: list[tuple[float, float] | None] = []

        def extract_halves(buf: bytes) -> tuple[bytearray, bytearray]:
            lb = bytearray(actual_lw * sh)
            rb = bytearray(actual_rw * sh)
            for y in range(sh):
                so = y * sw_tot
                lb[y * actual_lw:(y + 1) * actual_lw] = buf[so:so + actual_lw]
                rb[y * actual_rw:(y + 1) * actual_rw] = buf[so + r_start:so + r_start + actual_rw]
            return lb, rb

        def count_changed(a: bytearray, b: bytearray, limit: float) -> bool:
            hits = 0
            for x, y in zip(a, b):
                d = x - y
                if d >= delta_thresh or d <= -delta_thresh:
                    hits += 1
                    if hits > limit:
                        return True
            return False

        try:
            while True:
                buf = proc.stdout.read(frame_bytes)
                if not buf:
                    break
                if len(buf) < frame_bytes:
                    raise RuntimeError(f"truncated grayscale frame {n_frames}: got {len(buf)}/{frame_bytes} bytes")
                lb, rb = extract_halves(buf)
                if n_frames == 0:
                    l0 = lp = lb
                    r0 = rp = rb
                    l_centroids.append(None)
                    r_centroids.append(None)
                else:
                    assert l0 is not None and r0 is not None and lp is not None and rp is not None
                    if l_first is None and count_changed(l0, lb, min_px_l):
                        l_first = n_frames
                    if r_first is None and count_changed(r0, rb, min_px_r):
                        r_first = n_frames
                    lm = count_changed(lp, lb, min_px_l)
                    rm = count_changed(rp, rb, min_px_r)
                    l_moved_seq.append(lm)
                    r_moved_seq.append(rm)
                    if lm:
                        l_mot += 1
                    if rm:
                        r_mot += 1
                    l_centroids.append(_changed_centroid(lp, lb, actual_lw, sh, delta_thresh, min_px_l) if lm else None)
                    r_centroids.append(_changed_centroid(rp, rb, actual_rw, sh, delta_thresh, min_px_r) if rm else None)
                    lp, rp = lb, rb
                n_frames += 1
        finally:
            proc.stdout.close()
            rc = proc.wait()
            stderr_file.seek(0)
            stderr_data = stderr_file.read().decode("utf-8", errors="replace").strip()
    if rc != 0:
        detail = f": {stderr_data}" if stderr_data else ""
        raise RuntimeError(f"ffmpeg motion analysis exited with {rc}{detail}")
    return (
        n_frames,
        l_first,
        l_mot,
        r_first,
        r_mot,
        l_moved_seq,
        r_moved_seq,
        l_centroids,
        r_centroids,
        actual_lw,
        actual_rw,
        sh,
    )


def _stream_motion_analysis(
    mp4_path: str,
    full_w: int,
    full_h: int,
    delta_thresh: int,
    area_pct: float,
) -> tuple[int, int | None, int, int | None, int]:
    """Stream downscaled grayscale frames from ffmpeg to compute frame count, onset, and motion frames."""
    res = _stream_motion_details(mp4_path, full_w, full_h, delta_thresh=delta_thresh, area_pct=area_pct)
    return res[0], res[1], res[2], res[3], res[4]


def _extract_rgb_frames(mp4_path: str, w: int, h: int, indices: list[int]) -> dict[int, Img]:
    """Decode only the requested full-resolution frame indices as RGB Img objects."""
    if not indices:
        return {}
    uniq = sorted(set(indices))
    expr = "+".join(f"eq(n\\,{i})" for i in uniq)
    frame_bytes = w * h * 3
    with tempfile.TemporaryFile() as stderr_file:
        proc = subprocess.Popen(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                mp4_path,
                "-vf",
                f"select='{expr}'",
                "-fps_mode",
                "passthrough",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-",
            ],
            stdout=subprocess.PIPE,
            stderr=stderr_file,
        )
        assert proc.stdout is not None
        out: dict[int, Img] = {}
        try:
            for idx in uniq:
                buf = proc.stdout.read(frame_bytes)
                if not buf:
                    break
                if len(buf) < frame_bytes:
                    raise RuntimeError(f"truncated RGB keyframe {idx}: got {len(buf)}/{frame_bytes} bytes")
                out[idx] = Img(w, h, bytearray(buf))
        finally:
            proc.stdout.close()
            rc = proc.wait()
            stderr_file.seek(0)
            stderr_data = stderr_file.read().decode("utf-8", errors="replace").strip()
    if rc != 0:
        detail = f": {stderr_data}" if stderr_data else ""
        raise RuntimeError(f"ffmpeg keyframe extraction exited with {rc}{detail}")
    missing = [idx for idx in uniq if idx not in out]
    if missing:
        raise RuntimeError(f"missing keyframes: {missing}")
    return out


def analyze_structure(left_imgs: list[Img], right_imgs: list[Img], bg_tol: int = 24) -> list[dict]:
    """Compare content-box height ratio, correlation, and diff24 across 25/50/75/100% keyframes."""
    n = min(len(left_imgs), len(right_imgs))
    rows: list[dict] = []
    for pct, idx in keyframe_indices(n):
        li = left_imgs[idx]
        ri = right_imgs[idx]
        lbb = content_bbox(li, bg_tol=bg_tol)
        rbb = content_bbox(ri, bg_tol=bg_tol)
        lh = (lbb[3] - lbb[1]) if lbb is not None else 0
        rh = (rbb[3] - rbb[1]) if rbb is not None else 0
        if lh == 0 and rh == 0:
            hr = 1.0
        elif max(lh, rh) == 0:
            hr = 0.0
        else:
            hr = min(lh, rh) / max(lh, rh)
        corr, diff24 = grayscale_corr_and_diff24(li, ri, left_bbox=lbb, right_bbox=rbb)
        rows.append(
            {
                "pct": pct,
                "frame": idx,
                "L_height": lh,
                "R_height": rh,
                "height_ratio": round(hr, 4),
                "corr": round(corr, 4),
                "diff24": round(diff24, 2),
            }
        )
    return rows


def _evaluate_video_metrics(
    file_label: str,
    w: int,
    h: int,
    n_frames: int,
    l_first: int | None,
    l_mot: int,
    r_first: int | None,
    r_mot: int,
    kfs: list[tuple[int, int]],
    rgb_map: dict[int, Img],
    max_onset_diff: int,
    min_motion: int,
    min_height_ratio: float,
    min_corr: float,
    bg_tol: int,
    *,
    l_moved_seq: list[bool] | None = None,
    r_moved_seq: list[bool] | None = None,
    l_centroids: list[tuple[float, float] | None] | None = None,
    r_centroids: list[tuple[float, float] | None] | None = None,
    half_w_l: int | None = None,
    half_w_r: int | None = None,
    half_h: int | None = None,
    min_active_ratio: float = 0.5,
    max_freeze_frames: int = 5,
    min_motion_window: int = 5,
    min_disp_cos: float = 0.5,
    min_disp: float = 0.015,
) -> dict:
    """Shared structural, motion-sync, direction, and anti-freeze verdict."""
    if n_frames == 0:
        return {
            "file": file_label,
            "ok": False,
            "reasons": ["no frames"],
            "frames": 0,
            "min_height_ratio": 0.0,
            "min_corr": 0.0,
            "max_keyframe_diff24": 0.0,
            "keyframes": [],
        }
    hw = w // 2
    lx1 = max(1, hw - 2)
    rx0 = min(w - 1, hw + 2)
    keyframes: list[dict] = []
    missing_kfs: list[int] = []
    for pct, idx in kfs:
        full_im = rgb_map.get(idx)
        if full_im is None:
            missing_kfs.append(idx)
            continue
        li = _crop_img(full_im, (0, 0, lx1, h))
        ri = _crop_img(full_im, (rx0, 0, w, h))
        lbb = content_bbox(li, bg_tol=bg_tol)
        rbb = content_bbox(ri, bg_tol=bg_tol)
        lh = (lbb[3] - lbb[1]) if lbb is not None else 0
        rh = (rbb[3] - rbb[1]) if rbb is not None else 0
        if lh == 0 and rh == 0:
            hr = 1.0
        elif max(lh, rh) == 0:
            hr = 0.0
        else:
            hr = min(lh, rh) / max(lh, rh)
        corr, diff24 = grayscale_corr_and_diff24(li, ri, left_bbox=lbb, right_bbox=rbb)
        keyframes.append(
            {
                "pct": pct,
                "frame": idx,
                "L_height": lh,
                "R_height": rh,
                "height_ratio": round(hr, 4),
                "corr": round(corr, 4),
                "diff24": round(diff24, 2),
            }
        )

    onset_diff = (l_first - r_first) if (l_first is not None and r_first is not None) else None
    min_hr = min((k["height_ratio"] for k in keyframes), default=0.0)
    min_c = min((k["corr"] for k in keyframes), default=0.0)
    max_d24 = max((k["diff24"] for k in keyframes), default=0.0)

    reasons = []
    if not kfs:
        reasons.append("no keyframes configured")
    if missing_kfs:
        reasons.append(f"missing keyframes: {missing_kfs}")
    if l_first is None or r_first is None:
        reasons.append("missing onset")
    elif abs(onset_diff) > max_onset_diff:
        reasons.append(f"onset drift {onset_diff} > {max_onset_diff}")
    if l_mot < min_motion:
        reasons.append(f"L_motion {l_mot} < {min_motion}")
    if r_mot < min_motion:
        reasons.append(f"R_motion {r_mot} < {min_motion}")
    if keyframes and min_hr < min_height_ratio:
        bad_k = next(k for k in keyframes if k["height_ratio"] == min_hr)
        reasons.append(
            f"height_ratio {min_hr:.2f} < {min_height_ratio:.2f} at {bad_k['pct']}% (L={bad_k['L_height']} R={bad_k['R_height']})"
        )
    if keyframes and min_c < min_corr:
        bad_k = next(k for k in keyframes if k["corr"] == min_c)
        reasons.append(f"corr {min_c:.2f} < {min_corr:.2f} at {bad_k['pct']}%")

    ref_win_frames = 0
    active_ratio: float | None = None
    worst_freeze = 0
    if l_moved_seq is not None and r_moved_seq is not None:
        ref_win_frames, active_ratio, worst_freeze = _motion_window_stats(
            l_moved_seq, r_moved_seq, min_motion_window=min_motion_window
        )
        if ref_win_frames > 0 and active_ratio is not None:
            if active_ratio < min_active_ratio:
                reasons.append(
                    f"active_ratio {active_ratio:.2f} < {min_active_ratio:.2f} in ref motion window ({ref_win_frames}f)"
                )
            if worst_freeze > max_freeze_frames:
                reasons.append(
                    f"max_freeze {worst_freeze} > {max_freeze_frames} in ref motion window ({ref_win_frames}f)"
                )

    disp_end_cos: float | None = None
    disp_traj_cos: float | None = None
    if l_centroids is not None and r_centroids is not None:
        wl = half_w_l if half_w_l is not None else max(1, lx1)
        wr = half_w_r if half_w_r is not None else max(1, w - rx0)
        hh = half_h if half_h is not None else max(1, h)
        disp_end_cos, disp_traj_cos = _displacement_cos_stats(
            l_centroids, r_centroids, wl, wr, hh, min_disp=min_disp
        )
        if disp_end_cos is not None and disp_end_cos < min_disp_cos:
            reasons.append(f"displacement direction mismatch at end: cos={disp_end_cos:.2f} < {min_disp_cos:.2f}")
        elif disp_traj_cos is not None and disp_traj_cos < min_disp_cos:
            reasons.append(f"displacement trajectory mismatch: mean_cos={disp_traj_cos:.2f} < {min_disp_cos:.2f}")
        elif (
            disp_end_cos is None
            and disp_traj_cos is None
            and l_mot >= min_motion
            and r_mot >= min_motion
            and _displacement_undetermined(l_centroids, r_centroids, wl, wr, hh, min_disp=min_disp)
        ):
            reasons.append("displacement direction undetermined while both sides moved")

    return {
        "file": file_label,
        "frames": n_frames,
        "L_first_change_frame": l_first,
        "R_first_change_frame": r_first,
        "onset_diff": onset_diff,
        "L_motion_frames": l_mot,
        "R_motion_frames": r_mot,
        "ref_motion_window_frames": ref_win_frames,
        "active_ratio": round(active_ratio, 4) if active_ratio is not None else None,
        "max_freeze_frames": worst_freeze,
        "disp_end_cos": round(disp_end_cos, 4) if disp_end_cos is not None else None,
        "disp_traj_cos": round(disp_traj_cos, 4) if disp_traj_cos is not None else None,
        "min_height_ratio": round(min_hr, 4),
        "min_corr": round(min_c, 4),
        "max_keyframe_diff24": round(max_d24, 2),
        "keyframes": keyframes,
        "ok": len(reasons) == 0,
        "reasons": reasons,
    }


def check_frames(
    frames: list[Img],
    file_label: str = "<memory>",
    max_onset_diff: int = 2,
    min_motion: int = 3,
    delta_thresh: int = 8,
    area_pct: float = 0.01,
    min_height_ratio: float = 0.72,
    min_corr: float = 0.45,
    bg_tol: int = 24,
    min_active_ratio: float = 0.5,
    max_freeze_frames: int = 5,
    min_motion_window: int = 5,
    min_disp_cos: float = 0.5,
    min_disp: float = 0.015,
) -> dict:
    """Pure-stdlib entry point mirroring check_video() over in-memory RGB Img frames."""
    if not frames:
        return _evaluate_video_metrics(
            file_label, 0, 0, 0, None, 0, None, 0, [], {}, max_onset_diff, min_motion, min_height_ratio, min_corr, bg_tol
        )
    w, h = frames[0].w, frames[0].h
    hw = w // 2
    lw_full = max(1, hw - 2)
    rx0_full = min(w - 1, hw + 2)
    sw_tot = max(2, w // 2)
    sh = max(1, h // 2)
    l_end = max(1, (lw_full * sw_tot) // w)
    r_start = min(sw_tot - 1, (rx0_full * sw_tot) // w)
    actual_lw = l_end
    actual_rw = max(1, sw_tot - r_start)
    min_px_l = actual_lw * sh * (area_pct / 100.0)
    min_px_r = actual_rw * sh * (area_pct / 100.0)

    def count_changed(a: list[int], b: list[int], limit: float) -> bool:
        hits = 0
        for x, y in zip(a, b):
            d = x - y
            if d >= delta_thresh or d <= -delta_thresh:
                hits += 1
                if hits > limit:
                    return True
        return False

    l0: list[int] | None = None
    r0: list[int] | None = None
    lp: list[int] | None = None
    rp: list[int] | None = None
    bg_l = 0
    bg_r = 0
    l_first: int | None = None
    r_first: int | None = None
    l_mot = 0
    r_mot = 0
    l_moved_seq: list[bool] = []
    r_moved_seq: list[bool] = []
    l_centroids: list[tuple[float, float] | None] = []
    r_centroids: list[tuple[float, float] | None] = []

    for n_idx, im in enumerate(frames):
        gray_full = _rgb_to_gray(im.px, w, h)
        scaled = _resize_bilinear_gray(gray_full, w, h, sw_tot, sh)
        lb: list[int] = []
        rb: list[int] = []
        for y in range(sh):
            so = y * sw_tot
            lb.extend(scaled[so:so + actual_lw])
            rb.extend(scaled[so + r_start:so + r_start + actual_rw])
        if n_idx == 0:
            l0 = lp = lb
            r0 = rp = rb
            l_centroids.append(None)
            r_centroids.append(None)
        else:
            assert l0 is not None and r0 is not None and lp is not None and rp is not None
            if l_first is None and count_changed(l0, lb, min_px_l):
                l_first = n_idx
            if r_first is None and count_changed(r0, rb, min_px_r):
                r_first = n_idx
            lm = count_changed(lp, lb, min_px_l)
            rm = count_changed(rp, rb, min_px_r)
            l_moved_seq.append(lm)
            r_moved_seq.append(rm)
            if lm:
                l_mot += 1
            if rm:
                r_mot += 1
            l_centroids.append(_changed_centroid(lp, lb, actual_lw, sh, delta_thresh, min_px_l) if lm else None)
            r_centroids.append(_changed_centroid(rp, rb, actual_rw, sh, delta_thresh, min_px_r) if rm else None)
            lp, rp = lb, rb

    n_frames = len(frames)
    kfs = keyframe_indices(n_frames)
    rgb_map = {idx: frames[idx] for _, idx in kfs}
    return _evaluate_video_metrics(
        file_label,
        w,
        h,
        n_frames,
        l_first,
        l_mot,
        r_first,
        r_mot,
        kfs,
        rgb_map,
        max_onset_diff,
        min_motion,
        min_height_ratio,
        min_corr,
        bg_tol,
        l_moved_seq=l_moved_seq,
        r_moved_seq=r_moved_seq,
        l_centroids=l_centroids,
        r_centroids=r_centroids,
        half_w_l=actual_lw,
        half_w_r=actual_rw,
        half_h=sh,
        min_active_ratio=min_active_ratio,
        max_freeze_frames=max_freeze_frames,
        min_motion_window=min_motion_window,
        min_disp_cos=min_disp_cos,
        min_disp=min_disp,
    )


def check_video(
    mp4_path: str,
    max_onset_diff: int = 2,
    min_motion: int = 3,
    delta_thresh: int = 8,
    area_pct: float = 0.01,
    min_height_ratio: float = 0.72,
    min_corr: float = 0.45,
    bg_tol: int = 24,
    min_active_ratio: float = 0.5,
    max_freeze_frames: int = 5,
    min_motion_window: int = 5,
    min_disp_cos: float = 0.5,
    min_disp: float = 0.015,
) -> dict:
    label = os.path.basename(mp4_path)
    try:
        w, h = _probe_video_size(mp4_path)
        (
            n_frames,
            l_first,
            l_mot,
            r_first,
            r_mot,
            l_moved_seq,
            r_moved_seq,
            l_centroids,
            r_centroids,
            actual_lw,
            actual_rw,
            sh,
        ) = _stream_motion_details(mp4_path, w, h, delta_thresh=delta_thresh, area_pct=area_pct, bg_tol=bg_tol)
        if n_frames == 0:
            return _evaluate_video_metrics(
                label, w, h, 0, None, 0, None, 0, [], {}, max_onset_diff, min_motion, min_height_ratio, min_corr, bg_tol
            )
        kfs = keyframe_indices(n_frames)
        rgb_map = _extract_rgb_frames(mp4_path, w, h, [idx for _, idx in kfs])
    except (subprocess.CalledProcessError, RuntimeError, json.JSONDecodeError, KeyError, IndexError) as exc:
        return {
            "file": label,
            "frames": 0,
            "ok": False,
            "reasons": [str(exc)],
            "min_height_ratio": 0.0,
            "min_corr": 0.0,
            "max_keyframe_diff24": 0.0,
            "keyframes": [],
        }
    return _evaluate_video_metrics(
        label,
        w,
        h,
        n_frames,
        l_first,
        l_mot,
        r_first,
        r_mot,
        kfs,
        rgb_map,
        max_onset_diff,
        min_motion,
        min_height_ratio,
        min_corr,
        bg_tol,
        l_moved_seq=l_moved_seq,
        r_moved_seq=r_moved_seq,
        l_centroids=l_centroids,
        r_centroids=r_centroids,
        half_w_l=actual_lw,
        half_w_r=actual_rw,
        half_h=sh,
        min_active_ratio=min_active_ratio,
        max_freeze_frames=max_freeze_frames,
        min_motion_window=min_motion_window,
        min_disp_cos=min_disp_cos,
        min_disp=min_disp,
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("targets", nargs="*", help="mp4 file(s) or directory containing *.mp4")
    ap.add_argument("--dir", dest="video_dir", default="", help="directory containing *.mp4")
    ap.add_argument("--max-onset-diff", type=int, default=2)
    ap.add_argument("--min-motion", type=int, default=3)
    ap.add_argument("--delta-thresh", type=int, default=8)
    ap.add_argument("--area-pct", type=float, default=0.01)
    ap.add_argument("--min-height-ratio", type=float, default=0.72)
    ap.add_argument("--min-corr", type=float, default=0.45)
    ap.add_argument("--bg-tol", type=int, default=24)
    ap.add_argument("--json", dest="out_json", default="")
    args = ap.parse_args(argv)

    raw_targets = list(args.targets)
    if args.video_dir:
        raw_targets.append(args.video_dir)
    if not raw_targets:
        ap.error("provide mp4 file(s), directory target(s), or --dir")

    files: list[str] = []
    for t in raw_targets:
        if os.path.isdir(t):
            for fn in sorted(os.listdir(t)):
                if fn.endswith(".mp4"):
                    files.append(os.path.join(t, fn))
        else:
            files.append(t)
    if not files:
        print("check_videos: no mp4 files found", file=sys.stderr)
        return 1

    results = []
    failed = 0
    for f in files:
        row = check_video(
            f,
            max_onset_diff=args.max_onset_diff,
            min_motion=args.min_motion,
            delta_thresh=args.delta_thresh,
            area_pct=args.area_pct,
            min_height_ratio=args.min_height_ratio,
            min_corr=args.min_corr,
            bg_tol=args.bg_tol,
        )
        results.append(row)
        tag = "OK  " if row["ok"] else "FAIL"
        extra = f" [{'; '.join(row['reasons'])}]" if row.get("reasons") else ""
        print(
            f"{tag} {row['file']:44s} n={row['frames']:3d} "
            f"L_first={str(row.get('L_first_change_frame')):4s} "
            f"R_first={str(row.get('R_first_change_frame')):4s} "
            f"d={str(row.get('onset_diff')):4s} "
            f"L_mot={row.get('L_motion_frames', 0):2d} "
            f"R_mot={row.get('R_motion_frames', 0):2d} "
            f"hr={row.get('min_height_ratio', 0.0):.2f} "
            f"corr={row.get('min_corr', 0.0):.2f}{extra}"
        )
        if not row["ok"]:
            failed += 1

    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as fh:
            json.dump({"ok": failed == 0, "total": len(results), "failed": failed, "videos": results}, fh, indent=2)
    print(f"check_videos: {len(results) - failed}/{len(results)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
