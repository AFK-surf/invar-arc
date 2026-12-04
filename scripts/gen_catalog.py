#!/usr/bin/env python3
"""Generate catalog.json and llms.txt from catalog/components.json.

  python3 scripts/gen_catalog.py          # rewrite the generated files
  python3 scripts/gen_catalog.py --check  # validate the source and fail when a generated file is stale

Validation (both modes): every slug is unique, statuses are "done" or "todo", and each "done" entry names a
package whose sources really export its PascalCase tag (`pub fn <Tag>(`) and whose tests exercise it. A component
is never marked done on paper only.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "catalog", "components.json")
CATALOG = os.path.join(ROOT, "catalog.json")
LLMS = os.path.join(ROOT, "llms.txt")
EXPECTED_TOTAL = 259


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
            tested = any(n.endswith("_test.pion") and re.search(r"<" + re.escape(tag) + r"\b", s) for n, s in files.items())
            if not exported:
                errors.append(f"{slug}: {pkg} does not export pub fn {tag}(")
            if not tested:
                errors.append(f"{slug}: no test in {pkg} renders <{tag}>")
    return errors


def render_catalog(items):
    cats = {}
    for e in items:
        c = cats.setdefault(e["category"], {"done": 0, "todo": 0})
        c[e["status"]] += 1
    done = sum(1 for e in items if e["status"] == "done")
    doc = {
        "name": "invar-arc",
        "total": len(items),
        "done": done,
        "todo": len(items) - done,
        "categories": {k: cats[k] for k in sorted(cats)},
        "components": items,
    }
    return json.dumps(doc, indent=2, ensure_ascii=False) + "\n"


def render_llms(items):
    done = [e for e in items if e["status"] == "done"]
    todo = [e for e in items if e["status"] == "todo"]
    out = [
        "# Invar Arc",
        "",
        "> A multi-style component library for Invar, written in pure Pion: every interaction reimplemented",
        "> natively on Invar's signals, headless behaviours, motion and GPU renderer, never ported from web sources.",
        f"> {len(done)} of {len(items)} components are implemented; the rest are listed as pending.",
        "",
        "Import `arc` for every tag (or a micro-package: `arc_tokens`, `arc_actions`, `arc_text`, `arc_feedback`,",
        "`arc_disclosure`, `arc_richtext`, `arc_pickers`, `arc_charts`, `arc_data`, `arc_fx`, `arc_surfaces`; async handlers are",
        "handed an `arc_parts::ArcTask`). Wrap a screen in",
        "`<ArcProvider mode={.Dark} accent={.Violet}>` to theme it; every tag reads the nearest provider.",
        "",
        "## Implemented",
        "",
    ]
    for e in done:
        out.append(f"- `<{e['tag']}>` ({e['package']}, {e['category']}): {e['name']}. Reference: {e['reference']}")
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


def main():
    with open(SOURCE, encoding="utf-8") as f:
        items = json.load(f)["components"]
    errors = validate(items)
    if errors:
        for e in errors:
            print(f"catalog: {e}", file=sys.stderr)
        return 1
    outputs = {CATALOG: render_catalog(items), LLMS: render_llms(items)}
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
        print(f"catalog ok: {done} done, {len(items) - done} todo, {len(items)} total")
        return 0
    for path, text in outputs.items():
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"wrote {os.path.relpath(path, ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
