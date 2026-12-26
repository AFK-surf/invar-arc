#!/usr/bin/env python3
"""Unit tests for scripts/check_showcase_single_source.py (pure standard library)."""
from __future__ import annotations

import json
import os
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_showcase_single_source as cs  # noqa: E402


GOOD_V2CA = '''\
fn v2ca_showcase(b : view::View, slug : String, w : Double) -> Unit {
  match arc_showcase::preview_for_slug(slug) {
    Some(c) => {
      arc_showcase::mount_preview_stage(b, c, w, fn() -> Bool { false }, fn(_on : Bool) -> Unit { () })
    }
    None => panic("missing")
  }
}

fn v2ca_render(root : view::View, dark : Bool, slug : String, w : Double, fonts : String) -> Unit {
  if slug != "avatar" && fonts != "" { require_reference_face(fonts, root) }
  v2ca_stage(root, dark, fn(b : view::View) -> Unit { v2ca_showcase(b, slug, w) })
}

fn v2ca_catalog() -> Array[(String, Double, Double, String)] {
  [
    ("button", 613.0, 520.0, "showcase"),
    ("badge", 613.0, 520.0, "showcase"),
  ]
}

fn v2_components_all_main(dir : String, has : (String) -> Bool) -> Int {
  for item in v2ca_catalog() {
    let (slug, w, h, _src) = item
    let ok = film::picture(
      fn(root : view::View) -> Unit { v2ca_render(root, false, slug, w, "") },
      path=dir,
    )
  }
  0
}
'''


def make_fixture(root: pathlib.Path, v2ca_src: str, preview_src: str = '"button" => ()\n"badge" => ()\n') -> None:
    (root / "catalog").mkdir(parents=True)
    (root / "packages/arc_showcase/src").mkdir(parents=True)
    (root / "packages/arc_shots/src").mkdir(parents=True)
    (root / "catalog/components.json").write_text(
        json.dumps({"components": [{"slug": "button"}, {"slug": "badge"}]}),
        encoding="utf-8",
    )
    (root / "packages/arc_showcase/src/previews_a.pion").write_text(preview_src, encoding="utf-8")
    (root / "packages/arc_shots/src/v2_components_all.pion").write_text(v2ca_src, encoding="utf-8")


class TestCheckShowcaseSingleSource(unittest.TestCase):
    def test_real_repo_passes(self) -> None:
        repo_root = str(pathlib.Path(__file__).resolve().parent.parent)
        self.assertEqual(cs.main(["--root", repo_root]), 0)

    def test_valid_dispatch_passes(self) -> None:
        self.assertEqual(cs.check_dispatch_path(GOOD_V2CA), [])
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            make_fixture(root, GOOD_V2CA)
            self.assertEqual(cs.main(["--root", str(root)]), 0)

    def test_hardcoded_button_in_v2ca_showcase_fails(self) -> None:
        mutated = GOOD_V2CA.replace("v2ca_showcase(b, slug, w)", 'v2ca_showcase(b, "button", w)')
        errs = cs.check_dispatch_path(mutated)
        self.assertTrue(any("v2ca_showcase" in e and '"button"' in e for e in errs), errs)
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            make_fixture(root, mutated)
            self.assertEqual(cs.main(["--root", str(root)]), 1)

    def test_hardcoded_button_in_v2ca_render_call_fails(self) -> None:
        mutated = GOOD_V2CA.replace("v2ca_render(root, false, slug, w, \"\")", 'v2ca_render(root, false, "button", w, "")')
        errs = cs.check_dispatch_path(mutated)
        self.assertTrue(any("v2ca_render" in e and '"button"' in e for e in errs), errs)

    def test_hardcoded_button_in_preview_for_slug_fails(self) -> None:
        mutated = GOOD_V2CA.replace("arc_showcase::preview_for_slug(slug)", 'arc_showcase::preview_for_slug("button")')
        errs = cs.check_dispatch_path(mutated)
        self.assertTrue(any("preview_for_slug" in e and '"button"' in e for e in errs), errs)

    def test_shadowed_slug_in_loop_fails(self) -> None:
        mutated = GOOD_V2CA.replace(
            "let (slug, w, h, _src) = item",
            'let (slug, w, h, _src) = item\n    let slug = "button"',
        )
        errs = cs.check_dispatch_path(mutated)
        self.assertTrue(any("shadow" in e or "reassign" in e for e in errs), errs)

    def test_commented_preview_arm_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            make_fixture(root, GOOD_V2CA, preview_src='"button" => ()\n// "badge" => ()\n')
            self.assertEqual(cs.main(["--root", str(root)]), 1)

    def test_duplicate_v2ca_catalog_slug_fails(self) -> None:
        mutated = GOOD_V2CA.replace(
            '("badge", 613.0, 520.0, "showcase"),',
            '("badge", 613.0, 520.0, "showcase"),\n    ("badge", 613.0, 520.0, "showcase"),',
        )
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            make_fixture(root, mutated)
            self.assertEqual(cs.main(["--root", str(root)]), 1)

    def test_hardcoded_subdispatch_in_preview_for_slug_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / "catalog").mkdir(parents=True)
            (root / "packages/arc_showcase/src").mkdir(parents=True)
            (root / "packages/arc_shots/src").mkdir(parents=True)
            (root / "catalog/components.json").write_text(
                json.dumps({"components": [{"slug": "button", "tag": "Button"}, {"slug": "badge", "tag": "Badge"}]}),
                encoding="utf-8",
            )
            (root / "packages/arc_showcase/src/previews.pion").write_text(
                'pub fn preview_for_slug(slug : String) -> Option[Card] {\n'
                '  match preview_actions("button") {\n'
                '    Some(c) => return Some(c)\n'
                '    None => ()\n'
                '  }\n'
                '  None\n'
                '}\n',
                encoding="utf-8",
            )
            (root / "packages/arc_showcase/src/previews_actions.pion").write_text(
                'pub fn preview_actions(slug : String) -> Option[Card] {\n'
                '  match slug {\n'
                '    "button" => Some(card("Button", "Button", fn(b) { () }))\n'
                '    "badge" => Some(card("Badge", "Badge", fn(b) { () }))\n'
                '    _ => None\n'
                '  }\n'
                '}\n',
                encoding="utf-8",
            )
            (root / "packages/arc_shots/src/v2_components_all.pion").write_text(GOOD_V2CA, encoding="utf-8")
            errs = cs.check_showcase_dispatch(str(root))
            self.assertTrue(any('preview_actions("button")' in e for e in errs), errs)
            self.assertEqual(cs.main(["--root", str(root)]), 1)

    def test_mismatched_preview_arm_tag_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / "catalog").mkdir(parents=True)
            (root / "packages/arc_showcase/src").mkdir(parents=True)
            (root / "packages/arc_shots/src").mkdir(parents=True)
            (root / "catalog/components.json").write_text(
                json.dumps({"components": [{"slug": "button", "tag": "Button"}, {"slug": "badge", "tag": "Badge"}]}),
                encoding="utf-8",
            )
            (root / "packages/arc_showcase/src/previews.pion").write_text(
                'pub fn preview_for_slug(slug : String) -> Option[Card] {\n'
                '  preview_actions(slug)\n'
                '}\n',
                encoding="utf-8",
            )
            (root / "packages/arc_showcase/src/previews_actions.pion").write_text(
                'pub fn preview_actions(slug : String) -> Option[Card] {\n'
                '  match slug {\n'
                '    "button" => Some(card("Button", "Button", fn(b) { () }))\n'
                '    "badge" => Some(card("Badge", "WrongTag", fn(b) { () }))\n'
                '    _ => None\n'
                '  }\n'
                '}\n',
                encoding="utf-8",
            )
            (root / "packages/arc_shots/src/v2_components_all.pion").write_text(GOOD_V2CA, encoding="utf-8")
            errs = cs.check_showcase_dispatch(str(root))
            self.assertTrue(any("WrongTag" in e and "Badge" in e for e in errs), errs)
            self.assertEqual(cs.main(["--root", str(root)]), 1)


if __name__ == "__main__":
    unittest.main()
