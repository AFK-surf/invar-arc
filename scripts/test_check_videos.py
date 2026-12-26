#!/usr/bin/env python3
"""Unit tests for scripts/check_videos.py structural and sync gates (pure standard library)."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_videos as cv  # noqa: E402
from pixel_compare import Img  # noqa: E402


def draw_rect_outline(im: Img, x0: int, y0: int, x1: int, y1: int, fill: tuple[int, int, int], outline: tuple[int, int, int]) -> None:
    im.fill_rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1, fill)
    im.fill_rect(x0, y0, x1 - x0 + 1, 1, outline)
    im.fill_rect(x0, y1, x1 - x0 + 1, 1, outline)
    im.fill_rect(x0, y0, 1, y1 - y0 + 1, outline)
    im.fill_rect(x1, y0, 1, y1 - y0 + 1, outline)


def encode_frames(frames: list[Img], out_mp4: str, fps: int = 30) -> None:
    with tempfile.TemporaryDirectory() as td:
        for i, im in enumerate(frames):
            im.save(os.path.join(td, f"{i:04d}.png"))
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-framerate",
                str(fps),
                "-i",
                os.path.join(td, "%04d.png"),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                out_mp4,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


def draw_panel(size: tuple[int, int], left_h: int, right_h: int, left_dx: int, right_dx: int) -> Img:
    w, h = size
    im = Img(w * 2 + 4, h, fill=(242, 242, 245))
    # Center divider
    im.fill_rect(w, 0, 4, h, (210, 210, 216))
    # Left panel card + moving accent pill
    draw_rect_outline(im, 20, 20, w - 20, 20 + left_h, (255, 255, 255), (180, 180, 190))
    im.fill_rect(36 + left_dx, 44, 60, 24, (37, 99, 235))
    # Right panel card + moving accent pill
    ox = w + 4
    draw_rect_outline(im, ox + 20, 20, ox + w - 20, 20 + right_h, (255, 255, 255), (180, 180, 190))
    im.fill_rect(ox + 36 + right_dx, 44, 60, 24, (37, 99, 235))
    return im


class TestCheckVideos(unittest.TestCase):
    def test_content_bbox_height_and_corr(self) -> None:
        a = Img(120, 120, fill=(240, 240, 245))
        b = Img(120, 120, fill=(240, 240, 245))
        a.fill_rect(10, 10, 101, 101, (40, 80, 160))
        b.fill_rect(10, 10, 101, 49, (40, 80, 160))
        self.assertGreater(cv.content_bbox_height(a), 95)
        self.assertLess(cv.content_bbox_height(b), 55)
        # A small detached badge in a far corner on a tall canvas must not inflate card height.
        tall = Img(400, 600, fill=(200, 200, 200))
        draw_rect_outline(tall, 100, 120, 300, 260, (255, 255, 255), (120, 120, 120))
        tall.fill_rect(340, 560, 53, 29, (20, 20, 20))
        bb = cv.content_bbox(tall)
        self.assertIsNotNone(bb)
        self.assertLess(bb[3] - bb[1], 180)
        corr_same, diff_same = cv.grayscale_corr_and_diff24(a, a)
        self.assertAlmostEqual(corr_same, 1.0, places=4)
        self.assertEqual(diff_same, 0.0)
        inv = Img(a.w, a.h, bytearray(255 - v for v in a.px))
        corr_inv, _ = cv.grayscale_corr_and_diff24(a, inv)
        self.assertLess(corr_inv, 0.0)

    def test_keyframe_indices(self) -> None:
        self.assertEqual(cv.keyframe_indices(0), [])
        self.assertEqual(cv.keyframe_indices(1), [(25, 0)])
        pts = cv.keyframe_indices(61)
        self.assertEqual([p for p, _ in pts], [25, 50, 75, 100])
        self.assertEqual([i for _, i in pts], [15, 30, 45, 60])

    def test_video_gates_pass_and_catch_collapse_and_drift(self) -> None:
        # 1. Passing synced frames with matching full height.
        good_frames = [draw_panel((160, 160), 120, 120, i * 3, i * 3) for i in range(12)]
        # 2. Structural collapse: right side shrinks to ~48% height on the second half.
        collapse_frames = [
            draw_panel((160, 160), 120, 120 if i < 2 else 58, i * 3, i * 3) for i in range(12)
        ]
        # 3. Onset drift: right side delays motion start by 5 frames.
        drift_frames = [
            draw_panel((160, 160), 120, 120, i * 3, 0 if i < 6 else (i - 5) * 3) for i in range(12)
        ]

        # Always run pure-stdlib in-memory checks (no ffmpeg required in minimal CI runners).
        res_good = cv.check_frames(good_frames, file_label="good")
        self.assertTrue(res_good["ok"], f"expected pass, got {res_good}")
        self.assertGreaterEqual(res_good["min_height_ratio"], 0.95)
        self.assertGreaterEqual(res_good["min_corr"], 0.95)

        res_col = cv.check_frames(collapse_frames, file_label="collapse")
        self.assertFalse(res_col["ok"], "expected height collapse failure")
        self.assertTrue(any("height_ratio" in r for r in res_col["reasons"]), f"reasons={res_col['reasons']}")

        res_drift = cv.check_frames(drift_frames, file_label="drift")
        self.assertFalse(res_drift["ok"], "expected onset drift failure")
        self.assertTrue(any("onset drift" in r for r in res_drift["reasons"]), f"reasons={res_drift['reasons']}")

        # When ffmpeg/ffprobe are available, also verify the encoded MP4 round-trip end to end.
        if shutil.which("ffmpeg") and shutil.which("ffprobe"):
            with tempfile.TemporaryDirectory() as td:
                for label, frames, expect in (
                    ("good.mp4", good_frames, "ok"),
                    ("collapse.mp4", collapse_frames, "height_ratio"),
                    ("drift.mp4", drift_frames, "onset drift"),
                ):
                    mp4 = os.path.join(td, label)
                    encode_frames(frames, mp4)
                    res = cv.check_video(mp4)
                    if expect == "ok":
                        self.assertTrue(res["ok"], f"expected pass, got {res}")
                        self.assertGreaterEqual(res["min_height_ratio"], 0.95)
                        self.assertGreaterEqual(res["min_corr"], 0.95)
                    else:
                        self.assertFalse(res["ok"], f"expected {expect} failure")
                        self.assertTrue(any(expect in r for r in res["reasons"]), f"reasons={res['reasons']}")


if __name__ == "__main__":
    unittest.main()
