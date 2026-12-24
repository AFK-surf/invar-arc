#!/usr/bin/env python3
"""Verify every literal icon name in packages/arc/src/*.pion and packages/arc_*/src/*.pion resolves.

Checks direct `icons::icon_node` / `icons::icon_shapes` calls against Invar's
117-name `icons::icon_names()` table, and Arc glyph helpers / `icon=`,
`leading=`, `trailing=` keyword arguments (including multiline calls, JSX
`icon={"..."}`, `if`/`else`/`match` string branches, and local `let` string
variable bindings) against Invar's names unioned with
`packages/arc_parts/src/glyphs.pion` (`glyph_path` keys and `symbol_name`
aliases). Stdlib only.
"""

from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Snapshot of `icons::icon_names()` from invar 566167fa450ef53fbfdd0ced2b73ff7584fa7591.
INVAR_ICONS = frozenset(
    """
    airdrop alert-circle alert-triangle archive arrow-down arrow-left arrow-right
    arrow-up-right arrow-up at-sign bell-off bell bluetooth bookmark-filled
    bookmark bug calendar camera chat check-circle check chevron-down chevron-left
    chevron-right chevron-up chevrons-up-down circle clock close code command
    compose copy database download edit eraser external-link eye-off eye file-code
    file-text file filter folder-plus folder git-branch git-pr globe hash
    heart-filled heart home image inbox info key layers-filled layers layout-grid
    link list lock mail menu mic-off mic minus moon-filled moon more-horizontal
    more-vertical palette panel-left panel-right paperclip pause pen phone pin play
    plus redo refresh reply search send server settings-filled settings share
    shield sidebar sliders-filled sliders sparkles-filled sparkles square
    star-filled star stop sun-filled sun tag terminal trash undo unlock upload
    user-plus user users video volume-mute volume wifi zap
    """.split()
)


def parse_arc_glyphs() -> tuple[set[str], dict[str, str]]:
    glyphs_path = ROOT / "packages/arc_parts/src/glyphs.pion"
    text = glyphs_path.read_text(encoding="utf-8")

    m_path = re.search(r"fn glyph_path\([^)]*\)\s*->\s*String\s*\{(.*?)\n\}", text, re.S)
    if not m_path:
        raise RuntimeError("Could not locate glyph_path() in glyphs.pion")
    glyph_keys = set(re.findall(r'^\s*"([^"]+)"\s*=>', m_path.group(1), re.M))

    m_alias = re.search(r"fn symbol_name\([^)]*\)\s*->\s*String\s*\{(.*?)\n\}", text, re.S)
    if not m_alias:
        raise RuntimeError("Could not locate symbol_name() in glyphs.pion")
    aliases = dict(re.findall(r'^\s*"([^"]+)"\s*=>\s*"([^"]+)"', m_alias.group(1), re.M))
    return glyph_keys, aliases


def parse_local_glyphs(rel_path: str) -> set[str]:
    path = ROOT / rel_path
    if not path.exists():
        return set()
    text = path.read_text(encoding="utf-8")
    m = re.search(
        r"(?:pub\s+)?fn\s+(?:glyph|[a-z_]*glyph_path|extra_icon_path)\([^)]*\).*?match name \{(.*?)\n  \}",
        text,
        re.S,
    )
    if not m:
        return set()
    names: set[str] = set()
    for line in m.group(1).splitlines():
        if "=>" in line:
            lhs = line.split("=>", 1)[0]
            names.update(re.findall(r'"([^"]+)"', lhs))
    return names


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


def strip_comments_preserve_lines(text: str) -> str:
    """Replace `//` line comments with spaces while keeping newlines and string literals intact."""
    out: list[str] = []
    i = 0
    n = len(text)
    in_str = False
    esc = False
    while i < n:
        ch = text[i]
        if in_str:
            out.append(ch)
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            i += 1
            continue
        if ch == '"':
            in_str = True
            out.append(ch)
            i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] != "\n":
                out.append(" ")
                i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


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
            if not re.match(r"else\b", text[j:]):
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
    (re.compile(r"\bicons::icon_node\s*\("), 1, True, "invar icon in direct icons:: call"),
    (re.compile(r"\bicons::icon_shapes\s*\("), 0, True, "invar icon in direct icons:: call"),
    (re.compile(r"\bglyph_node\s*\("), 1, False, "glyph/icon"),
    (re.compile(r"\bglyph_shapes\s*\("), 0, False, "glyph/icon"),
    (re.compile(r"\bglyph_paths\s*\("), 0, False, "glyph/icon"),
    (re.compile(r"\bglyph\s*\("), 1, False, "glyph/icon"),
)

# `icon=...`, `icon: ...`, and JSX `icon={"..."}` / `icon={if ...}`.
ICON_PROP_PAT = re.compile(r"(?<![A-Za-z0-9_])icon\s*[=:]\s*")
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


def scan_source(rel_str: str, pkg_valid: set[str], arc_valid: set[str], raw_text: str) -> tuple[int, list[str]]:
    cleaned = strip_comments_preserve_lines(raw_text)
    bindings = parse_local_bindings(cleaned)
    errors: list[str] = []
    checked = 0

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
            for name in extract_branch_icon_literals(args[arg_idx], bindings, m.start()):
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
        for name in extract_branch_icon_literals(expr, bindings, m.start()):
            if not name or (rel_str, name) in NON_ICON_PROPS:
                continue
            checked += 1
            if name not in target_valid:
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
        for name in extract_branch_icon_literals(expr, bindings, m.start()):
            if not name or (rel_str, name) in NON_ICON_PROPS:
                continue
            checked += 1
            if name not in target_valid:
                errors.append(f"{rel_str}:{line_of(cleaned, m.start())}: unknown icon prop {name!r}")

    return checked, errors


def main() -> int:
    glyph_keys, aliases = parse_arc_glyphs()
    local_by_pkg = {
        "arc_surfaces": parse_local_glyphs("packages/arc_surfaces/src/00_parts.pion"),
        "arc_audio": parse_local_glyphs("packages/arc_audio/src/00_parts.pion"),
        "arc_blocks_commerce": parse_local_glyphs("packages/arc_blocks_commerce/src/00_parts.pion"),
        "arc_blocks_data": parse_local_glyphs("packages/arc_blocks_data/src/00_parts.pion"),
        "arc_blocks_workspace": parse_local_glyphs("packages/arc_blocks_workspace/src/00_parts.pion"),
        "arc_blocks_ai": parse_local_glyphs("packages/arc_blocks_ai/src/00_parts.pion"),
        "arc_screens": parse_local_glyphs("packages/arc_screens/src/00_parts.pion"),
    }
    arc_valid = INVAR_ICONS | glyph_keys | set(aliases.keys())
    errors: list[str] = []

    for alias_src, alias_dst in sorted(aliases.items()):
        if alias_dst not in (INVAR_ICONS | glyph_keys):
            errors.append(
                f"packages/arc_parts/src/glyphs.pion: symbol_name alias {alias_src!r} -> unknown target {alias_dst!r}"
            )

    files = sorted(list(ROOT.glob("packages/arc/src/*.pion")) + list(ROOT.glob("packages/arc_*/src/*.pion")))
    checked = 0
    for path in files:
        if path.name.endswith("_test.pion"):
            continue
        rel = path.relative_to(ROOT)
        rel_str = rel.as_posix()
        pkg = rel.parts[1]
        pkg_valid = arc_valid | local_by_pkg.get(pkg, set())
        file_checked, file_errors = scan_source(rel_str, pkg_valid, arc_valid, path.read_text(encoding="utf-8"))
        checked += file_checked
        errors.extend(file_errors)

    if errors:
        print(f"check_icons: {len(errors)} unknown icon name(s) found:", file=sys.stderr)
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
