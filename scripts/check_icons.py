#!/usr/bin/env python3
"""Check icon arguments and forbid bypassing arc_parts. Validate catalogue names against the tested inventory."""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

PARTS = ROOT / "packages/arc_parts/src"
# Keep the offline allowlist executable: Pion resolves every entry against the pinned package.
INVAR_ICONS = frozenset(re.findall(r'"([a-z0-9-]+)"', (PARTS / "icon_names_test.pion").read_text()))


# The pictures an option's `icon` may name instead: a fitted portrait, or a dot of two hex colours, a size and an accent.
PORTRAITS = frozenset(re.findall(r'^\s*\("([a-z0-9-]+)",', (PARTS / "avatar_gen.pion").read_text(), re.M))
HEX = "(?:[0-9A-Fa-f]{6}|[0-9A-Fa-f]{8})"
DOT = re.compile(rf"dot:{HEX}:{HEX}:\d+(?:\.\d+)?(?::{HEX})?")


def names_picture(name: str) -> bool:
    """Whether `name` is a picture there is, not an icon."""
    if name.startswith("portrait:"):
        return name[len("portrait:") :] in PORTRAITS
    return DOT.fullmatch(name) is not None


def parse_arc_glyphs() -> tuple[set[str], dict[str, str]]:
    glyphs_path = ROOT / "packages/arc_parts/src/glyphs.pion"
    text = glyphs_path.read_text(encoding="utf-8")

    glyph_keys = {"mark", "slack-mark"}

    m_alias = re.search(r"fn symbol_name\([^)]*\)\s*->\s*String\s*\{(.*?)\n\}", text, re.S)
    if not m_alias:
        raise RuntimeError("Could not locate symbol_name() in glyphs.pion")
    aliases = dict(re.findall(r'^\s*"([^"]+)"\s*=>\s*"([^"]+)"', m_alias.group(1), re.M))
    return glyph_keys, aliases


# Explicit non-icon string values passed to `icon=` props (brand marks / text monograms).
NON_ICON_PROPS = frozenset(
    {
        ("packages/arc_ai_extras/src/ai_command.pion", "linear"),
        ("packages/arc_ai_extras/src/ai_command.pion", "notion"),
        ("packages/arc_ai_extras/src/observability_trace.pion", "S"),
    }
)

# Known functions/tags whose `leading`/`trailing` kwargs accept icon names.
ICON_LEADING_TRAILING_CALL = re.compile(
    r"(?:<[A-Za-z0-9_:]*(?:Button|Action)\b|\b(?:button_node|action|Button)\s*\()"
)

STRING_LIT = re.compile(r'"((?:\\.|[^"\\])*)"')
IDENT_ONLY = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
LET_BIND_PAT = re.compile(r"\blet\s+(?:mut\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*(?::\s*String\s*)?=\s*")
ELSE_PAT = re.compile(r"else\b")
STRIP_COMMENT_PAT = re.compile(r'"(?:\\.|[^"\\])*"|(//[^\n]*)')


def strip_comments_preserve_lines(text: str) -> str:
    """Replace `//` line comments with spaces while keeping newlines and string literals intact."""
    if "//" not in text:
        return text
    return STRIP_COMMENT_PAT.sub(lambda m: " " * len(m.group(1)) if m.group(1) else m.group(0), text)


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def find_matching(text: str, start: int, open_ch: str, close_ch: str) -> int:
    depth = 0
    i = start
    n = len(text)
    in_str = False
    esc = False
    while i < n:
        ch = text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return n


def read_arg_expr(text: str, start: int) -> tuple[str, int]:
    """Read an argument expression starting at `start` up to the enclosing top-level `,`, `)`, or JSX `}`."""
    i = start
    n = len(text)
    paren = 0
    brace = 0
    bracket = 0
    in_str = False
    esc = False
    while i < n:
        ch = text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch == "(":
            paren += 1
        elif ch == ")":
            if paren == 0 and brace == 0 and bracket == 0:
                break
            paren -= 1
        elif ch == "{":
            brace += 1
        elif ch == "}":
            if paren == 0 and brace == 0 and bracket == 0:
                break
            brace -= 1
        elif ch == "[":
            bracket += 1
        elif ch == "]":
            if paren == 0 and brace == 0 and bracket == 0:
                break
            bracket -= 1
        elif ch == "," and paren == 0 and brace == 0 and bracket == 0:
            break
        elif ch == "\n" and paren == 0 and brace == 0 and bracket == 0:
            break
        i += 1
    return text[start:i], i


def read_stmt_expr(text: str, start: int) -> str:
    """Read the RHS of a `let` binding, keeping multiline `if`/`else` and `match` blocks intact."""
    i = start
    n = len(text)
    paren = 0
    brace = 0
    bracket = 0
    in_str = False
    esc = False
    while i < n:
        ch = text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch == "(":
            paren += 1
        elif ch == ")":
            if paren == 0 and brace == 0 and bracket == 0:
                break
            paren -= 1
        elif ch == "{":
            brace += 1
        elif ch == "}":
            if paren == 0 and brace == 0 and bracket == 0:
                break
            brace -= 1
        elif ch == "[":
            bracket += 1
        elif ch == "]":
            if paren == 0 and brace == 0 and bracket == 0:
                break
            bracket -= 1
        elif ch == "\n" and paren == 0 and brace == 0 and bracket == 0:
            # Continue if the next non-blank token continues an `if ... else` expression.
            j = i + 1
            while j < n and text[j] in " \t\r\n":
                j += 1
            if not ELSE_PAT.match(text, j):
                break
        i += 1
    return text[start:i]


def parse_local_bindings(cleaned: str) -> dict[str, list[tuple[int, str]]]:
    """Collect `let [mut] name [: String] = rhs` bindings in file order."""
    bindings: dict[str, list[tuple[int, str]]] = {}
    for m in LET_BIND_PAT.finditer(cleaned):
        name = m.group(1)
        rhs = read_stmt_expr(cleaned, m.end())
        if rhs.strip():
            bindings.setdefault(name, []).append((m.start(), rhs))
    return bindings


def latest_binding_before(bindings: dict[str, list[tuple[int, str]]], name: str, pos: int) -> tuple[int, str] | None:
    entries = bindings.get(name)
    if not entries:
        return None
    best: tuple[int, str] | None = None
    for b_pos, rhs in entries:
        if b_pos < pos:
            best = (b_pos, rhs)
        else:
            break
    return best


def extract_branch_icon_literals(
    expr: str,
    bindings: dict[str, list[tuple[int, str]]] | None = None,
    pos: int = 0,
    seen: frozenset[tuple[str, int]] = frozenset(),
) -> list[str]:
    """Extract string literals produced by `expr` (skipping `==`/`!=` operands and `+` concats), resolving local `let` bindings."""
    s = expr.strip()
    if not s:
        return []
    getter = re.fullmatch(r"fn\s*\(\s*\)\s*(?:->\s*String\s*)?\{(.*)\}", s, re.S)
    if getter:
        return extract_branch_icon_literals(getter.group(1), bindings, pos, seen)
    # Plain string literal (not concatenated with `+`).
    if s.startswith('"'):
        m = STRING_LIT.match(s)
        if not m:
            return []
        rest = s[m.end() :].lstrip()
        if rest.startswith("+"):
            return []
        return [m.group(1)]
    # Bare local variable identifier -> resolve latest preceding `let` binding.
    if bindings is not None and IDENT_ONLY.match(s):
        bound = latest_binding_before(bindings, s, pos)
        if bound is None:
            return []
        b_pos, rhs = bound
        key = (s, b_pos)
        if key in seen:
            return []
        return extract_branch_icon_literals(rhs, bindings, b_pos, seen | {key})
    # `if ... { ... } else { ... }` or `match ... { ... }` — collect branch result literals.
    if s.startswith(("if ", "if(", "match ")):
        out: list[str] = []
        i = 0
        n = len(s)
        while i < n:
            if s[i] == "{":
                end = find_matching(s, i, "{", "}")
                body = s[i + 1 : end].strip()
                if "=>" in body and s.startswith("match "):
                    for arm in body.splitlines():
                        if "=>" in arm:
                            out.extend(extract_branch_icon_literals(arm.split("=>", 1)[1], bindings, pos, seen))
                else:
                    out.extend(extract_branch_icon_literals(body, bindings, pos, seen))
                i = end + 1
            else:
                i += 1
        return out
    return []


def split_top_level_args(arg_str: str) -> list[str]:
    args: list[str] = []
    start = 0
    i = 0
    n = len(arg_str)
    paren = 0
    brace = 0
    bracket = 0
    in_str = False
    esc = False
    while i < n:
        ch = arg_str[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch == "(":
            paren += 1
        elif ch == ")":
            paren -= 1
        elif ch == "{":
            brace += 1
        elif ch == "}":
            brace -= 1
        elif ch == "[":
            bracket += 1
        elif ch == "]":
            bracket -= 1
        elif ch == "," and paren == 0 and brace == 0 and bracket == 0:
            args.append(arg_str[start:i])
            start = i + 1
        i += 1
    tail = arg_str[start:]
    if tail.strip():
        args.append(tail)
    return args


# Multiline call patterns: index specifies which positional arg holds the icon name.
CALL_CHECKS = (
    (re.compile(r"\b(?:icon_node|icon|item_icon|arc_icon|block_icon|fx_icon|any_icon|s_icon|ai_icon|comm_icon|ws_icon|data_icon|screen_icon|action_glyph|screen_glyph|thumb_glyph)\s*\("), 1, False, "icon"),
    (re.compile(r"\b(?:ws_status_chip|status_chip|ws_icon_btn_live|ws_icon_btn|field_trigger_look|tool_look|gooey_item)\s*\("), 1, False, "icon"),
    (re.compile(r"\b(?:round_tool|round_action|nav_button|grid_icon_button|undo_toast_row_action_node|stack_button|row_action|step_button|mood|liquid_tab|orbit_action)\s*\("), 2, False, "icon"),
    (re.compile(r"\bArcContactChannel::new\s*\("), 3, False, "icon"),
    (re.compile(r"\bshell_nav_item\s*\("), 2, False, "navigation icon"),
    (re.compile(r"\bglyph_node\s*\("), 1, False, "glyph/icon"),
    (re.compile(r"\bglyph_shapes\s*\("), 0, False, "glyph/icon"),
    (re.compile(r"\bglyph_paths\s*\("), 0, False, "glyph/icon"),
    (re.compile(r"\bglyph\s*\("), 1, False, "glyph/icon"),
)

# `icon=...`, `icon: ...`, and JSX `icon={"..."}` / `icon={if ...}`.
ICON_PROP_PAT = re.compile(r"(?<![A-Za-z0-9_])(?:icon|active_icon|icon_name)\s*[=:]\s*")
# `leading=...` / `trailing=...` (only checked inside known icon-accepting button/action calls).
LEAD_TRAIL_PROP_PAT = re.compile(r"(?<![A-Za-z0-9_])(?:leading|trailing)\s*=\s*")


def is_in_icon_lt_call(text: str, pos: int) -> bool:
    """Return True if `pos` sits inside a `<*Button ...>`, `<*Action ...>`, `button_node(...)`, `action(...)`, or `Button(...)` call."""
    paren = 0
    brace = 0
    bracket = 0
    i = pos - 1
    in_str = False
    while i >= 0:
        ch = text[i]
        if ch == '"' and (i == 0 or text[i - 1] != "\\"):
            in_str = not in_str
        elif not in_str:
            if ch == ")":
                paren += 1
            elif ch == "(":
                if paren == 0 and brace == 0 and bracket == 0:
                    head = text[max(0, i - 40) : i + 1]
                    return bool(ICON_LEADING_TRAILING_CALL.search(head))
                paren -= 1
            elif ch == "}":
                brace += 1
            elif ch == "{":
                if brace > 0:
                    brace -= 1
            elif ch == "]":
                bracket += 1
            elif ch == "[":
                if bracket > 0:
                    bracket -= 1
            elif ch == ">" and paren == 0 and brace == 0 and bracket == 0:
                return False
            elif ch == "<" and paren == 0 and brace == 0 and bracket == 0:
                head = text[i : min(len(text), i + 48)]
                return bool(ICON_LEADING_TRAILING_CALL.match(head))
        i -= 1
    return False


def is_in_cross_pkg_icon_call(text: str, pos: int) -> bool:
    """Return True if `pos` sits inside an `arc_actions::menu_item(...)` or `menu_item(...)` call."""
    paren = 0
    brace = 0
    bracket = 0
    i = pos - 1
    in_str = False
    while i >= 0:
        ch = text[i]
        if ch == '"' and (i == 0 or text[i - 1] != "\\"):
            in_str = not in_str
        elif not in_str:
            if ch == ")":
                paren += 1
            elif ch == "(":
                if paren == 0 and brace == 0 and bracket == 0:
                    head = text[max(0, i - 32) : i + 1]
                    return bool(re.search(r"\bmenu_item\s*\($", head))
                paren -= 1
            elif ch == "}":
                brace += 1
            elif ch == "{":
                if brace > 0:
                    brace -= 1
            elif ch == "]":
                bracket += 1
            elif ch == "[":
                if bracket > 0:
                    bracket -= 1
        i -= 1
    return False


def scan_source(
    rel_str: str,
    pkg_valid: set[str],
    arc_valid: set[str],
    raw_text: str,
    cleaned: str | None = None,
) -> tuple[int, list[str]]:
    if cleaned is None:
        cleaned = strip_comments_preserve_lines(raw_text)
    bindings: dict[str, list[tuple[int, str]]] | None = None

    def get_bindings() -> dict[str, list[tuple[int, str]]]:
        nonlocal bindings
        if bindings is None:
            bindings = parse_local_bindings(cleaned)
        return bindings

    errors: list[str] = []
    checked = 0

    # Results of name selectors, including matches over a data row's kind.
    for selector in re.finditer(r"\bfn\s+(?:\w+_icon|icon_for|ticket_channel_glyph)\([^)]*\)\s*->\s*String\s*\{", cleaned):
        end = find_matching(cleaned, selector.end() - 1, "{", "}")
        for result in re.finditer(r'(?:=>|return)\s*"([a-z0-9-]+)"', cleaned[selector.end():end]):
            name = result.group(1)
            checked += 1
            if name not in arc_valid:
                errors.append(f"{rel_str}:{line_of(cleaned, selector.end() + result.start())}: unknown selector icon {name!r}")

    # 1. Multiline direct icon / glyph helper calls (including `if`/`else` branches and local bindings).
    for pat, arg_idx, direct_only, kind in CALL_CHECKS:
        for m in pat.finditer(cleaned):
            prefix = cleaned[max(0, m.start() - 12) : m.start()]
            if re.search(r"\bfn\s+$", prefix):
                continue
            open_idx = m.end() - 1
            close_idx = find_matching(cleaned, open_idx, "(", ")")
            args = split_top_level_args(cleaned[open_idx + 1 : close_idx])
            if arg_idx >= len(args):
                continue
            arg_expr = args[arg_idx]
            use_bindings = None if arg_expr.strip().startswith('"') else get_bindings()
            for name in extract_branch_icon_literals(arg_expr, use_bindings, m.start()):
                if not name:
                    continue
                checked += 1
                valid = INVAR_ICONS if direct_only else pkg_valid
                if name not in valid:
                    errors.append(f"{rel_str}:{line_of(cleaned, m.start())}: unknown {kind} {name!r}")

    # 2. `icon=...` / `icon: ...` / JSX `icon={"..."}` / `icon={if ...}` / `icon={local_var}`.
    for m in ICON_PROP_PAT.finditer(cleaned):
        val_start = m.end()
        if val_start >= len(cleaned):
            continue
        if cleaned[val_start] == "{":
            end = find_matching(cleaned, val_start, "{", "}")
            expr = cleaned[val_start + 1 : end]
        else:
            expr, _ = read_arg_expr(cleaned, val_start)
        target_valid = arc_valid if is_in_cross_pkg_icon_call(cleaned, m.start()) else pkg_valid
        use_bindings = None if expr.strip().startswith('"') else get_bindings()
        for name in extract_branch_icon_literals(expr, use_bindings, m.start()):
            if not name or (rel_str, name) in NON_ICON_PROPS:
                continue
            checked += 1
            if name not in target_valid and not names_picture(name):
                errors.append(f"{rel_str}:{line_of(cleaned, m.start())}: unknown icon prop {name!r}")

    # 3. `leading=` / `trailing=` on known icon-accepting button/action calls.
    for m in LEAD_TRAIL_PROP_PAT.finditer(cleaned):
        if not is_in_icon_lt_call(cleaned, m.start()):
            continue
        val_start = m.end()
        if val_start >= len(cleaned):
            continue
        if cleaned[val_start] == "{":
            end = find_matching(cleaned, val_start, "{", "}")
            expr = cleaned[val_start + 1 : end]
        else:
            expr, _ = read_arg_expr(cleaned, val_start)
        target_valid = arc_valid if is_in_cross_pkg_icon_call(cleaned, m.start()) else pkg_valid
        use_bindings = None if expr.strip().startswith('"') else get_bindings()
        for name in extract_branch_icon_literals(expr, use_bindings, m.start()):
            if not name or (rel_str, name) in NON_ICON_PROPS:
                continue
            checked += 1
            if name not in target_valid and not names_picture(name):
                errors.append(f"{rel_str}:{line_of(cleaned, m.start())}: unknown icon prop {name!r}")

    return checked, errors


def main() -> int:
    glyph_keys, aliases = parse_arc_glyphs()
    arc_valid = INVAR_ICONS | glyph_keys | set(aliases.keys())
    arc_valid |= {src + "-filled" for src, dst in aliases.items() if dst + "-filled" in INVAR_ICONS}
    errors: list[str] = []

    for alias_src, alias_dst in sorted(aliases.items()):
        if alias_dst not in (INVAR_ICONS | glyph_keys):
            errors.append(
                f"packages/arc_parts/src/glyphs.pion: symbol_name alias {alias_src!r} -> unknown target {alias_dst!r}"
            )

    files = sorted(list(ROOT.glob("packages/arc/src/*.pion")) + list(ROOT.glob("packages/arc_*/src/*.pion")))
    checked = 0
    for path in files:
        rel = path.relative_to(ROOT)
        rel_str = rel.as_posix()
        cleaned = strip_comments_preserve_lines(path.read_text())
        scoped = path.parent == PARTS and path.name in {"glyphs.pion", "glyphs_test.pion", "icon_names_test.pion"}
        for match in re.finditer(r'\b(?:import\s+"(icons|invar_icons)"|(icons|invar_icons)\s*::)', cleaned):
            if not scoped or "icons" in match.groups():
                errors.append(f"{rel_str}:{line_of(cleaned, match.start())}: use arc_parts for icons")
        if path.name.endswith("_test.pion"):
            continue
        pkg_valid = arc_valid
        file_checked, file_errors = scan_source(rel_str, pkg_valid, arc_valid, "", cleaned=cleaned)
        checked += file_checked
        errors.extend(file_errors)

    for manifest in ROOT.glob("packages/*/pion.toml"):
        if manifest.parent.name != "arc_parts" and re.search(r"^\s*(?:invar_icons|icons)\s*=", manifest.read_text(), re.M):
            errors.append(f"{manifest.relative_to(ROOT)}: only arc_parts may depend on icons")
    if errors:
        print(f"check_icons: {len(errors)} icon error(s):", file=sys.stderr)
        for err in errors:
            print(f"  {err}", file=sys.stderr)
        return 1

    print(
        f"check_icons: ok ({checked} literal icon refs checked; "
        f"{len(INVAR_ICONS)} invar icons, {len(glyph_keys)} arc glyphs, {len(aliases)} aliases)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
