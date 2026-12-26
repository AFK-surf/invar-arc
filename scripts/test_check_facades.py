import unittest

from check_facades import is_simple_scalar_default


class CheckFacadesTest(unittest.TestCase):
    def test_simple_scalar_defaults_include_live_is(self):
        cases = [
            "42",
            "-3.5",
            "0x10L",
            "true",
            "false",
            '"Weekly activity"',
            ".Blue",
            "ArcTone::Danger",
            '.Is("Weekly activity")',
            ".Is(true)",
            ".Is(.Blue)",
            'view::Live::Is("Sep 14 to 20, 2026 \\u{00B7} Workspace time")',
            'view::Live::Is("Sep 14 to 20, 2026  Workspace time")',
            "view::Live::Is(12.0)",
            "view::Live::Is(false)",
            "view::Live::Is(.Center)",
            "view::Live::Is(ArcTone::Accent)",
        ]
        for expr in cases:
            with self.subTest(expr=expr):
                self.assertTrue(is_simple_scalar_default(expr))

    def test_activity_terrain_subtitle_drift_is_detected(self):
        import pathlib
        import tempfile

        from check_facades import check_facade_tree

        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            facade_dir = root / "packages/arc_blocks/src"
            inner_dir = root / "packages/arc_blocks_fx/src"
            facade_dir.mkdir(parents=True)
            inner_dir.mkdir(parents=True)
            (inner_dir / "activity_terrain.pion").write_text(
                'pub fn ActivityTerrain(\n'
                '  parent : view::View,\n'
                '  subtitle~ : view::Live[String] = view::Live::Is("Sep 14 to 20, 2026 \\u{00B7} Workspace time"),\n'
                ') -> view::View { parent }\n',
                encoding="utf-8",
            )
            (facade_dir / "fx.pion").write_text(
                '/// See `arc_blocks_fx::ActivityTerrain`.\n'
                'pub fn ActivityTerrain(\n'
                '  parent : view::View,\n'
                '  subtitle~ : view::Live[String] = view::Live::Is("Sep 14 to 20, 2026  Workspace time"),\n'
                ') -> view::View { parent }\n',
                encoding="utf-8",
            )
            checked, issues = check_facade_tree(root, root / "packages", [facade_dir])
            self.assertEqual(checked, 1)
            self.assertEqual(len(issues), 1)
            self.assertIn("ActivityTerrain.subtitle", issues[0])
            self.assertIn("DEFAULT", issues[0])

    def test_non_scalar_defaults_rejected(self):
        for expr in (
            "fn() -> Unit { () }",
            'view::Live::By(fn() -> String { "x" })',
            'view::Live::.Is("x")',
            "[1, 2, 3]",
            "foo(bar)",
        ):
            with self.subTest(expr=expr):
                self.assertFalse(is_simple_scalar_default(expr))

    def test_main_flags_live_is_default_mismatch(self):
        import io
        import pathlib
        import tempfile
        from contextlib import redirect_stdout
        from unittest import mock

        import check_facades

        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            facade_dir = root / "packages/arc_blocks/src"
            inner_dir = root / "packages/arc_blocks_fx/src"
            facade_dir.mkdir(parents=True)
            inner_dir.mkdir(parents=True)
            (inner_dir / "activity_terrain.pion").write_text(
                'pub fn ActivityTerrain(\n'
                '  parent : view::View,\n'
                '  subtitle~ : view::Live[String] = view::Live::Is("Sep 14 to 20, 2026 \\u{00B7} Workspace time"),\n'
                ') -> view::View { parent }\n',
                encoding="utf-8",
            )
            (facade_dir / "fx.pion").write_text(
                '/// See `arc_blocks_fx::ActivityTerrain`.\n'
                'pub fn ActivityTerrain(\n'
                '  parent : view::View,\n'
                '  subtitle~ : view::Live[String] = view::Live::Is("Sep 14 to 20, 2026  Workspace time"),\n'
                ') -> view::View { parent }\n',
                encoding="utf-8",
            )
            buf = io.StringIO()
            with (
                mock.patch.object(check_facades, "ROOT", root),
                mock.patch.object(check_facades, "PACKAGES_DIR", root / "packages"),
                mock.patch.object(check_facades, "FACADE_DIRS", [facade_dir]),
                redirect_stdout(buf),
            ):
                rc = check_facades.main()
            self.assertEqual(rc, 1)
            out = buf.getvalue()
            self.assertIn("ActivityTerrain.subtitle", out)
            self.assertIn("DEFAULT", out)


if __name__ == "__main__":
    unittest.main()
