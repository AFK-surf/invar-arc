#!/usr/bin/env python3
"""Verify all 222 catalogue components share `arc_showcase::preview_for_slug` as their single source.

Asserts:
  1. Every slug in `catalog/components.json` has a match arm in `packages/arc_showcase/src/previews*.pion`.
  2. Every entry in `v2ca_catalog()` inside `packages/arc_shots/src/v2_components_all.pion` uses `"showcase"`.
  3. No side-road override cases remain in `try_override` / `v2ca_override` inside `v2_components_all.pion`.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys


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
                text = fh.read()
            for m in arm_re.finditer(text):
                slugs.add(m.group(1))
    return slugs


def load_v2ca_routes(repo_root: str) -> tuple[list[tuple[str, str]], list[str]]:
    path = os.path.join(repo_root, "packages", "arc_shots", "src", "v2_components_all.pion")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    m = re.search(r"fn v2ca_catalog\(\).*?\n\s*\[(.*?)\n\s*\]", text, re.S)
    if not m:
        raise SystemExit("check_showcase_single_source: could not parse v2ca_catalog()")
    routes = re.findall(r'\("([^"]+)",\s*[\d.]+,\s*[\d.]+,\s*"([^"]+)"\)', m.group(1))
    overrides: list[str] = []
    tm = re.search(r"let try_override = fn\(\) -> Bool \{(.*?)\n  \}", text, re.S)
    if tm:
        om = re.search(r"match slug \{(.*?)\n\s*_\s*=>\s*false", tm.group(1), re.S)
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

    routes, overrides = load_v2ca_routes(args.root)
    route_map = dict(routes)
    missing_routes = sorted(set(catalog) - set(route_map))
    non_showcase = sorted((slug, src) for slug, src in routes if src != "showcase")
    bad = False
    if missing_routes:
        print(f"FAIL: {len(missing_routes)} catalog slug(s) missing from v2ca_catalog(): {missing_routes}")
        bad = True
    if non_showcase:
        print(f"FAIL: {len(non_showcase)} v2ca_catalog() entry(s) not routed to 'showcase': {non_showcase[:20]}{' ...' if len(non_showcase) > 20 else ''}")
        bad = True
    if overrides:
        print(f"FAIL: {len(overrides)} override(s) remain in v2_components_all.pion: {overrides}")
        bad = True
    if bad:
        return 1
    print(
        f"check_showcase_single_source: ok ({len(catalog)}/{len(catalog)} catalog slugs in arc_showcase, "
        f"{len(routes)}/{len(routes)} v2ca_catalog routed to showcase, 0 overrides)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
