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
                ') -> view::View {\n'
                '  arc_blocks_fx::ActivityTerrain(parent, subtitle=subtitle)\n'
                '}\n',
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
                ') -> view::View {\n'
                '  arc_blocks_fx::ActivityTerrain(parent, subtitle=subtitle)\n'
                '}\n',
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

    def test_generic_facade_default_drift_is_detected(self):
        import pathlib
        import tempfile

        from check_facades import check_facade_tree

        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            facade_dir = root / "packages/arc/src"
            inner_dir = root / "packages/arc_feedback/src"
            facade_dir.mkdir(parents=True)
            inner_dir.mkdir(parents=True)
            (inner_dir / "undo_toast.pion").write_text(
                'pub fn UndoToast[T : Eq](\n'
                '  parent : view::View,\n'
                '  duration~ : Double = 6000.0,\n'
                ') -> view::View { parent }\n',
                encoding="utf-8",
            )
            (facade_dir / "arc.pion").write_text(
                '/// See `arc_feedback::UndoToast`.\n'
                'pub fn UndoToast[T : Eq](\n'
                '  parent : view::View,\n'
                '  duration~ : Double = 7777.0,\n'
                ') -> view::View {\n'
                '  arc_feedback::UndoToast(parent, duration=duration)\n'
                '}\n',
                encoding="utf-8",
            )
            checked, issues = check_facade_tree(root, root / "packages", [facade_dir])
            self.assertEqual(checked, 1)
            self.assertTrue(any("DEFAULT" in i and "UndoToast.duration" in i for i in issues), issues)

    def test_forwarding_mutations_detected(self):
        import pathlib
        import tempfile

        from check_facades import check_facade_tree

        inner_src = (
            'pub fn MoneyInput(\n'
            '  parent : view::View,\n'
            '  scrub~ : Bool = true,\n'
            '  on_currency_change~ : (String) -> Unit = fn(_c : String) -> Unit { () },\n'
            '  min? : Int64,\n'
            '  max? : Int64,\n'
            ') -> view::View { parent }\n'
        )
        good_facade = (
            '/// See `arc_inputs::MoneyInput`.\n'
            'pub fn MoneyInput(\n'
            '  parent : view::View,\n'
            '  scrub~ : Bool = true,\n'
            '  on_currency_change~ : (String) -> Unit = fn(_c : String) -> Unit { () },\n'
            '  min? : Int64,\n'
            '  max? : Int64,\n'
            ') -> view::View {\n'
            '  arc_inputs::MoneyInput(\n'
            '    parent,\n'
            '    scrub=scrub,\n'
            '    on_currency_change=on_currency_change,\n'
            '    min?=min,\n'
            '    max?=max,\n'
            '  )\n'
            '}\n'
        )
        cases = [
            ("baseline", good_facade, None),
            ("swallow_param", good_facade.replace("scrub=scrub", "scrub=false"), "FORWARD_BAD"),
            ("omit_param", good_facade.replace("    on_currency_change=on_currency_change,\n", ""), "FORWARD_MISSING"),
            (
                "swap_params",
                good_facade.replace("min?=min,", "min?=max,").replace("max?=max,", "max?=min,"),
                "FORWARD_BAD",
            ),
        ]
        for label, facade_src, expected in cases:
            with self.subTest(label=label):
                with tempfile.TemporaryDirectory() as td:
                    root = pathlib.Path(td)
                    facade_dir = root / "packages/arc/src"
                    inner_dir = root / "packages/arc_inputs/src"
                    facade_dir.mkdir(parents=True)
                    inner_dir.mkdir(parents=True)
                    (inner_dir / "money_input.pion").write_text(inner_src, encoding="utf-8")
                    (facade_dir / "inputs.pion").write_text(facade_src, encoding="utf-8")
                    checked, issues = check_facade_tree(root, root / "packages", [facade_dir])
                    self.assertEqual(checked, 1)
                    if expected is None:
                        self.assertEqual(issues, [])
                    else:
                        self.assertTrue(any(expected in i for i in issues), f"{label}: {issues}")

    def test_missing_catalog_facade_detected(self):
        import json
        import pathlib
        import tempfile

        from check_facades import check_facade_tree

        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            facade_dir = root / "packages/arc/src"
            inner_dir = root / "packages/arc_inputs/src"
            cat_dir = root / "catalog"
            facade_dir.mkdir(parents=True)
            inner_dir.mkdir(parents=True)
            cat_dir.mkdir(parents=True)
            (inner_dir / "money_input.pion").write_text(
                'pub fn MoneyInput(parent : view::View) -> view::View { parent }\n',
                encoding="utf-8",
            )
            (facade_dir / "inputs.pion").write_text("// deleted MoneyInput facade\n", encoding="utf-8")
            (cat_dir / "components.json").write_text(
                json.dumps({
                    "components": [
                        {"slug": "money-input", "package": "arc_inputs", "tag": "MoneyInput", "status": "done"}
                    ]
                }),
                encoding="utf-8",
            )
            checked, issues = check_facade_tree(root, root / "packages", [facade_dir])
            self.assertEqual(checked, 0)
            self.assertTrue(
                any("MISSING_FACADE" in i and "arc_inputs::MoneyInput" in i for i in issues),
                issues,
            )

    def test_match_unwrap_and_shorthand_forwarding_accepted(self):
        import pathlib
        import tempfile

        from check_facades import check_facade_tree

        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            facade_dir = root / "packages/arc_blocks/src"
            inner_dir = root / "packages/arc_blocks_commerce/src"
            facade_dir.mkdir(parents=True)
            inner_dir.mkdir(parents=True)
            (inner_dir / "seat_map.pion").write_text(
                'pub fn SeatMap(\n'
                '  parent : view::View,\n'
                '  event? : String,\n'
                '  title~ : String = "Seats",\n'
                ') -> view::View { parent }\n',
                encoding="utf-8",
            )
            (facade_dir / "commerce.pion").write_text(
                '/// See `arc_blocks_commerce::SeatMap`.\n'
                'pub fn SeatMap(\n'
                '  parent : view::View,\n'
                '  event? : String,\n'
                '  title~ : String = "Seats",\n'
                ') -> view::View {\n'
                '  match event {\n'
                '    Some(event_v) => arc_blocks_commerce::SeatMap(parent, event=event_v, title~)\n'
                '    None => arc_blocks_commerce::SeatMap(parent, title~)\n'
                '  }\n'
                '}\n',
                encoding="utf-8",
            )
            checked, issues = check_facade_tree(root, root / "packages", [facade_dir])
            self.assertEqual(checked, 1)
            self.assertEqual(issues, [])

    def test_swapped_positional_args_detected(self):
        import pathlib
        import tempfile

        from check_facades import check_facade_tree

        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            facade_dir = root / "packages/arc/src"
            inner_dir = root / "packages/arc_ai/src"
            facade_dir.mkdir(parents=True)
            inner_dir.mkdir(parents=True)
            (inner_dir / "agent_console.pion").write_text(
                "pub fn agent_console_thought(id : String, text : String) -> String { id + text }\n",
                encoding="utf-8",
            )
            (facade_dir / "ai.pion").write_text(
                "/// See `arc_ai::agent_console_thought`.\n"
                "pub fn agent_console_thought(id : String, text : String) -> String {\n"
                "  arc_ai::agent_console_thought(text, id)\n"
                "}\n",
                encoding="utf-8",
            )
            checked, issues = check_facade_tree(root, root / "packages", [facade_dir])
            self.assertEqual(checked, 1)
            self.assertEqual(len(issues), 2, issues)
            self.assertTrue(all("FORWARD_POS_BAD" in i for i in issues), issues)

    def test_constant_positional_arg_detected(self):
        import pathlib
        import tempfile

        from check_facades import check_facade_tree

        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            facade_dir = root / "packages/arc/src"
            inner_dir = root / "packages/arc_ai/src"
            facade_dir.mkdir(parents=True)
            inner_dir.mkdir(parents=True)
            (inner_dir / "agent_console.pion").write_text(
                "pub fn agent_console_thought(id : String, text : String) -> String { id + text }\n",
                encoding="utf-8",
            )
            for label, call_expr in (
                ("empty_str", 'arc_ai::agent_console_thought(id, "")'),
                ("spoof_str", 'arc_ai::agent_console_thought(id, "text")'),
            ):
                with self.subTest(label=label):
                    (facade_dir / "ai.pion").write_text(
                        "/// See `arc_ai::agent_console_thought`.\n"
                        "pub fn agent_console_thought(id : String, text : String) -> String {\n"
                        f"  {call_expr}\n"
                        "}\n",
                        encoding="utf-8",
                    )
                    checked, issues = check_facade_tree(root, root / "packages", [facade_dir])
                    self.assertEqual(checked, 1)
                    self.assertEqual(len(issues), 1, issues)
                    self.assertIn("FORWARD_POS_BAD", issues[0])
                    self.assertIn("agent_console_thought[1] (text)", issues[0])


if __name__ == "__main__":
    unittest.main()
