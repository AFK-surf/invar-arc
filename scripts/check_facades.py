#!/usr/bin/env python3
"""Verify that public facade functions in packages/arc and packages/arc_blocks
forward all parameters of their inner package targets with matching defaults."""
from __future__ import annotations

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FACADE_DIRS = [ROOT / "packages/arc/src", ROOT / "packages/arc_blocks/src"]
PACKAGES_DIR = ROOT / "packages"


def find_matching_paren(text: str, open_idx: int) -> int:
    depth = 0
    in_str = False
    esc = False
    i = open_idx
    n = len(text)
    while i < n:
        ch = text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        else:
            if ch == "/" and i + 1 < n and text[i + 1] == "/":
                nl = text.find("\n", i)
                i = n if nl == -1 else nl
                continue
            if ch == '"':
                in_str = True
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    return i
        i += 1
    return -1


def split_top_level(s: str) -> list[str]:
    out: list[str] = []
    start = 0
    depth_p = depth_b = depth_c = 0
    in_str = False
    esc = False
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        else:
            if ch == "/" and i + 1 < n and s[i + 1] == "/":
                nl = s.find("\n", i)
                i = n if nl == -1 else nl
                continue
            if ch == '"':
                in_str = True
            elif ch == "(":
                depth_p += 1
            elif ch == ")":
                depth_p -= 1
            elif ch == "[":
                depth_b += 1
            elif ch == "]":
                depth_b -= 1
            elif ch == "{":
                depth_c += 1
            elif ch == "}":
                depth_c -= 1
            elif ch == "," and depth_p == 0 and depth_b == 0 and depth_c == 0:
                part = s[start:i].strip()
                if part:
                    out.append(part)
                start = i + 1
        i += 1
    tail = s[start:].strip()
    if tail:
        out.append(tail)
    return out


def strip_comments(s: str) -> str:
    lines = []
    for line in s.splitlines():
        in_str = False
        esc = False
        out = []
        i = 0
        while i < len(line):
            ch = line[i]
            if in_str:
                out.append(ch)
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
            else:
                if ch == "/" and i + 1 < len(line) and line[i + 1] == "/":
                    break
                out.append(ch)
                if ch == '"':
                    in_str = True
            i += 1
        lines.append("".join(out))
    return "\n".join(lines)


def parse_params(param_str: str) -> dict[str, tuple[str, str | None]]:
    """Return {name: (kind, default_or_none)} where kind is '~' | '?' | 'pos'."""
    params: dict[str, tuple[str, str | None]] = {}
    cleaned = strip_comments(param_str)
    for raw in split_top_level(cleaned):
        raw = raw.strip()
        if not raw:
            continue
        # Remove leading 'into '
        if raw.startswith("into "):
            raw = raw[5:].strip()
        # Split on top-level '=' for default
        eq_idx = -1
        dp = db = dc = 0
        in_str = False
        esc = False
        for idx, ch in enumerate(raw):
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
            else:
                if ch == '"':
                    in_str = True
                elif ch == "(":
                    dp += 1
                elif ch == ")":
                    dp -= 1
                elif ch == "[":
                    db += 1
                elif ch == "]":
                    db -= 1
                elif ch == "{":
                    dc += 1
                elif ch == "}":
                    dc -= 1
                elif ch == "=" and dp == 0 and db == 0 and dc == 0:
                    eq_idx = idx
                    break
        lhs = raw[:eq_idx].strip() if eq_idx != -1 else raw
        default = raw[eq_idx + 1 :].strip() if eq_idx != -1 else None
        if ":" not in lhs:
            continue
        name_part = lhs.split(":", 1)[0].strip()
        if name_part.endswith("~"):
            params[name_part[:-1].strip()] = ("~", default)
        elif name_part.endswith("?"):
            params[name_part[:-1].strip()] = ("?", default)
        else:
            params[name_part] = ("pos", default)
    return params


def normalize_default(val: str, pkg_name: str) -> str:
    v = re.sub(r"\s+", " ", val.strip())
    # Strip module prefix matching the inner package (e.g., arc_actions::ArcTone::Danger -> ArcTone::Danger)
    v = re.sub(rf"\b{re.escape(pkg_name)}::", "", v)
    # Collapse leading/trailing spacing around punctuation lightly
    v = re.sub(r"\s*,\s*", ", ", v)
    v = re.sub(r"\(\s+", "(", v)
    v = re.sub(r"\s+\)", ")", v)
    # Ignore parameter names inside closure literals like fn(_a : T) vs fn(_x : T)
    if v.startswith("fn(") and v.endswith("}"):
        v = re.sub(r"fn\([^)]*\)", "fn(...)", v, count=1)
        # Also normalize struct/enum prefixes inside closure body? Keep body stripped of whitespace diff
    return v


def find_matching_brace(text: str, open_idx: int) -> int:
    depth = 0
    in_str = False
    esc = False
    i = open_idx
    n = len(text)
    while i < n:
        ch = text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        else:
            if ch == "/" and i + 1 < n and text[i + 1] == "/":
                nl = text.find("\n", i)
                i = n if nl == -1 else nl
                continue
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return i
        i += 1
    return -1


def parse_call_arg(raw: str) -> tuple[str | None, str, str]:
    """Parse one call argument as (name_or_none, op, expr)."""
    cleaned = strip_comments(raw).strip()
    m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*(\?=|=)(?!=)\s*(.+)$", cleaned, re.S)
    if m:
        return (m.group(1), m.group(2), re.sub(r"\s+", " ", m.group(3).strip()))
    sm = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)~$", cleaned)
    if sm:
        name = sm.group(1)
        return (name, "~", name)
    return (None, "", re.sub(r"\s+", " ", cleaned))


def find_target_calls(
    body: str,
    pkg: str,
    target: str,
) -> list[tuple[list[tuple[str | None, str, str]], dict[str, set[str]], set[str]]]:
    """Find direct calls to `pkg::target[...](...)` in `body`, tracking enclosing `match` arms."""
    calls: list[tuple[list[tuple[str | None, str, str]], dict[str, set[str]], set[str]]] = []
    match_re = re.compile(r"\bmatch\s+([A-Za-z_][A-Za-z0-9_]*)\s*\{")
    some_arm_re = re.compile(r"\bSome\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)\s*=>")
    none_arm_re = re.compile(r"\bNone\s*=>")
    call_re = re.compile(rf"\b{re.escape(pkg)}::{re.escape(target)}(?:\[[^\]]*\])?\(")

    brace_depth = 0
    match_stack: list[dict] = []
    in_str = False
    esc = False
    i = 0
    n = len(body)
    while i < n:
        ch = body[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            i += 1
            continue
        if ch == "/" and i + 1 < n and body[i + 1] == "/":
            nl = body.find("\n", i)
            i = n if nl == -1 else nl
            continue
        if ch == '"':
            in_str = True
            i += 1
            continue

        # Check `match <param> {` before advancing past `{`.
        mm = match_re.match(body, i)
        if mm and (i == 0 or not (body[i - 1].isalnum() or body[i - 1] == "_")):
            match_stack.append({
                "param": mm.group(1),
                "depth": brace_depth + 1,
                "arm": None,
                "alias": None,
            })
            brace_depth += 1
            i = mm.end()
            continue

        if match_stack and brace_depth == match_stack[-1]["depth"]:
            top = match_stack[-1]
            sm = some_arm_re.match(body, i)
            if sm and (i == 0 or not (body[i - 1].isalnum() or body[i - 1] == "_")):
                top["arm"] = "Some"
                top["alias"] = sm.group(1)
                i = sm.end()
                continue
            nm = none_arm_re.match(body, i)
            if nm and (i == 0 or not (body[i - 1].isalnum() or body[i - 1] == "_")):
                top["arm"] = "None"
                top["alias"] = None
                i = nm.end()
                continue
            if body.startswith("=>", i):
                # Only reset when not inside a nested expression arrow (we are at match arm brace depth).
                top["arm"] = None
                top["alias"] = None
                i += 2
                continue

        # Check call to `pkg::target[...](...)`.
        cm = call_re.match(body, i)
        if cm and (i == 0 or not (body[i - 1].isalnum() or body[i - 1] == "_")):
            open_paren = cm.end() - 1
            close_paren = find_matching_paren(body, open_paren)
            if close_paren == -1:
                i = cm.end()
                continue
            args = [parse_call_arg(a) for a in split_top_level(body[open_paren + 1 : close_paren])]
            some_aliases: dict[str, set[str]] = {}
            none_params: set[str] = set()
            for ctx in match_stack:
                if ctx["arm"] == "Some" and ctx["alias"]:
                    some_aliases.setdefault(ctx["param"], set()).add(ctx["alias"])
                elif ctx["arm"] == "None":
                    none_params.add(ctx["param"])
            calls.append((args, some_aliases, none_params))
            i = close_paren + 1
            continue

        if ch == "{":
            brace_depth += 1
        elif ch == "}":
            if match_stack and brace_depth == match_stack[-1]["depth"]:
                match_stack.pop()
            brace_depth = max(0, brace_depth - 1)
        i += 1
    return calls


def index_package_fns(packages_dir: pathlib.Path | None = None) -> tuple[
    dict[tuple[str, str], tuple[pathlib.Path, int, dict[str, tuple[str, str | None]]]],
    dict[tuple[str, str], str],
]:
    pkg_root = PACKAGES_DIR if packages_dir is None else packages_dir
    idx: dict[tuple[str, str], tuple[pathlib.Path, int, dict[str, tuple[str, str | None]]]] = {}
    consts: dict[tuple[str, str], str] = {}
    fn_re = re.compile(r"^pub fn ([A-Za-z_][A-Za-z0-9_]*)(?:\[[^\]]*\])?\(", re.M)
    const_re = re.compile(r"^(?:pub )?let ([A-Za-z_][A-Za-z0-9_]*)\s*:\s*[A-Za-z0-9_:]+\s*=\s*([^\n]+)", re.M)
    for pkg_dir in sorted(pkg_root.iterdir()):
        src = pkg_dir / "src"
        if not src.is_dir():
            continue
        pkg = pkg_dir.name
        if pkg in ("arc", "arc_blocks", "arc_shots", "arc_showcase_app"):
            continue
        for f in sorted(src.glob("*.pion")):
            if f.name.endswith("_test.pion"):
                continue
            text = f.read_text(encoding="utf-8")
            for cm in const_re.finditer(text):
                val = strip_comments(cm.group(2)).strip()
                if is_simple_scalar_default(val):
                    consts[(pkg, cm.group(1))] = val
            for m in fn_re.finditer(text):
                name = m.group(1)
                close = find_matching_paren(text, m.end() - 1)
                if close == -1:
                    continue
                line = text.count("\n", 0, m.start()) + 1
                params = parse_params(text[m.end() : close])
                idx[(pkg, name)] = (f, line, params)
    return idx, consts


def is_simple_scalar_default(v: str) -> bool:
    if re.fullmatch(r"-?(?:0x[0-9A-Fa-f]+|\d+(?:\.\d+)?)L?", v):
        return True
    if v in ("true", "false"):
        return True
    if re.fullmatch(r'"(?:[^"\\]|\\.)*"', v):
        return True
    if re.fullmatch(r"\.[A-Za-z_][A-Za-z0-9_]*", v):
        return True
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_:]*::[A-Za-z_][A-Za-z0-9_]*", v):
        return True
    if re.fullmatch(
        r"(?:\.Is|view::Live::Is)\((?:-?(?:0x[0-9A-Fa-f]+|\d+(?:\.\d+)?)L?|true|false|\"(?:[^\"\\]|\\.)*\"|\.[A-Za-z0-9_]+|[A-Za-z_][A-Za-z0-9_:]*::[A-Za-z_][A-Za-z0-9_]*)\)",
        v,
    ):
        return True
    return False


def check_facade_tree(
    root: pathlib.Path | None = None,
    packages_dir: pathlib.Path | None = None,
    facade_dirs: list[pathlib.Path] | None = None,
) -> tuple[int, list[str]]:
    base_root = ROOT if root is None else root
    pkg_dir = PACKAGES_DIR if packages_dir is None else packages_dir
    f_dirs = FACADE_DIRS if facade_dirs is None else facade_dirs
    inner, consts = index_package_fns(pkg_dir)
    # Explicitly exempt low-level internal builder functions whose facades expose curated subsets
    EXEMPT_MISSING = {
        ("packages/arc/src/arc.pion", "button_node"),
        ("packages/arc/src/charts.pion", "tip_row"),
    }
    fn_re = re.compile(r"^pub fn ([A-Za-z_][A-Za-z0-9_]*)(?:\[[^\]]*\])?\(", re.M)
    doc_ref_re = re.compile(r"/// See `([a-z0-9_]+)::([A-Za-z_][A-Za-z0-9_]*)`\.")
    issues: list[str] = []
    checked = 0
    seen_facade_refs: dict[str, set[tuple[str, str]]] = {}

    for d in f_dirs:
        facade_pkg = d.parent.name
        seen_for_pkg = seen_facade_refs.setdefault(facade_pkg, set())
        for f in sorted(d.glob("*.pion")):
            if f.name.endswith("_test.pion"):
                continue
            text = f.read_text(encoding="utf-8")
            rel = f.relative_to(base_root)
            for m in fn_re.finditer(text):
                fname = m.group(1)
                # Look at preceding doc line for `/// See \`pkg::Fn\`.`
                line_start = text.rfind("\n", 0, m.start()) + 1
                prev_end = max(0, line_start - 1)
                prev_start = text.rfind("\n", 0, prev_end - 1) + 1 if prev_end > 0 else 0
                prev_line = text[prev_start:prev_end].strip()
                dm = doc_ref_re.search(prev_line)
                if not dm:
                    continue
                pkg, target = dm.group(1), dm.group(2)
                if (pkg, target) not in inner:
                    continue
                checked += 1
                seen_for_pkg.add((pkg, target))
                close = find_matching_paren(text, m.end() - 1)
                if close == -1:
                    continue
                fline = text.count("\n", 0, m.start()) + 1
                fparams = parse_params(text[m.end() : close])
                ipath, iline, iparams = inner[(pkg, target)]
                irel = ipath.relative_to(base_root)

                # Ignore positional args when comparing named/optional params
                fpos = [k for k, v in fparams.items() if v[0] == "pos"]
                ipos = [k for k, v in iparams.items() if v[0] == "pos"]
                fnamed = {k: v for k, v in fparams.items() if v[0] in ("~", "?")}
                inamed = {k: v for k, v in iparams.items() if v[0] in ("~", "?")}
                is_exempt = (str(rel), fname) in EXEMPT_MISSING

                missing = [k for k in inamed if k not in fnamed]
                extra = [k for k in fnamed if k not in inamed]
                if missing and not is_exempt:
                    issues.append(f"MISSING  {rel}:{fline} {fname} (vs {irel}:{iline} {pkg}::{target}): {', '.join(missing)}")
                if extra:
                    issues.append(f"EXTRA    {rel}:{fline} {fname} (vs {irel}:{iline} {pkg}::{target}): {', '.join(extra)}")

                for k in inamed:
                    if k not in fnamed:
                        continue
                    fk, fdef = fnamed[k]
                    ik, idef = inamed[k]
                    if fdef is None or idef is None:
                        continue
                    nf = normalize_default(fdef, pkg)
                    ni = normalize_default(idef, pkg)
                    if (pkg, ni) in consts:
                        ni = normalize_default(consts[(pkg, ni)], pkg)
                    if nf != ni and (is_simple_scalar_default(nf) or is_simple_scalar_default(ni)):
                        # Normalize bare enum variant `.Foo` vs `Foo` or `Type::Foo`
                        if nf.startswith(".") and (ni == nf[1:] or ni.endswith("::" + nf[1:])):
                            continue
                        if ni.startswith(".") and (nf == ni[1:] or nf.endswith("::" + ni[1:])):
                            continue
                        if nf.startswith("view::Live::Is(") and nf.endswith(")"):
                            nf_live = ".Is(" + nf[len("view::Live::Is(") :]
                        else:
                            nf_live = nf
                        if ni.startswith("view::Live::Is(") and ni.endswith(")"):
                            ni_live = ".Is(" + ni[len("view::Live::Is(") :]
                        else:
                            ni_live = ni
                        if nf_live == ni_live:
                            continue
                        if nf_live.startswith(".Is(") and ni_live.startswith(".Is(") and nf_live.endswith(")") and ni_live.endswith(")"):
                            inner_f = nf_live[4:-1]
                            inner_i = ni_live[4:-1]
                            if inner_f.startswith(".") and (inner_i == inner_f[1:] or inner_i.endswith("::" + inner_f[1:])):
                                continue
                            if inner_i.startswith(".") and (inner_f == inner_i[1:] or inner_f.endswith("::" + inner_i[1:])):
                                continue
                        issues.append(f"DEFAULT  {rel}:{fline} {fname}.{k}: facade={nf} vs inner={ni} ({irel}:{iline})")

                # Verify the facade body forwards every parameter faithfully to `pkg::target(...)`.
                if not is_exempt:
                    brace = text.find("{", close + 1)
                    end_brace = find_matching_brace(text, brace) if brace != -1 else -1
                    if brace == -1 or end_brace == -1:
                        issues.append(f"NO_BODY  {rel}:{fline} {fname}: could not locate function body")
                    else:
                        body = text[brace + 1 : end_brace]
                        calls = find_target_calls(body, pkg, target)
                        if not calls:
                            issues.append(f"NO_CALL  {rel}:{fline} {fname}: body does not call {pkg}::{target}")
                        else:
                            ever_forwarded: set[str] = set()
                            flagged_missing: set[str] = set()
                            for args, some_aliases, none_params in calls:
                                seen_args: set[str] = set()
                                pos_idx = 0
                                for arg_name, _op, arg_val in args:
                                    if arg_name is None:
                                        if pos_idx < len(ipos):
                                            target_pos = ipos[pos_idx]
                                            if target_pos in fpos:
                                                allowed_refs = {target_pos} | some_aliases.get(target_pos, set())
                                                expr_no_str = re.sub(r'"(?:[^"\\]|\\.)*"', '""', arg_val)
                                                refs = re.findall(r"(?<![A-Za-z0-9_])[A-Za-z_][A-Za-z0-9_]*(?![A-Za-z0-9_])", expr_no_str)
                                                if not any(r in allowed_refs for r in refs):
                                                    issues.append(
                                                        f"FORWARD_POS_BAD {rel}:{fline} {fname}[{pos_idx}] ({target_pos}): passed {arg_val!r} (expected {target_pos})"
                                                    )
                                        pos_idx += 1
                                        continue
                                    if arg_name in seen_args:
                                        issues.append(
                                            f"FORWARD_DUP {rel}:{fline} {fname}.{arg_name}: duplicate argument in call to {pkg}::{target}"
                                        )
                                        continue
                                    seen_args.add(arg_name)
                                    if arg_name not in inamed:
                                        issues.append(
                                            f"FORWARD_EXTRA {rel}:{fline} {fname}.{arg_name}: unknown argument passed to {pkg}::{target}"
                                        )
                                        continue
                                    if arg_name not in fnamed:
                                        issues.append(
                                            f"FORWARD_BAD {rel}:{fline} {fname}.{arg_name}: passed {arg_val!r} without facade parameter"
                                        )
                                        continue
                                    allowed = {arg_name} | some_aliases.get(arg_name, set())
                                    if arg_val not in allowed:
                                        issues.append(
                                            f"FORWARD_BAD {rel}:{fline} {fname}.{arg_name}: passed {arg_val!r} (expected {arg_name})"
                                        )
                                for k in fnamed:
                                    if k in seen_args:
                                        ever_forwarded.add(k)
                                    elif k not in none_params and k not in flagged_missing:
                                        flagged_missing.add(k)
                                        issues.append(
                                            f"FORWARD_MISSING {rel}:{fline} {fname}.{k}: not forwarded to {pkg}::{target}"
                                        )
                            for k in fnamed:
                                if k not in ever_forwarded and k not in flagged_missing:
                                    issues.append(
                                        f"FORWARD_MISSING {rel}:{fline} {fname}.{k}: never forwarded to {pkg}::{target}"
                                    )

    # Check required facade exports against catalog files when present.
    catalog_checks = [
        ("arc", base_root / "catalog/components.json", "components"),
        ("arc_blocks", base_root / "catalog/blocks.json", "blocks"),
    ]
    for facade_pkg, cat_path, key in catalog_checks:
        if facade_pkg not in seen_facade_refs or not cat_path.is_file():
            continue
        data = json.loads(cat_path.read_text(encoding="utf-8"))
        entries = data.get(key, []) if isinstance(data, dict) else []
        seen_for_pkg = seen_facade_refs[facade_pkg]
        for entry in entries:
            if entry.get("status") != "done":
                continue
            epkg = entry.get("package")
            etag = entry.get("tag")
            eslug = entry.get("slug", "")
            if not epkg or not etag:
                continue
            if (epkg, etag) not in seen_for_pkg:
                issues.append(
                    f"MISSING_FACADE {cat_path.relative_to(base_root)} {eslug}: missing {epkg}::{etag} in {facade_pkg} facade"
                )

    return checked, issues


def main() -> int:
    checked, issues = check_facade_tree()
    print(f"check_facades: checked {checked} facade functions, {len(issues)} issue(s)")
    for line in issues:
        print(f"  {line}")
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
