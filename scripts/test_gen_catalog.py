#!/usr/bin/env python3
"""Unit tests for scripts/gen_catalog.py validation gates (pure standard library)."""
from __future__ import annotations

import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_catalog as gen  # noqa: E402


class TestGenCatalog(unittest.TestCase):
    def _load_components(self) -> list[dict]:
        with open(gen.SOURCE, encoding="utf-8") as fh:
            return json.load(fh)["components"]

    def _load_blocks(self) -> list[dict]:
        with open(gen.BLOCKS_SOURCE, encoding="utf-8") as fh:
            return json.load(fh)["blocks"]

    def test_real_catalog_passes(self) -> None:
        self.assertEqual(gen.validate(self._load_components()), [])
        self.assertEqual(gen.validate_blocks(self._load_blocks()), [])

    def test_comment_only_test_stubs_rejected(self) -> None:
        items = self._load_components()
        orig = gen.package_sources

        def altered(pkg: str) -> dict[str, str]:
            out = orig(pkg)
            if pkg == "arc_inputs":
                out = {k: v for k, v in out.items() if not k.endswith("_test.pion")}
                out["mentions_test.pion"] = "\n".join(
                    f"// <{x['tag']} />" for x in items if x["package"] == pkg
                )
            return out

        with mock.patch.object(gen, "package_sources", altered):
            errors = gen.validate(items)
        expected_tags = [x["tag"] for x in items if x["package"] == "arc_inputs"]
        self.assertGreater(len(expected_tags), 0)
        for tag in expected_tags:
            self.assertTrue(any(f"<{tag}>" in e for e in errors), f"missing error for {tag}: {errors[:5]}")

    def test_block_comment_and_string_only_test_stubs_rejected(self) -> None:
        items = self._load_components()
        orig = gen.package_sources

        def altered(pkg: str) -> dict[str, str]:
            out = orig(pkg)
            if pkg == "arc_inputs":
                out = {k: v for k, v in out.items() if not k.endswith("_test.pion")}
                body = "\n".join(
                    f'  /* <{x["tag"]} /> */\n  let _s = "<{x["tag"]} />"'
                    for x in items
                    if x["package"] == pkg
                )
                out["stubs_test.pion"] = f'test "stub" {{\n{body}\n}}\n'
            return out

        with mock.patch.object(gen, "package_sources", altered):
            errors = gen.validate(items)
        expected_tags = [x["tag"] for x in items if x["package"] == "arc_inputs"]
        self.assertEqual(len(errors), len(expected_tags), errors[:5])

    def test_block_facade_comment_only_stub_rejected(self) -> None:
        blocks = self._load_blocks()
        orig = gen.package_sources

        def altered(pkg: str) -> dict[str, str]:
            out = orig(pkg)
            if pkg == "arc_blocks":
                out = {k: v for k, v in out.items() if not k.endswith("_test.pion")}
                out["stubs_test.pion"] = "\n".join(f"// <{x['tag']} />" for x in blocks)
            return out

        with mock.patch.object(gen, "package_sources", altered):
            errors = gen.validate_blocks(blocks)
        self.assertEqual(len(errors), len(blocks), errors[:5])

    def test_commented_export_rejected(self) -> None:
        items = self._load_components()
        orig = gen.package_sources

        def altered(pkg: str) -> dict[str, str]:
            out = orig(pkg)
            if pkg == "arc_actions":
                out = {
                    k: (v.replace("pub fn Button(", "// pub fn Button(") if not k.endswith("_test.pion") else v)
                    for k, v in out.items()
                }
            return out

        with mock.patch.object(gen, "package_sources", altered):
            errors = gen.validate(items)
        self.assertTrue(any("arc_actions does not export pub fn Button(" in e for e in errors), errors)

    def test_unused_helpers_without_test_blocks_rejected(self) -> None:
        import itertools
        import re

        items = self._load_components()
        orig = gen.package_sources
        seq = itertools.count()

        def swapped(pkg: str) -> dict[str, str]:
            data = orig(pkg)
            if pkg == "arc_inputs":
                data = dict(data)
                for k in list(data):
                    if k.endswith("_test.pion"):
                        data[k] = re.sub(
                            r'(?m)^test\s+"[^"\n]+"',
                            lambda _m: f"fn unused_{next(seq)}() -> Unit",
                            data[k],
                        )
            return data

        with mock.patch.object(gen, "package_sources", swapped):
            errors = gen.validate(items)
        expected_tags = [x["tag"] for x in items if x["package"] == "arc_inputs"]
        self.assertEqual(len(errors), len(expected_tags), errors[:5])

    def test_helper_reachable_from_real_test_accepted(self) -> None:
        src = (
            'fn unused_helper() -> Unit { <UnusedTag /> }\n'
            'fn used_helper() -> Unit { <UsedTag /> }\n'
            'test "real" { used_helper() }\n'
        )
        code = gen.extract_test_bodies(src)
        self.assertIn("<UsedTag />", code)
        self.assertNotIn("<UnusedTag />", code)


if __name__ == "__main__":
    unittest.main()
