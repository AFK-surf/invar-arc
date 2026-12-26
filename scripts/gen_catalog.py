#!/usr/bin/env python3
"""Generate catalog.json, llms.txt and the showcase's index from catalog/components.json and catalog/blocks.json.

  python3 scripts/gen_catalog.py          # rewrite the generated files
  python3 scripts/gen_catalog.py --check  # validate the sources and fail when a generated file is stale

Validation (both modes): every slug is unique, statuses are "done" or "todo", and each "done" entry names a
package whose sources really export its PascalCase tag (`pub fn <Tag>(`) and whose tests exercise it (plus `arc_blocks`
for blocks and screens). Nothing is marked done on paper only.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "catalog", "components.json")
BLOCKS_SOURCE = os.path.join(ROOT, "catalog", "blocks.json")
CATALOG = os.path.join(ROOT, "catalog.json")
LLMS = os.path.join(ROOT, "llms.txt")
SHOWCASE = os.path.join(ROOT, "packages", "arc_showcase", "src", "catalog_gen.pion")
# The showcase's navigation order.
CATEGORIES = ["Actions", "Inputs", "Disclosure", "Feedback", "Data", "Text", "Special"]
# Arc v2 catalogue: 224 / 224 components and 125 / 125 blocks/screens (349 / 349 total) implemented.
EXPECTED_TOTAL = 224
EXPECTED_BLOCKS = 110
EXPECTED_SCREENS = 15
EXPECTED_BLOCKS_TOTAL = EXPECTED_BLOCKS + EXPECTED_SCREENS


def package_sources(pkg):
    src = os.path.join(ROOT, "packages", pkg, "src")
    out = {}
    if not os.path.isdir(src):
        return out
    for name in sorted(os.listdir(src)):
        if name.endswith(".pion"):
            with open(os.path.join(src, name), encoding="utf-8") as f:
                out[name] = f.read()
    return out


_PION_TOKEN_RE = re.compile(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"')


def strip_pion_comments(src, blank_strings=False):
    """Strip `//` and `/* ... */` comments; optionally blank string literal contents."""
    def repl(m):
        tok = m.group(0)
        if tok.startswith("//"):
            return ""
        if tok.startswith("/*"):
            return "\n" * tok.count("\n")
        if blank_strings:
            return '"' + " " * (len(tok) - 2) + '"'
        return tok

    return _PION_TOKEN_RE.sub(repl, src)


_CALL_NAME_RE = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*\(|<([A-Za-z_][A-Za-z0-9_]*)\b")
_TEST_HEADER_RE = re.compile(r'(?:^|\n)\s*test\s+"[^"]*"\s*\{')
_FN_HEADER_RE = re.compile(
    r'(?:^|\n)\s*(?:pub\s+)?fn\s+([A-Za-z_][A-Za-z0-9_]*)(?:\[[^\]]*\])?\s*\([^)]*\)(?:\s*->\s*[^\{]+)?\s*\{'
)


def _extract_braced_body(clean, brace):
    """Return the substring inside matching `{ ... }` starting at `brace`."""
    n = len(clean)
    depth = 0
    in_str = False
    esc = False
    i = brace
    while i < n:
        ch = clean[i]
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
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return clean[brace + 1 : i]
        i += 1
    return ""


def _extract_tests_and_helpers(src):
    """Return (test_bodies, {helper_name: [bodies...]}) with comments and string contents stripped."""
    clean = strip_pion_comments(src, blank_strings=True)
    tests = []
    for m in _TEST_HEADER_RE.finditer(clean):
        body = _extract_braced_body(clean, m.end() - 1)
        if body:
            tests.append(body)
    helpers = {}
    for m in _FN_HEADER_RE.finditer(clean):
        body = _extract_braced_body(clean, m.end() - 1)
        if body:
            helpers.setdefault(m.group(1), []).append(body)
    return tests, helpers


def _reachable_test_code(test_bodies, helpers):
    """Collect real `test` bodies plus only helper functions transitively called from them."""
    queue = list(test_bodies)
    reachable = list(test_bodies)
    visited = set()
    while queue:
        body = queue.pop()
        for m in _CALL_NAME_RE.finditer(body):
            callee = m.group(1) or m.group(2)
            if callee in helpers and callee not in visited:
                visited.add(callee)
                for hbody in helpers[callee]:
                    reachable.append(hbody)
                    queue.append(hbody)
    return "\n".join(reachable)


def extract_test_bodies(src):
    """Return concatenated bodies of real `test` blocks and helpers reachable from them."""
    tests, helpers = _extract_tests_and_helpers(src)
    return _reachable_test_code(tests, helpers)


def _prepare_package_view(files):
    """Cache comment-stripped production code and test code reachable from real `test` blocks."""
    prod_parts = []
    test_bodies = []
    helpers = {}
    for n, s in files.items():
        if n.endswith("_test.pion"):
            t_bodies, f_helpers = _extract_tests_and_helpers(s)
            test_bodies.extend(t_bodies)
            for fname, fbodies in f_helpers.items():
                helpers.setdefault(fname, []).extend(fbodies)
        else:
            prod_parts.append(strip_pion_comments(s, blank_strings=False))
    return "\n".join(prod_parts), _reachable_test_code(test_bodies, helpers)


def validate(items):
    errors = []
    if len(items) != EXPECTED_TOTAL:
        errors.append(f"expected {EXPECTED_TOTAL} components, found {len(items)}")
    seen = set()
    cache = {}
    for e in items:
        slug = e.get("slug", "")
        if not slug or slug in seen:
            errors.append(f"missing or duplicate slug: {slug!r}")
        seen.add(slug)
        for key in ("name", "category", "reference", "status"):
            if not e.get(key):
                errors.append(f"{slug}: missing {key}")
        status = e.get("status")
        if status not in ("done", "todo"):
            errors.append(f"{slug}: status must be done or todo, not {status!r}")
        if status == "done":
            pkg, tag = e.get("package"), e.get("tag")
            if not pkg or not tag:
                errors.append(f"{slug}: a done component names its package and tag")
                continue
            if pkg not in cache:
                files = package_sources(pkg)
                cache[pkg] = _prepare_package_view(files) if files else None
            prepared = cache[pkg]
            if prepared is None:
                errors.append(f"{slug}: package {pkg} has no sources")
                continue
            prod_src, test_src = prepared
            exported = bool(re.search(r"^pub fn " + re.escape(tag) + r"(\[[^\]]*\])?\(", prod_src, re.M))
            node_fn = slug.replace("-", "_") + "_node"
            demo_fn = slug.replace("-", "_") + "_demo_node"
            tested = bool(
                re.search(
                    r"(?:<" + re.escape(tag) + r"\b|\b" + re.escape(tag) + r"\s*\(|\b" + re.escape(node_fn) + r"\s*\(|\b" + re.escape(demo_fn) + r"\s*\()",
                    test_src,
                )
            )
            if not exported:
                errors.append(f"{slug}: {pkg} does not export pub fn {tag}(")
            if not tested:
                errors.append(f"{slug}: no test in {pkg} renders <{tag}>")
    return errors


def validate_blocks(items):
    errors = []
    if len(items) != EXPECTED_BLOCKS_TOTAL:
        errors.append(f"expected {EXPECTED_BLOCKS_TOTAL} blocks/screens, found {len(items)}")
    n_blocks = sum(1 for e in items if e.get("kind") == "block")
    n_screens = sum(1 for e in items if e.get("kind") == "screen")
    if n_blocks != EXPECTED_BLOCKS or n_screens != EXPECTED_SCREENS:
        errors.append(f"expected {EXPECTED_BLOCKS} blocks + {EXPECTED_SCREENS} screens, found {n_blocks} + {n_screens}")
    seen = set()
    cache = {}
    facade_files = package_sources("arc_blocks")
    facade_prod, facade_test = _prepare_package_view(facade_files) if facade_files else ("", "")
    for e in items:
        slug = e.get("slug", "")
        if not slug or slug in seen:
            errors.append(f"missing or duplicate block slug: {slug!r}")
        seen.add(slug)
        for key in ("name", "category", "kind", "reference", "status"):
            if not e.get(key):
                errors.append(f"{slug}: missing {key}")
        if e.get("kind") not in ("block", "screen"):
            errors.append(f"{slug}: kind must be block or screen, not {e.get('kind')!r}")
        status = e.get("status")
        if status not in ("done", "todo"):
            errors.append(f"{slug}: status must be done or todo, not {status!r}")
        if status == "done":
            pkg, tag = e.get("package"), e.get("tag")
            if not pkg or not tag:
                errors.append(f"{slug}: a done block/screen names its package and tag")
                continue
            if pkg not in cache:
                files = package_sources(pkg)
                cache[pkg] = _prepare_package_view(files) if files else None
            prepared = cache[pkg]
            if prepared is None:
                errors.append(f"{slug}: package {pkg} has no sources")
                continue
            prod_src, test_src = prepared
            exported = bool(re.search(r"^pub fn " + re.escape(tag) + r"(\[[^\]]*\])?\(", prod_src, re.M))
            node_fn = slug.replace("-", "_") + "_node"
            demo_fn = slug.replace("-", "_") + "_demo_node"
            tested = bool(
                re.search(
                    r"(?:<" + re.escape(tag) + r"\b|\b" + re.escape(tag) + r"\s*\(|\b" + re.escape(node_fn) + r"\s*\(|\b" + re.escape(demo_fn) + r"\s*\()",
                    test_src,
                )
            )
            facade_exported = bool(re.search(r"^pub fn " + re.escape(tag) + r"(\[[^\]]*\])?\(", facade_prod, re.M))
            facade_tested = bool(re.search(r"(?:<" + re.escape(tag) + r"\b|\b" + re.escape(tag) + r"\s*\()", facade_test))
            if not exported:
                errors.append(f"{slug}: {pkg} does not export pub fn {tag}(")
            if not tested:
                errors.append(f"{slug}: no test in {pkg} renders <{tag}>")
            if not facade_exported:
                errors.append(f"{slug}: arc_blocks does not export pub fn {tag}(")
            if not facade_tested:
                errors.append(f"{slug}: no test in arc_blocks renders <{tag}>")
    return errors


def render_catalog(items, blocks):
    cats = {}
    for e in items:
        c = cats.setdefault(e["category"], {"done": 0, "todo": 0})
        c[e["status"]] += 1
    bcats = {}
    for e in blocks:
        c = bcats.setdefault(e["category"], {"done": 0, "todo": 0})
        c[e["status"]] += 1
    done = sum(1 for e in items if e["status"] == "done")
    bdone = sum(1 for e in blocks if e["status"] == "done")
    doc = {
        "name": "invar-arc",
        "total": len(items),
        "done": done,
        "todo": len(items) - done,
        "categories": {k: cats[k] for k in sorted(cats)},
        "components": items,
        "blocksTotal": len(blocks),
        "blocksDone": bdone,
        "blockCount": sum(1 for e in blocks if e["kind"] == "block"),
        "screenCount": sum(1 for e in blocks if e["kind"] == "screen"),
        "blockCategories": {k: bcats[k] for k in sorted(bcats)},
        "blocks": blocks,
    }
    return json.dumps(doc, indent=2, ensure_ascii=False) + "\n"


def render_llms(items, blocks):
    done = [e for e in items if e["status"] == "done"]
    todo = [e for e in items if e["status"] == "todo"]
    bdone = [e for e in blocks if e["status"] == "done"]
    b_count = sum(1 for e in blocks if e["kind"] == "block")
    s_count = sum(1 for e in blocks if e["kind"] == "screen")
    pending = f"; the rest are listed as pending" if todo else ""
    out = [
        "# Invar Arc",
        "",
        "> A multi-style component library for Invar, written in pure Pion: every interaction reimplemented",
        "> natively on Invar's signals, headless behaviours, motion and GPU renderer, never ported from web sources.",
        f"> {len(done)} of {len(items)} components and {len(bdone)} of {len(blocks)} blocks/screens ({b_count} blocks + {s_count} screens) are implemented{pending}.",
        "",
        "Import `arc` for every component tag, or `arc_blocks` for every block and screen tag, or one micro-package:",
        "`arc_actions`, `arc_text`, `arc_feedback`, `arc_disclosure`, `arc_inputs`, `arc_pickers`, `arc_richtext`,",
        "`arc_data`, `arc_charts`, `arc_ai`, `arc_ai_extras`, `arc_fx`, `arc_surfaces`, `arc_showcase_fx`, `arc_shaders`,",
        "`arc_audio`, `arc_blocks_auth`, `arc_blocks_forms`, `arc_blocks_workspace`, `arc_blocks_marketing`,",
        "`arc_blocks_commerce`, `arc_blocks_ai`, `arc_blocks_data`, `arc_blocks_fx`, `arc_screens` (each entry below",
        "names its package). Theme tokens come from `arc_tokens`; async handlers are handed an `arc_parts::ArcTask`. Wrap",
        "a screen in `<ArcProvider mode={.Dark} accent={.Blue}>` to theme it; every tag reads the nearest provider.",
        "",
        "Every tag has a `*_node(parent, ...)` builder twin taking getters. To see them all live, run the showcase",
        "(`$PIONC run packages/arc_showcase_app`: the categories, a search over every component, a light / dark,",
        "accent, density and reduced-motion console, and live components of each category); its page is",
        "`arc_showcase::showcase_page` / `<ShowcasePage>` for embedding.",
        "",
        "## Implemented",
        "",
    ]
    for e in done:
        out.append(f"- `<{e['tag']}>` ({e['package']}, {e['category']}): {e['name']}. Reference: {e['reference']}")
    out += ["", "## Blocks and Screens", ""]
    for e in bdone:
        out.append(f"- `<{e['tag']}>` ({e['package']}, {e['category']}, {e['kind']}): {e['name']}. Reference: {e['reference']}")
    out += ["", "## Pending", ""]
    by_cat = {}
    for e in todo:
        by_cat.setdefault(e["category"], []).append(e)
    for cat in sorted(by_cat):
        out.append(f"### {cat}")
        out.append("")
        for e in by_cat[cat]:
            out.append(f"- {e['name']} (`{e['slug']}`): {e['reference']}")
        out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


def pion_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def render_showcase(items):
    out = [
        "// Generated by scripts/gen_catalog.py from catalog/components.json: edit that file and run the script.",
        "",
        "/// The categories, in the showcase's navigation order.",
        "pub fn catalog_categories() -> Array[String] {",
        "  [" + ", ".join(pion_str(c) for c in CATEGORIES) + "]",
        "}",
        "",
        "/// Every component of the catalogue, in its order.",
        "pub fn catalog_entries() -> Array[ShowcaseEntry] {",
        "  [",
    ]
    for e in items:
        args = ", ".join(pion_str(e[k] or "") for k in ("slug", "name", "category", "package", "tag"))
        out.append(f"    entry({args}),")
    out += ["  ]", "}", ""]
    return "\n".join(out)


def main():
    with open(SOURCE, encoding="utf-8") as f:
        items = json.load(f)["components"]
    with open(BLOCKS_SOURCE, encoding="utf-8") as f:
        blocks = json.load(f)["blocks"]
    errors = validate(items) + validate_blocks(blocks)
    if errors:
        for e in errors:
            print(f"catalog: {e}", file=sys.stderr)
        return 1
    unknown = sorted({e["category"] for e in items} - set(CATEGORIES))
    if unknown:
        print(f"catalog: categories missing from the showcase order: {unknown}", file=sys.stderr)
        return 1
    outputs = {CATALOG: render_catalog(items, blocks), LLMS: render_llms(items, blocks), SHOWCASE: render_showcase(items)}
    if "--check" in sys.argv[1:]:
        stale = []
        for path, text in outputs.items():
            cur = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
            if cur != text:
                stale.append(os.path.relpath(path, ROOT))
        if stale:
            print("catalog: stale " + ", ".join(stale) + ": run python3 scripts/gen_catalog.py", file=sys.stderr)
            return 1
        done = sum(1 for e in items if e["status"] == "done")
        bdone = sum(1 for e in blocks if e["status"] == "done")
        print(f"catalog ok: {done} done, {len(items) - done} todo, {len(items)} total; blocks/screens: {bdone} done, {len(blocks) - bdone} todo, {len(blocks)} total")
        return 0
    for path, text in outputs.items():
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"wrote {os.path.relpath(path, ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
