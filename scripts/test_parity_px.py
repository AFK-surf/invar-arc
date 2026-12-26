#!/usr/bin/env python3
"""Unit tests for scripts/parity_px.py (standard library only)."""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parity_px as px  # noqa: E402
import pixel_compare as pc  # noqa: E402


def write_solid_png(path, w, h, rgb, rect=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img = pc.Img(w, h, fill=rgb)
    if rect is not None:
        x, y, rw, rh, col = rect
        img.fill_rect(x, y, rw, rh, col)
    img.save(path)


class ParityPxTest(unittest.TestCase):
    def test_resolve_content_cand_prefers_nested_parity_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            nested = os.path.join(tmp, "light-blue", "plan-matrix", "rest.png")
            flat = os.path.join(tmp, "px-plan-matrix-rest-light.png")
            write_solid_png(flat, 4, 4, (255, 255, 255))
            self.assertEqual(px.resolve_content_cand(tmp, "plan-matrix", "light", "blue", "rest", "v2-wave13"), flat)
            write_solid_png(nested, 4, 4, (255, 255, 255))
            self.assertEqual(px.resolve_content_cand(tmp, "plan-matrix", "light", "blue", "rest", "v2-wave13"), nested)

    def test_resolve_content_ref_supports_nested_and_theme_first(self):
        with tempfile.TemporaryDirectory() as tmp:
            p1 = os.path.join(tmp, "model-race", "dark-violet", "rest.png")
            p2 = os.path.join(tmp, "dark-violet", "model-race", "rest.png")
            write_solid_png(p2, 4, 4, (20, 20, 20))
            self.assertEqual(px.resolve_content_ref(tmp, "model-race", "dark", "violet", "rest"), p2)
            write_solid_png(p1, 4, 4, (20, 20, 20))
            self.assertEqual(px.resolve_content_ref(tmp, "model-race", "dark", "violet", "rest"), p1)

    def test_wave13_missing_file_returns_nonzero(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc = px.main([
                "--wave", "v2-wave13",
                "--ref", os.path.join(tmp, "refs"),
                "--cand", os.path.join(tmp, "cand"),
                "--out", os.path.join(tmp, "out"),
            ])
            self.assertEqual(rc, 1)

    def test_wave13_accent_all_runs_24_rows_and_metric_matches(self):
        with tempfile.TemporaryDirectory() as tmp:
            refs = os.path.join(tmp, "refs")
            cand = os.path.join(tmp, "cand")
            out = os.path.join(tmp, "out")
            out_json = os.path.join(tmp, "metrics.json")
            # Build all 24 pairs: blue has 4 states, neutral and violet have rest.
            for slug in ("plan-matrix", "model-race"):
                for theme in ("light", "dark"):
                    bg = (245, 245, 245) if theme == "light" else (24, 24, 26)
                    fg = (20, 20, 24) if theme == "light" else (235, 235, 240)
                    for acc in ("blue", "neutral", "violet"):
                        cases = px.PX_CASES[slug] if acc == "blue" else ["rest"]
                        for case in cases:
                            # Reference is a tight 20x20 card; candidate has 4px outer bg margin around a 20x20 card.
                            # Flip a 4x4 block in the bottom-right corner on rest/blue/light to verify diff24 math.
                            ref_p = os.path.join(refs, slug, f"{theme}-{acc}", f"{case}.png")
                            cand_p = os.path.join(cand, f"{theme}-{acc}", slug, f"{case}.png")
                            # Make outer card border visible so strip_outer_bg preserves exact 20x20 card.
                            write_solid_png(ref_p, 20, 20, bg, rect=(0, 0, 20, 20, fg))
                            # Candidate has 4px bg padding -> 28x28, stripping restores 20x20.
                            cand_img = pc.Img(28, 28, fill=bg)
                            cand_img.fill_rect(4, 4, 20, 20, fg)
                            if slug == "plan-matrix" and theme == "light" and acc == "blue" and case == "rest":
                                # 4x4 changed block -> 2x2 half-size pixels out of 10x10 = 4.000%.
                                cand_img.fill_rect(4, 4, 4, 4, bg)
                            os.makedirs(os.path.dirname(cand_p), exist_ok=True)
                            cand_img.save(cand_p)

            rc = px.main([
                "--wave", "v2-wave13",
                "--ref", refs,
                "--cand", cand,
                "--accent", "all",
                "--out", out,
                "--json", out_json,
            ])
            self.assertEqual(rc, 0)
            with open(out_json) as f:
                data = json.load(f)
            row_count = sum(len(v) for v in data.values())
            self.assertEqual(row_count, 24)
            sample = data["plan-matrix-rest-blue"]["light"]
            self.assertEqual(sample["ref_px"], [20, 20])
            self.assertEqual(sample["cand_px"], [20, 20])
            self.assertEqual(sample["diff24_px"], 4)
            self.assertEqual(sample["total_px"], 100)
            self.assertEqual(sample["diff24_pct"], 4.0)

            # Default accent for v2-wave13 is blue (16 rows); --cases rest gives 4 rows.
            out_def = os.path.join(tmp, "def.json")
            self.assertEqual(px.main(["--wave", "v2-wave13", "--ref", refs, "--cand", cand, "--out", out, "--json", out_def]), 0)
            with open(out_def) as f:
                def_data = json.load(f)
            self.assertEqual(sum(len(v) for v in def_data.values()), 16)

            out_cases = os.path.join(tmp, "cases.json")
            self.assertEqual(px.main(["--wave", "v2-wave13", "--ref", refs, "--cand", cand, "--cases", "rest", "--out", out, "--json", out_cases]), 0)
            with open(out_cases) as f:
                case_data = json.load(f)
            self.assertEqual(sum(len(v) for v in case_data.values()), 4)

    def test_strip_outer_bg_preserves_full_when_solid(self):
        img = pc.Img(10, 8, fill=(100, 100, 100))
        out = px.strip_outer_bg(img)
        self.assertEqual((out.w, out.h), (10, 8))

    def test_wave13_rejects_flat_fallback_and_preview_fallback(self):
        def run_case(base, label, files, acc="all", case="rest", themes="light", slug="plan-matrix"):
            case_root = os.path.join(base, label)
            for rel, col in files.items():
                write_solid_png(os.path.join(case_root, rel), 20, 20, (255, 255, 255), rect=(4, 4, 12, 12, col))
            dest = os.path.join(case_root, "out")
            os.makedirs(dest, exist_ok=True)
            out_json = os.path.join(dest, "out.json")
            rc = px.main([
                "--wave", "v2-wave13",
                "--ref", os.path.join(case_root, "refs"),
                "--cand", os.path.join(case_root, "cand"),
                "--themes", themes,
                "--only", slug,
                "--cases", case,
                "--accent", acc,
                "--out", dest,
                "--json", out_json,
            ])
            with open(out_json) as f:
                rows = json.load(f)
            count = sum(len(v) for v in rows.values())
            return (rc, count)

        blue = (40, 100, 245)
        violet = (120, 60, 245)
        full = {f"refs/plan-matrix/light-{a}/rest.png": col for a, col in [("blue", blue), ("neutral", (60, 60, 60)), ("violet", violet)]}
        missing = {**full, "cand/light-blue/plan-matrix/rest.png": blue}
        flat = {"refs/plan-matrix-light-rest.png": blue, "cand/px-plan-matrix-rest-light.png": blue}

        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run_case(tmp, "genuine-missing", missing), (1, 1))
            self.assertEqual(run_case(tmp, "one-flat-pair-three-accents", flat), (1, 0))
            self.assertEqual(run_case(tmp, "blue-flat-passed-as-nonblue", {**missing, "cand/px-plan-matrix-rest-light.png": blue}), (1, 1))
            self.assertEqual(run_case(tmp, "preview-without-rest", {"refs/plan-matrix/light-blue/preview.png": blue, "cand/light-blue/plan-matrix/rest.png": blue}, acc="blue"), (1, 0))
            self.assertEqual(run_case(tmp, "explicit-legacy-blue", flat, acc="blue"), (0, 1))
            self.assertEqual(run_case(tmp, "no-input", {}), (1, 0))


if __name__ == "__main__":
    unittest.main()
