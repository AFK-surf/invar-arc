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
# Arc v2 catalogue: 222 / 222 components and 125 / 125 blocks/screens (347 / 347 total) implemented.
EXPECTED_TOTAL = 222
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
            files = cache.setdefault(pkg, package_sources(pkg))
            if not files:
                errors.append(f"{slug}: package {pkg} has no sources")
                continue
            exported = any(
                not n.endswith("_test.pion") and re.search(r"^pub fn " + re.escape(tag) + r"(\[[^\]]*\])?\(", s, re.M)
                for n, s in files.items()
            )
            node_fn = slug.replace("-", "_") + "_node"
            demo_fn = slug.replace("-", "_") + "_demo_node"
            tested = any(
                n.endswith("_test.pion") and re.search(
                    r"(?:<" + re.escape(tag) + r"\b|\b" + re.escape(tag) + r"\s*\(|\b" + re.escape(node_fn) + r"\s*\(|\b" + re.escape(demo_fn) + r"\s*\()",
                    s,
                )
                for n, s in files.items()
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
    facade = package_sources("arc_blocks")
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
            files = cache.setdefault(pkg, package_sources(pkg))
            if not files:
                errors.append(f"{slug}: package {pkg} has no sources")
                continue
            exported = any(
                not n.endswith("_test.pion") and re.search(r"^pub fn " + re.escape(tag) + r"(\[[^\]]*\])?\(", s, re.M)
                for n, s in files.items()
            )
            node_fn = slug.replace("-", "_") + "_node"
            demo_fn = slug.replace("-", "_") + "_demo_node"
            tested = any(
                n.endswith("_test.pion") and re.search(
                    r"(?:<" + re.escape(tag) + r"\b|\b" + re.escape(tag) + r"\s*\(|\b" + re.escape(node_fn) + r"\s*\(|\b" + re.escape(demo_fn) + r"\s*\()",
                    s,
                )
                for n, s in files.items()
            )
            facade_exported = any(
                not n.endswith("_test.pion") and re.search(r"^pub fn " + re.escape(tag) + r"(\[[^\]]*\])?\(", s, re.M)
                for n, s in facade.items()
            )
            facade_tested = any(
                n.endswith("_test.pion") and re.search(r"(?:<" + re.escape(tag) + r"\b|\b" + re.escape(tag) + r"\s*\()", s)
                for n, s in facade.items()
            )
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
        "a screen in `<ArcProvider mode={.Dark} accent={.Violet}>` to theme it; every tag reads the nearest provider.",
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
