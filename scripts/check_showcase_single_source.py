#!/usr/bin/env python3
"""Verify all 224 catalogue components share `arc_showcase::preview_for_slug` as their single source.

Asserts:
  1. Every slug in `catalog/components.json` has a non-comment match arm in `packages/arc_showcase/src/previews*.pion`.
  2. Every entry in `v2ca_catalog()` inside `packages/arc_shots/src/v2_components_all.pion` is unique and uses `"showcase"`.
  3. No side-road override cases remain in `try_override` / `v2ca_override` inside `v2_components_all.pion`.
  4. The real dispatch chain passes the loop's `slug` variable unshadowed into `v2ca_render`, `v2ca_showcase`,
     and `arc_showcase::preview_for_slug`, then mounts the preview stage via `arc_showcase::mount_preview_stage`.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys


def strip_comments(text: str) -> str:
    """Strip `//` and `/* ... */` comments while preserving string literals."""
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
        else:
            if ch == "/" and i + 1 < n and text[i + 1] == "/":
                while i < n and text[i] != "\n":
                    i += 1
                continue
            if ch == "/" and i + 1 < n and text[i + 1] == "*":
                i += 2
                while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                    if text[i] == "\n":
                        out.append("\n")
                    i += 1
                i += 2
                continue
            if ch == '"':
                in_str = True
            out.append(ch)
            i += 1
    return "".join(out)


def find_matching_delim(text: str, open_idx: int, open_ch: str, close_ch: str) -> int:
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
            if ch == '"':
                in_str = True
            elif ch == open_ch:
                depth += 1
            elif ch == close_ch:
                depth -= 1
                if depth == 0:
                    return i
        i += 1
    return -1


def split_top_level_args(s: str) -> list[str]:
    out: list[str] = []
    start = 0
    dp = db = dc = 0
    in_str = False
    esc = False
    for i, ch in enumerate(s):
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
            elif ch == "," and dp == 0 and db == 0 and dc == 0:
                part = s[start:i].strip()
                if part:
                    out.append(part)
                start = i + 1
    tail = s[start:].strip()
    if tail:
        out.append(tail)
    return out


def extract_fn(clean_text: str, name: str) -> tuple[list[str], str] | None:
    m = re.search(rf"(?m)^(?:pub\s+)?fn\s+{re.escape(name)}\s*\(", clean_text)
    if not m:
        return None
    open_p = m.end() - 1
    close_p = find_matching_delim(clean_text, open_p, "(", ")")
    if close_p == -1:
        return None
    param_names = []
    for raw in split_top_level_args(clean_text[open_p + 1 : close_p]):
        pname = raw.split(":", 1)[0].strip()
        if pname.startswith("into "):
            pname = pname[5:].strip()
        pname = pname.rstrip("~?")
        param_names.append(pname)
    open_b = clean_text.find("{", close_p + 1)
    if open_b == -1:
        return None
    close_b = find_matching_delim(clean_text, open_b, "{", "}")
    if close_b == -1:
        return None
    return param_names, clean_text[open_b + 1 : close_b]


def find_calls(clean_text: str, callee: str) -> list[list[str]]:
    out: list[list[str]] = []
    rx = re.compile(rf"(?<![A-Za-z0-9_]){re.escape(callee)}\s*\(")
    for m in rx.finditer(clean_text):
        open_p = m.end() - 1
        close_p = find_matching_delim(clean_text, open_p, "(", ")")
        if close_p == -1:
            continue
        out.append(split_top_level_args(clean_text[open_p + 1 : close_p]))
    return out


def is_reassigned_or_shadowed(body: str, var_name: str, skip_first_let_match: str = "") -> bool:
    esc = re.escape(var_name)
    if re.search(rf"\blet\s+(?:mut\s+)?{esc}\b", body):
        return True
    # Match plain assignment `var = ...` (exclude `==`, `!=`, `<=`, `>=`, `=>`).
    for m in re.finditer(rf"(?<![A-Za-z0-9_.]){esc}\s*=(?![=>])", body):
        # Ignore named call arguments inside parentheses? Check line/prefix context conservatively:
        before = body[max(0, m.start() - 2) : m.start()]
        if before.endswith("!") or before.endswith("<") or before.endswith(">"):
            continue
        return True
    _ = skip_first_let_match
    return False


def check_dispatch_path(raw_text: str) -> list[str]:
    """Verify the real rendering dispatch forwards the loop's `slug` variable unchanged."""
    clean = strip_comments(raw_text)
    errors: list[str] = []

    showcase_fn = extract_fn(clean, "v2ca_showcase")
    if showcase_fn is None:
        errors.append("could not locate fn v2ca_showcase")
    else:
        s_params, s_body = showcase_fn
        if len(s_params) < 2:
            errors.append(f"v2ca_showcase expected >= 2 params, got {s_params}")
        else:
            s_slug = s_params[1]
            if is_reassigned_or_shadowed(s_body, s_slug):
                errors.append(f"v2ca_showcase reassigns or shadows slug parameter {s_slug!r}")
            p_calls = find_calls(s_body, "arc_showcase::preview_for_slug")
            if not p_calls:
                errors.append("v2ca_showcase does not call arc_showcase::preview_for_slug")
            for args in p_calls:
                if len(args) != 1 or args[0].strip() != s_slug:
                    errors.append(
                        f"v2ca_showcase calls arc_showcase::preview_for_slug({', '.join(args)}), expected ({s_slug})"
                    )
            if not find_calls(s_body, "arc_showcase::mount_preview_stage"):
                errors.append("v2ca_showcase does not call arc_showcase::mount_preview_stage")

    render_fn = extract_fn(clean, "v2ca_render")
    if render_fn is None:
        errors.append("could not locate fn v2ca_render")
    else:
        r_params, r_body = render_fn
        if len(r_params) < 3:
            errors.append(f"v2ca_render expected >= 3 params, got {r_params}")
        else:
            r_slug = r_params[2]
            if is_reassigned_or_shadowed(r_body, r_slug):
                errors.append(f"v2ca_render reassigns or shadows slug parameter {r_slug!r}")
            sc_calls = find_calls(r_body, "v2ca_showcase")
            if not sc_calls:
                errors.append("v2ca_render does not call v2ca_showcase")
            for args in sc_calls:
                if len(args) < 2 or args[1].strip() != r_slug:
                    errors.append(
                        f"v2ca_render calls v2ca_showcase({', '.join(args)}), expected 2nd arg {r_slug}"
                    )

    main_fn = extract_fn(clean, "v2_components_all_main")
    if main_fn is None:
        errors.append("could not locate fn v2_components_all_main")
    else:
        _m_params, m_body = main_fn
        lm = re.search(r"\bfor\s+([A-Za-z_][A-Za-z0-9_]*)\s+in\s+v2ca_catalog\s*\(\s*\)\s*\{", m_body)
        if not lm:
            errors.append("v2_components_all_main missing `for <item> in v2ca_catalog()` loop")
        else:
            item_var = lm.group(1)
            open_b = lm.end() - 1
            close_b = find_matching_delim(m_body, open_b, "{", "}")
            if close_b == -1:
                errors.append("v2_components_all_main has unclosed v2ca_catalog() loop")
            else:
                loop_body = m_body[open_b + 1 : close_b]
                dm = re.search(
                    rf"\blet\s*\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*,[^)]*\)\s*=\s*{re.escape(item_var)}\b",
                    loop_body,
                )
                if not dm:
                    errors.append(f"v2_components_all_main does not destructure slug from {item_var}")
                else:
                    loop_slug = dm.group(1)
                    after_destruct = loop_body[dm.end() :]
                    if is_reassigned_or_shadowed(after_destruct, loop_slug):
                        errors.append(f"v2_components_all_main reassigns or shadows loop slug {loop_slug!r}")
                    pic_calls = find_calls(after_destruct, "film::picture")
                    if not pic_calls:
                        errors.append("v2_components_all_main loop does not call film::picture")
                    r_calls = find_calls(after_destruct, "v2ca_render")
                    if not r_calls:
                        errors.append("v2_components_all_main loop does not call v2ca_render")
                    for args in r_calls:
                        if len(args) < 3 or args[2].strip() != loop_slug:
                            errors.append(
                                f"v2_components_all_main calls v2ca_render({', '.join(args)}), expected 3rd arg {loop_slug}"
                            )
                    if not any("v2ca_render" in " ".join(args) for args in pic_calls):
                        errors.append("film::picture call in v2_components_all_main does not invoke v2ca_render")

    return errors


def _top_level_match_arms(body: str) -> list[tuple[str, str]]:
    """Return top-level `"slug" => ...` arm chunks inside a `match` body."""
    arms: list[tuple[str, int]] = []
    dp = db = dc = 0
    in_str = False
    esc = False
    i = 0
    n = len(body)
    arm_re = re.compile(r'"([a-z0-9-]+)"\s*=>')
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
        if dp == 0 and db == 0 and dc == 0:
            m = arm_re.match(body, i)
            if m:
                arms.append((m.group(1), m.end()))
                i = m.end()
                continue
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
        i += 1
    out: list[tuple[str, str]] = []
    for idx, (slug, start) in enumerate(arms):
        end = arms[idx + 1][1] if idx + 1 < len(arms) else len(body)
        out.append((slug, body[start:end]))
    return out


def _extract_arm_tag(chunk: str, file_clean: str, previews_clean: str = "") -> str | None:
    """Extract the `Card.tag` literal from a preview match arm (resolving a single local helper call)."""
    bm = re.search(r'\b(?:moving_card_synced_w|moving_card_synced|moving_card_w|moving_card|card_w|card)\s*\(\s*"[^"]*"\s*,\s*"([^"]+)"', chunk)
    if bm:
        return bm.group(1)
    hm = re.search(r"Some\s*\(\s*([a-z_][a-z0-9_]*)\s*\(\s*\)\s*\)", chunk)
    if hm:
        for src in (file_clean, previews_clean):
            if not src:
                continue
            helper = extract_fn(src, hm.group(1))
            if helper is not None:
                hbm = re.search(r'\b(?:moving_card_synced_w|moving_card_synced|moving_card_w|moving_card|card_w|card)\s*\(\s*"[^"]*"\s*,\s*"([^"]+)"', helper[1])
                if hbm:
                    return hbm.group(1)
                tm = re.search(r'\btag\s*:\s*"([^"]+)"', helper[1])
                if tm:
                    return tm.group(1)
    tm = re.search(r'\btag\s*:\s*"([^"]+)"', chunk)
    return tm.group(1) if tm else None


def check_showcase_dispatch(repo_root: str) -> list[str]:
    """Verify `arc_showcase::preview_for_slug` forwards `slug` to every sub-dispatcher and tags match catalog."""
    errors: list[str] = []
    src_dir = os.path.join(repo_root, "packages", "arc_showcase", "src")
    previews_path = os.path.join(src_dir, "previews.pion")
    if not os.path.isfile(previews_path):
        return errors
    with open(previews_path, encoding="utf-8") as fh:
        pv_clean = strip_comments(fh.read())
    pfs = extract_fn(pv_clean, "preview_for_slug")
    if pfs is None:
        return ["could not locate pub fn preview_for_slug in packages/arc_showcase/src/previews.pion"]
    params, body = pfs
    if len(params) != 1:
        return [f"preview_for_slug expected 1 param, got {params}"]
    slug_var = params[0]
    if is_reassigned_or_shadowed(body, slug_var):
        errors.append(f"preview_for_slug reassigns or shadows slug parameter {slug_var!r}")
    called_subfns: set[str] = set()
    for m in re.finditer(r"(?<![A-Za-z0-9_])(preview_[a-z0-9_]+)\s*\(", body):
        callee = m.group(1)
        open_p = m.end() - 1
        close_p = find_matching_delim(body, open_p, "(", ")")
        if close_p == -1:
            continue
        args = split_top_level_args(body[open_p + 1 : close_p])
        called_subfns.add(callee)
        if len(args) != 1 or args[0].strip() != slug_var:
            errors.append(
                f"preview_for_slug calls {callee}({', '.join(args)}), expected ({slug_var})"
            )

    cat_path = os.path.join(repo_root, "catalog", "components.json")
    with open(cat_path, encoding="utf-8") as fh:
        cat_data = json.load(fh)
    cat_items = cat_data["components"] if isinstance(cat_data, dict) else cat_data
    cat_tags = {item["slug"]: item.get("tag") for item in cat_items if item.get("tag")}

    seen_arms: dict[str, str] = {}
    for fn in sorted(os.listdir(src_dir)):
        if not (fn.startswith("previews_") and fn.endswith(".pion")):
            continue
        with open(os.path.join(src_dir, fn), encoding="utf-8") as fh:
            f_clean = strip_comments(fh.read())
        fm = re.search(r"(?m)^pub fn (preview_[a-z0-9_]+)\s*\(", f_clean)
        if not fm:
            continue
        sub_name = fm.group(1)
        if sub_name not in called_subfns:
            errors.append(f"preview_for_slug never calls {sub_name} (defined in {fn})")
        sub_fn = extract_fn(f_clean, sub_name)
        if sub_fn is None or not sub_fn[0]:
            continue
        sub_param, sub_body = sub_fn[0][0], sub_fn[1]
        mm = re.search(rf"\bmatch\s+{re.escape(sub_param)}\s*\{{", sub_body)
        if not mm:
            errors.append(f"{fn}: {sub_name} missing `match {sub_param}`")
            continue
        b0 = mm.end() - 1
        b1 = find_matching_delim(sub_body, b0, "{", "}")
        if b1 == -1:
            errors.append(f"{fn}: {sub_name} has unclosed match block")
            continue
        for slug, chunk in _top_level_match_arms(sub_body[b0 + 1 : b1]):
            if slug in seen_arms:
                errors.append(f"duplicate preview arm for slug {slug!r} in {seen_arms[slug]} and {fn}")
            else:
                seen_arms[slug] = fn
            if slug in cat_tags:
                tag = _extract_arm_tag(chunk, f_clean, pv_clean)
                if tag is None:
                    errors.append(f"{fn}: preview arm {slug!r} does not declare a Card tag (expected {cat_tags[slug]!r})")
                elif tag != cat_tags[slug]:
                    errors.append(f"{fn}: preview arm {slug!r} has tag {tag!r}, expected catalog tag {cat_tags[slug]!r}")
    return errors


def load_catalog_slugs(repo_root: str) -> list[str]:
    path = os.path.join(repo_root, "catalog", "components.json")
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    items = data["components"] if isinstance(data, dict) else data
    return [item["slug"] for item in items]


def load_showcase_preview_slugs(repo_root: str) -> set[str]:
    src_dir = os.path.join(repo_root, "packages", "arc_showcase", "src")
    slugs: set[str] = set()
    arm_re = re.compile(r'^\s*"([a-z0-9-]+)"\s*=>', re.M)
    for fn in sorted(os.listdir(src_dir)):
        if fn.startswith("previews") and fn.endswith(".pion"):
            with open(os.path.join(src_dir, fn), encoding="utf-8") as fh:
                text = strip_comments(fh.read())
            for m in arm_re.finditer(text):
                slugs.add(m.group(1))
    return slugs


def load_v2ca_routes(repo_root: str) -> tuple[list[tuple[str, str]], list[str]]:
    path = os.path.join(repo_root, "packages", "arc_shots", "src", "v2_components_all.pion")
    with open(path, encoding="utf-8") as fh:
        raw_text = fh.read()
    text = strip_comments(raw_text)
    cat_fn = extract_fn(text, "v2ca_catalog")
    if cat_fn is None:
        raise SystemExit("check_showcase_single_source: could not parse v2ca_catalog()")
    _params, cat_body = cat_fn
    open_br = cat_body.find("[")
    if open_br == -1:
        raise SystemExit("check_showcase_single_source: missing array literal in v2ca_catalog()")
    close_br = find_matching_delim(cat_body, open_br, "[", "]")
    if close_br == -1:
        raise SystemExit("check_showcase_single_source: unclosed v2ca_catalog() array")
    routes = re.findall(r'\("([^"]+)",\s*[\d.]+,\s*[\d.]+,\s*"([^"]+)"\)', cat_body[open_br + 1 : close_br])
    overrides: list[str] = []
    tm = re.search(r"(?:try_override|v2ca_override)\b[^{]*\{", text)
    if tm:
        t_close = find_matching_delim(text, tm.end() - 1, "{", "}")
        t_body = text[tm.end() : t_close] if t_close != -1 else text[tm.end() :]
        om = re.search(r"match\s+[A-Za-z_][A-Za-z0-9_]*\s*\{(.*?)_\s*=>\s*false", t_body, re.S)
        if om:
            overrides = re.findall(r'"([a-z0-9-]+)"', om.group(1))
    return routes, overrides


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--catalog-only", action="store_true", help="only check catalog -> arc_showcase coverage")
    args = ap.parse_args(argv)

    catalog = load_catalog_slugs(args.root)
    showcase = load_showcase_preview_slugs(args.root)
    missing_showcase = sorted(set(catalog) - showcase)
    if missing_showcase:
        print(f"FAIL: {len(missing_showcase)} catalog slug(s) missing from arc_showcase previews: {missing_showcase}")
        return 1

    if args.catalog_only:
        print(f"check_showcase_single_source: catalog-only ok ({len(catalog)}/{len(catalog)} in arc_showcase)")
        return 0

    v2ca_path = os.path.join(args.root, "packages", "arc_shots", "src", "v2_components_all.pion")
    with open(v2ca_path, encoding="utf-8") as fh:
        v2ca_text = fh.read()
    routes, overrides = load_v2ca_routes(args.root)
    route_map = dict(routes)
    seen_routes: set[str] = set()
    dup_routes: list[str] = []
    for slug, _src in routes:
        if slug in seen_routes:
            dup_routes.append(slug)
        seen_routes.add(slug)
    missing_routes = sorted(set(catalog) - set(route_map))
    non_showcase = sorted((slug, src) for slug, src in routes if src != "showcase")
    dispatch_errors = check_dispatch_path(v2ca_text)
    showcase_dispatch_errors = check_showcase_dispatch(args.root)
    bad = False
    if dup_routes:
        print(f"FAIL: {len(dup_routes)} duplicate v2ca_catalog() slug(s): {sorted(set(dup_routes))}")
        bad = True
    if missing_routes:
        print(f"FAIL: {len(missing_routes)} catalog slug(s) missing from v2ca_catalog(): {missing_routes}")
        bad = True
    if non_showcase:
        print(f"FAIL: {len(non_showcase)} v2ca_catalog() entry(s) not routed to 'showcase': {non_showcase[:20]}{' ...' if len(non_showcase) > 20 else ''}")
        bad = True
    if overrides:
        print(f"FAIL: {len(overrides)} override(s) remain in v2_components_all.pion: {overrides}")
        bad = True
    if dispatch_errors:
        print(f"FAIL: dispatch path check failed ({len(dispatch_errors)} issue(s)):")
        for err in dispatch_errors:
            print(f"  {err}")
        bad = True
    if showcase_dispatch_errors:
        print(f"FAIL: showcase dispatch check failed ({len(showcase_dispatch_errors)} issue(s)):")
        for err in showcase_dispatch_errors:
            print(f"  {err}")
        bad = True
    if bad:
        return 1
    print(
        f"check_showcase_single_source: ok ({len(catalog)}/{len(catalog)} catalog slugs in arc_showcase, "
        f"{len(routes)}/{len(routes)} v2ca_catalog routed to showcase, 0 overrides, dispatch verified)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
