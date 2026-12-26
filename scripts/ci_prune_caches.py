#!/usr/bin/env python3
"""Bounded maintenance of Actions caches for AFK-surf/invar-arc.

Only recognized main cache key shapes (and stale non-main caches) qualify.
Current-pin toolchains and the newest 2 CAS entries per (platform, shard) are
always retained.
"""

import json
import os
import re
import subprocess
import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

REPO = "AFK-surf/invar-arc"
MAIN = "refs/heads/main"
PLATFORMS = ("linux-x86_64", "darwin-arm64")
SHARDS = ("components", "blocks")
KEEP_CURRENT_CAS = 2

CURRENT_CAS_GRACE = timedelta(hours=1)
OLD_PIN_CAS_TTL = timedelta(hours=24)
OLD_PIN_TOOLCHAIN_TTL = timedelta(hours=72)
NON_MAIN_TTL = timedelta(hours=72)
CLOCK_SKEW_TOLERANCE = timedelta(minutes=5)
IDLE_RECHECK_S = 5.0
MAX_BATCH_BYTES = 4 * 1024**3
MAX_BATCH_COUNT = 60

SHA = r"[0-9a-f]{40}"
HASH = r"[0-9a-f]{64}"
PLAT_RE = "|".join(re.escape(p) for p in PLATFORMS)
SHARD_RE = "|".join(re.escape(s) for s in SHARDS)

TOOLS = tuple(f"pion-toolchain-{p}-" for p in PLATFORMS)
TOOLCHAIN_KEY = re.compile(rf"pion-toolchain-(?P<platform>{PLAT_RE})-(?P<sha>{SHA})")
CAS_SHARDED = re.compile(
    rf"pion-cas-(?P<platform>{PLAT_RE})-(?P<shard>{SHARD_RE})-(?P<sha>{SHA})-(?P<hash>{HASH})"
)
CAS_LEGACY = re.compile(
    rf"pion-cas-(?P<platform>{PLAT_RE})-(?P<sha>{SHA})-(?P<hash>{HASH})"
)


class BudgetExpired(Exception):
    pass


class ConcurrentChange(Exception):
    pass


class MissingToolchainCache(ValueError):
    pass


def git(*args):
    return subprocess.check_output(["git", *args], text=True, timeout=5).strip()


def read_pin():
    body = git("show", "HEAD:.github/workflows/ci.yml")
    lines = re.findall(r"^[ \t]*PION_SHA:([^\n]*)", body, re.M)
    if len(lines) != 1 or not re.fullmatch(SHA, lines[0].strip()):
        raise ValueError("Invalid Pion pin in ci.yml")
    return lines[0].strip()


def timestamp(value):
    if not isinstance(value, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z", value
    ):
        raise ValueError("Invalid UTC timestamp")
    return datetime.fromisoformat(value[:-1] + "+00:00")


def is_toolchain(key):
    return bool(TOOLCHAIN_KEY.fullmatch(key))


def is_managed(key):
    return bool(
        TOOLCHAIN_KEY.fullmatch(key)
        or CAS_SHARDED.fullmatch(key)
        or CAS_LEGACY.fullmatch(key)
    )


def entry_ttl(row, pin):
    if row["ref"] != MAIN:
        return NON_MAIN_TTL
    key = row["key"]
    if TOOLCHAIN_KEY.fullmatch(key):
        return OLD_PIN_TOOLCHAIN_TTL
    m = CAS_SHARDED.fullmatch(key)
    if m and m.group("sha") == pin:
        return CURRENT_CAS_GRACE
    return OLD_PIN_CAS_TTL


def _priority(row, pin):
    if row["ref"] != MAIN:
        return 0
    key = row["key"]
    if TOOLCHAIN_KEY.fullmatch(key):
        return 2
    m = CAS_SHARDED.fullmatch(key)
    if m and m.group("sha") == pin:
        return 3
    return 1


def candidates(rows, pin, now):
    needed = {prefix + pin for prefix in TOOLS}
    current_cas_groups = defaultdict(list)
    current_shards_present = defaultdict(set)
    current_legacy_cas = []
    ready = []

    current_cas_cutoff = now - CURRENT_CAS_GRACE
    old_pin_cas_cutoff = now - OLD_PIN_CAS_TTL
    old_pin_tool_cutoff = now - OLD_PIN_TOOLCHAIN_TTL
    non_main_cutoff = now - NON_MAIN_TTL
    max_time = now + CLOCK_SKEW_TOLERANCE

    for row in rows:
        ref, key, version = row.get("ref"), row.get("key"), row.get("version")
        if not isinstance(ref, str) or not ref or not isinstance(key, str) or not key:
            continue
        try:
            created = timestamp(row["created_at"])
            accessed = timestamp(row["last_accessed_at"])
        except (KeyError, TypeError, ValueError):
            continue
        size = row.get("size_in_bytes")
        ident = row.get("id")
        if (
            type(ident) is not int
            or ident <= 0
            or type(size) is not int
            or size <= 0
            or not isinstance(version, str)
            or not re.fullmatch(HASH, version)
            or not created <= accessed <= max_time
        ):
            continue

        if ref != MAIN:
            if accessed < non_main_cutoff:
                ready.append(row)
            continue

        needed.discard(key)

        if m := TOOLCHAIN_KEY.fullmatch(key):
            if m.group("sha") != pin and accessed < old_pin_tool_cutoff:
                ready.append(row)
        elif m := CAS_SHARDED.fullmatch(key):
            platform, shard, sha = m.group("platform"), m.group("shard"), m.group("sha")
            if sha == pin:
                current_shards_present[platform].add(shard)
                current_cas_groups[(platform, shard, version)].append(
                    (created, ident, accessed < current_cas_cutoff, row)
                )
            elif accessed < old_pin_cas_cutoff:
                ready.append(row)
        elif m := CAS_LEGACY.fullmatch(key):
            platform, sha = m.group("platform"), m.group("sha")
            if sha == pin:
                if accessed < old_pin_cas_cutoff:
                    current_legacy_cas.append((platform, row))
            elif accessed < old_pin_cas_cutoff:
                ready.append(row)

    if needed:
        raise MissingToolchainCache("Missing current toolchain cache")

    for entries in current_cas_groups.values():
        ready.extend(
            row for _, _, old, row in sorted(entries, reverse=True)[KEEP_CURRENT_CAS:] if old
        )

    for platform, row in current_legacy_cas:
        if current_shards_present[platform] >= set(SHARDS):
            ready.append(row)

    return sorted(
        ready,
        key=lambda r: (
            _priority(r, pin),
            -r["size_in_bytes"],
            r["id"],
        ),
    )


def batch(rows):
    result = []
    left = MAX_BATCH_BYTES
    for row in rows:
        if row["size_in_bytes"] <= left:
            result.append(row)
            left -= row["size_in_bytes"]
            if len(result) == MAX_BATCH_COUNT:
                break
    return result


def api(path, deadline, method="GET"):
    remaining = deadline - time.monotonic()
    if remaining < 1:
        raise BudgetExpired("Maintenance budget exhausted")
    request = Request(
        f"https://api.github.com/repos/{REPO}/{path}",
        method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    request.add_unredirected_header("Authorization", "Bearer " + os.environ["GH_TOKEN"])
    try:
        response = urlopen(request, timeout=min(15, remaining))
    except HTTPError as error:
        with error:
            headers = error.headers or {}
            if error.code == 429 or headers.get("Retry-After") is not None:
                raise BudgetExpired("Rate limited by API") from None
            remaining_hdr = headers.get("X-RateLimit-Remaining")
            if remaining_hdr is not None:
                try:
                    if int(remaining_hdr) < 200:
                        raise BudgetExpired("Low API quota") from None
                except ValueError:
                    pass
            if error.code == 403:
                try:
                    body = error.read(4096).decode("utf-8", "replace").lower()
                except OSError:
                    body = ""
                if "rate limit" in body:
                    raise BudgetExpired("Rate limited by API") from None
        raise
    with response:
        if int(response.headers["X-RateLimit-Remaining"]) < 200:
            raise BudgetExpired("Low API quota")
        if method == "GET":
            return json.load(response)
        if response.status != 204:
            raise ValueError("Unexpected deletion response")


def verify_entry(row, pin, deadline):
    query = urlencode(dict(ref=row["ref"], key=row["key"], per_page=100))
    data = api("actions/caches?" + query, deadline)
    rows = data["actions_caches"]
    count = data["total_count"]
    if type(count) is not int or count < 0 or not isinstance(rows, list):
        raise ValueError("Invalid cache verification response")
    matches = [entry for entry in rows if entry.get("id") == row["id"]]
    if len(matches) > 1:
        raise ValueError("Duplicate cache identity")
    fields = ("key", "ref", "version", "size_in_bytes", "created_at", "last_accessed_at")
    cutoff = datetime.now(timezone.utc) - entry_ttl(row, pin)
    if (
        count != len(rows)
        or len(matches) != 1
        or any(matches[0].get(field) != row[field] for field in fields)
        or timestamp(row["last_accessed_at"]) >= cutoff
    ):
        print(f"Cache {row['id']} changed or vanished, skipping")
        return False
    return True


def _snapshot_pages(deadline, main_only):
    rows = []
    seen = set()
    total = None
    while total is None or len(rows) < total:
        params = dict(
            sort="created_at", direction="asc", per_page=100, page=len(rows) // 100 + 1
        )
        if main_only:
            params["ref"] = MAIN
        query = urlencode(params)
        data = api("actions/caches?" + query, deadline)
        count = data["total_count"]
        page = data["actions_caches"]
        if type(count) is not int or count < 0 or not isinstance(page, list):
            raise ValueError("Inconsistent cache pagination")
        if total not in (None, count) or len(page) != min(100, count - len(rows)):
            raise ConcurrentChange("Cache list changed during snapshot")
        total = count
        for row in page:
            ident = row["id"]
            ref = row.get("ref")
            if type(ident) is not int or ident <= 0 or not isinstance(ref, str) or not ref:
                raise ValueError("Unexpected cache identity")
            if main_only and ref != MAIN:
                raise ValueError("Unexpected cache identity")
            if ident in seen:
                raise ConcurrentChange("Cache list shifted during snapshot")
            seen.add(ident)
            rows.append(row)
    return rows


def snapshot_all(deadline):
    return _snapshot_pages(deadline, main_only=False)


def runs_idle(deadline, run_id, now=None):
    cutoff = (now or datetime.now(timezone.utc)) - timedelta(hours=24)
    for status in ("queued", "in_progress"):
        for attempt in range(2):
            data = api(f"actions/runs?status={status}&per_page=100", deadline)
            runs = data["workflow_runs"]
            count = data["total_count"]
            if (
                type(count) is int
                and count == len(runs) <= 100
                and all(run.get("status") == status for run in runs)
            ):
                break
            if attempt or deadline - time.monotonic() < 3:
                print("Inconsistent workflow runs, deferring toolchain maintenance")
                return False
            time.sleep(2)
        for run in runs:
            if status == "queued":
                created = timestamp(run.get("created_at"))
                updated = timestamp(run.get("updated_at"))
                if max(created, updated) < cutoff:
                    print(f"Ignoring stale queued run {run['id']}")
                    continue
            if run["id"] != run_id:
                print("Other runs detected, deferring toolchain maintenance")
                return False
    return True


def main_unchanged(deadline, head):
    ref = api("git/ref/heads/main", deadline)
    try:
        current = ref["object"]["sha"]
    except (KeyError, TypeError):
        raise ValueError("Invalid main SHA") from None
    if not isinstance(current, str) or not re.fullmatch(SHA, current):
        raise ValueError("Invalid main SHA")
    if current != head:
        print("Main moved, deferring maintenance")
        return False
    return True


def run():
    env = os.environ
    if env["GITHUB_REPOSITORY"] != REPO or env["GITHUB_REF"] != MAIN:
        raise ValueError("Unexpected repository or ref")
    start = int(env["JOB_START_EPOCH"])
    elapsed = time.time() - start
    if not 0 <= elapsed < 150:
        raise TimeoutError("Invalid start time or expired budget")
    deadline = time.monotonic() + 150 - elapsed
    head = git("rev-parse", "HEAD")
    if head != env["GITHUB_SHA"] or not re.fullmatch(SHA, head):
        raise ValueError("Unexpected checkout")
    pin = read_pin()
    run_id = int(env["GITHUB_RUN_ID"])
    if not main_unchanged(deadline, head):
        return
    allow_toolchains = runs_idle(deadline, run_id)
    now = datetime.now(timezone.utc)
    try:
        rows = snapshot_all(deadline)
    except ConcurrentChange as exc:
        print(f"{exc}, deferring maintenance")
        return
    try:
        ready = candidates(rows, pin, now)
    except MissingToolchainCache:
        if not allow_toolchains:
            print("Current toolchain cache missing while other runs are active, deferring maintenance")
            return
        raise
    if not allow_toolchains:
        ready = [row for row in ready if row["ref"] != MAIN or not is_toolchain(row["key"])]
    selected = batch(ready)
    if not main_unchanged(deadline, head):
        return
    dry = env.get("DRY_RUN") != "false"
    main_count = sum(1 for r in rows if r["ref"] == MAIN)
    non_main_count = len(rows) - main_count
    unmanaged = sum(1 for r in rows if r["ref"] == MAIN and not is_managed(r["key"]))
    total_bytes = sum(r.get("size_in_bytes", 0) for r in rows if type(r.get("size_in_bytes")) is int)
    selected_bytes = sum(r["size_in_bytes"] for r in selected)
    print(
        f"dry_run={dry} idle={allow_toolchains} main={main_count} non_main={non_main_count} "
        f"unmanaged={unmanaged} total_mb={total_bytes // 1048576} eligible={len(ready)} "
        f"batch={len(selected)} batch_mb={selected_bytes // 1048576}"
    )
    last_idle_check = None
    for row in selected:
        print(f"Candidate {row['id']} {row['ref']} {row['size_in_bytes'] // 1048576}MB {row['key']}")
        if dry:
            continue
        if row["ref"] == MAIN and is_toolchain(row["key"]):
            if not allow_toolchains:
                print(f"Skipping toolchain {row['id']} while other runs are active")
                continue
            if last_idle_check is None or time.monotonic() - last_idle_check >= IDLE_RECHECK_S:
                if not runs_idle(deadline, run_id):
                    allow_toolchains = False
                    print(f"Skipping toolchain {row['id']} while other runs are active")
                    continue
                last_idle_check = time.monotonic()
        if not verify_entry(row, pin, deadline):
            continue
        if not main_unchanged(deadline, head):
            return
        try:
            api(f"actions/caches/{row['id']}", deadline, "DELETE")
        except HTTPError as error:
            if error.code == 404:
                print(f"Already removed {row['id']}")
                continue
            raise
        print(f"Removed {row['id']}")


if __name__ == "__main__":
    try:
        run()
    except BudgetExpired as exc:
        print(exc)
