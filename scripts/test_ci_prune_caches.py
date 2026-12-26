#!/usr/bin/env python3
"""Offline retention, workflow-parity, and API boundary tests for ci_prune_caches.py."""

import os
import re
import time
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from io import BytesIO, StringIO
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import ci_prune_caches as p

REPO_ROOT = Path(__file__).resolve().parent.parent
PIN = "a" * 40
OLD_PIN = "1" * 40
HEAD = "b" * 40
DIGEST = "c" * 64
NOW = datetime.now(timezone.utc).replace(microsecond=0)
RECENT = NOW.isoformat().replace("+00:00", "Z")
OLD_2H = (NOW - timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
EDGE_1H = (NOW - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
OLD_25H = (NOW - timedelta(hours=25)).strftime("%Y-%m-%dT%H:%M:%SZ")
EDGE_24H = (NOW - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
OLD_80H = (NOW - timedelta(hours=80)).strftime("%Y-%m-%dT%H:%M:%SZ")
EDGE_72H = (NOW - timedelta(hours=72)).strftime("%Y-%m-%dT%H:%M:%SZ")
STALE_Q = (NOW - timedelta(hours=25)).isoformat().replace("+00:00", "Z")


def queued(i, created_at=STALE_Q, updated_at=STALE_Q):
    return dict(id=i, status="queued", created_at=created_at, updated_at=updated_at)


def item(i, key, **fields):
    return dict(
        dict(
            id=i,
            key=key,
            ref=p.MAIN,
            version=DIGEST,
            size_in_bytes=100 * 1024 * 1024,
            created_at=OLD_80H,
            last_accessed_at=OLD_80H,
        ),
        **fields,
    )


PINS = [item(i, prefix + PIN, size_in_bytes=4 * 1024 * 1024) for i, prefix in enumerate(p.TOOLS, 1)]


def eligible(*rows):
    return p.candidates(PINS + list(rows), PIN, NOW)


class WorkflowParity(unittest.TestCase):
    def test_ci_workflow_pin_and_keys_are_managed(self):
        ci_yml = (REPO_ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        pins = re.findall(r"^[ \t]*PION_SHA:([^\n]*)", ci_yml, re.M)
        self.assertEqual(len(pins), 1)
        self.assertRegex(pins[0].strip(), rf"^{p.SHA}$")

        keys = re.findall(r"^[ \t]*key:[ \t]*(.+?)[ \t]*$", ci_yml, re.M)
        concrete = []
        for raw in keys:
            if "steps." in raw:
                continue
            expanded = raw.replace("${{ env.PION_SHA }}", PIN)
            expanded = re.sub(r"\$\{\{\s*hashFiles\([^}]+\)\s*\}\}", DIGEST, expanded)
            concrete.append(expanded)
        self.assertGreaterEqual(len(concrete), 6)
        for key in concrete:
            self.assertTrue(p.is_managed(key), f"ci.yml cache key not recognized: {key}")


class Retention(unittest.TestCase):
    def test_pin_parse(self):
        valid = "  PION_SHA: " + PIN
        with patch.object(p, "git", return_value=valid):
            self.assertEqual(p.read_pin(), PIN)
        for bad in ("", valid + "0", valid + "\n" + valid, "# " + valid):
            with patch.object(p, "git", return_value=bad), self.assertRaises(ValueError):
                p.read_pin()

    def test_missing_current_toolchain(self):
        for i in range(len(PINS)):
            rows = PINS.copy()
            rows[i] = dict(rows[i], ref="refs/pull/1/merge")
            with self.assertRaises(p.MissingToolchainCache):
                p.candidates(rows, PIN, NOW)

    def test_current_toolchains_and_unknown_keys_protected(self):
        self.assertEqual(eligible(), [])
        unknown = item(10, "unknown-cache-" + DIGEST)
        self.assertFalse(p.is_managed(unknown["key"]))
        self.assertEqual(eligible(unknown), [])

    def test_current_pin_sharded_cas_keeps_newest_two(self):
        for plat in p.PLATFORMS:
            for shard in p.SHARDS:
                rows = [
                    item(
                        10 + k,
                        f"pion-cas-{plat}-{shard}-{PIN}-{k:064x}",
                        created_at=(NOW - timedelta(hours=5 - k)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                        last_accessed_at=OLD_2H,
                    )
                    for k in range(4)
                ]
                # Keeps newest 2 (k=2,3); prunes older 2 (k=0,1) once past 1h grace.
                got = eligible(*rows)
                self.assertEqual([r["id"] for r in got], [10, 11], f"{plat}/{shard}")
                # Entry accessed at exact 1h boundary is protected.
                rows[0] = dict(rows[0], last_accessed_at=EDGE_1H)
                got2 = eligible(*rows)
                self.assertEqual([r["id"] for r in got2], [11], f"{plat}/{shard} boundary")

    def test_superseded_pin_cas_sharded_and_legacy(self):
        rows = [
            item(10, f"pion-cas-linux-x86_64-components-{OLD_PIN}-{DIGEST}", last_accessed_at=OLD_25H),
            item(11, f"pion-cas-darwin-arm64-blocks-{OLD_PIN}-{DIGEST}", last_accessed_at=EDGE_24H),
            item(12, f"pion-cas-linux-x86_64-{OLD_PIN}-{DIGEST}", last_accessed_at=OLD_25H),
            item(13, f"pion-cas-darwin-arm64-{OLD_PIN}-{DIGEST}", last_accessed_at=OLD_2H),
        ]
        got = eligible(*rows)
        self.assertEqual([r["id"] for r in got], [10, 12])

    def test_current_pin_legacy_cas_waits_for_both_shards(self):
        legacy = item(20, f"pion-cas-linux-x86_64-{PIN}-{DIGEST}", last_accessed_at=OLD_25H)
        comp = item(21, f"pion-cas-linux-x86_64-components-{PIN}-{DIGEST}", last_accessed_at=RECENT)
        blk = item(22, f"pion-cas-linux-x86_64-blocks-{PIN}-{DIGEST}", last_accessed_at=RECENT)
        self.assertEqual(eligible(legacy), [])
        self.assertEqual(eligible(legacy, comp), [])
        self.assertEqual(eligible(legacy, comp, blk), [legacy])

    def test_superseded_pin_toolchains_ttl(self):
        old_tc = item(30, f"pion-toolchain-linux-x86_64-{OLD_PIN}", last_accessed_at=OLD_80H)
        edge_tc = item(31, f"pion-toolchain-darwin-arm64-{OLD_PIN}", last_accessed_at=EDGE_72H)
        self.assertEqual(eligible(old_tc, edge_tc), [old_tc])

    def test_non_main_stale_pruned_first(self):
        nm_stale = item(40, "any-pr-key", ref="refs/pull/9/merge", last_accessed_at=OLD_80H)
        nm_edge = item(41, "any-pr-key", ref="refs/pull/10/merge", last_accessed_at=EDGE_72H)
        old_cas = item(42, f"pion-cas-linux-x86_64-{OLD_PIN}-{DIGEST}", size_in_bytes=300 * 1024 * 1024)
        self.assertEqual([r["id"] for r in eligible(old_cas, nm_stale, nm_edge)], [40, 42])

    def test_priority_order_and_batch_limits(self):
        nm = item(50, "pr-cache", ref="refs/pull/1/merge", size_in_bytes=10)
        old_cas_big = item(51, f"pion-cas-linux-x86_64-{OLD_PIN}-{1:064x}", size_in_bytes=300)
        old_cas_small = item(52, f"pion-cas-linux-x86_64-{OLD_PIN}-{2:064x}", size_in_bytes=100)
        old_tc = item(53, f"pion-toolchain-linux-x86_64-{OLD_PIN}", size_in_bytes=500)
        cur_cas = [
            item(
                60 + k,
                f"pion-cas-linux-x86_64-components-{PIN}-{k:064x}",
                created_at=(NOW - timedelta(hours=5 - k)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                last_accessed_at=OLD_2H,
                size_in_bytes=999,
            )
            for k in range(3)
        ]
        got = eligible(old_cas_small, old_tc, *cur_cas, old_cas_big, nm)
        self.assertEqual([r["id"] for r in got], [50, 51, 52, 53, 60])

        many = [item(100 + i, f"pion-cas-linux-x86_64-{OLD_PIN}-{i:064x}", size_in_bytes=1024) for i in range(80)]
        self.assertEqual(len(p.batch(many)), p.MAX_BATCH_COUNT)
        huge = item(200, f"pion-cas-linux-x86_64-{OLD_PIN}-{DIGEST}", size_in_bytes=p.MAX_BATCH_BYTES)
        self.assertEqual(p.batch([huge, many[0]]), [huge])
        over = dict(huge, size_in_bytes=p.MAX_BATCH_BYTES + 1)
        self.assertEqual(p.batch([over]), [])

    def test_slight_clock_skew_accepted_and_far_future_ignored(self):
        skewed = (NOW + timedelta(seconds=3)).strftime("%Y-%m-%dT%H:%M:%SZ")
        pins = [
            item(1, p.TOOLS[0] + PIN, created_at=skewed, last_accessed_at=skewed),
            item(2, p.TOOLS[1] + PIN, created_at=RECENT, last_accessed_at=RECENT),
        ]
        far_future = item(3, f"pion-cas-linux-x86_64-{OLD_PIN}-{DIGEST}", last_accessed_at="2099-01-01T00:00:00Z")
        self.assertEqual(p.candidates(pins + [far_future], PIN, NOW), [])

    def test_rate_limit(self):
        with patch.dict(os.environ, GH_TOKEN="test"), patch.object(p, "urlopen") as request:
            response = request.return_value
            response.headers = {"X-RateLimit-Remaining": "199"}
            with self.assertRaises(p.BudgetExpired):
                p.api("actions/caches", time.monotonic() + 20)
            response.headers["X-RateLimit-Remaining"] = "200"
            response.read.return_value = b"{}"
            self.assertEqual(p.api("actions/caches", time.monotonic() + 20), {})
            request.side_effect = p.HTTPError(
                "https://api.github.com", 429, "too many", {"X-RateLimit-Remaining": "500"}, BytesIO()
            )
            with self.assertRaises(p.BudgetExpired):
                p.api("actions/caches", time.monotonic() + 20)
            request.side_effect = p.HTTPError(
                "https://api.github.com",
                403,
                "forbidden",
                {"X-RateLimit-Remaining": "500"},
                BytesIO(b'{"message":"You have exceeded a secondary rate limit."}'),
            )
            with self.assertRaises(p.BudgetExpired):
                p.api("actions/caches", time.monotonic() + 20)
            request.side_effect = p.HTTPError(
                "https://api.github.com",
                403,
                "forbidden",
                {"X-RateLimit-Remaining": "500"},
                BytesIO(b'{"message":"Resource not accessible by integration"}'),
            )
            with self.assertRaises(p.HTTPError):
                p.api("actions/caches", time.monotonic() + 20)


class Maintenance(unittest.TestCase):
    def setUp(self):
        env = dict(
            GITHUB_REPOSITORY=p.REPO,
            GITHUB_REF=p.MAIN,
            GITHUB_RUN_ID="99",
            GITHUB_SHA=HEAD,
            JOB_START_EPOCH=str(int(time.time())),
            DRY_RUN="false",
        )
        self.enterContext(patch.dict(os.environ, env, clear=True))
        self.enterContext(patch.object(p, "git", return_value=HEAD))
        self.enterContext(patch.object(p, "read_pin", return_value=PIN))
        self.enterContext(patch.object(p, "api", side_effect=self.fake))
        self.rows = PINS + [
            item(10, f"pion-cas-linux-x86_64-{OLD_PIN}-{1:064x}"),
            item(11, f"pion-toolchain-linux-x86_64-{OLD_PIN}", size_in_bytes=4 * 1024 * 1024),
        ]
        self.deleted = []
        self.head = HEAD
        self.queued = []
        self.running = [dict(id=99, status="in_progress")]
        self.change = None

    def fake(self, path, deadline, method="GET"):
        if method == "DELETE":
            ident = int(path.rsplit("/", 1)[1])
            self.deleted.append(path)
            self.rows = [r for r in self.rows if r["id"] != ident]
            if self.change:
                self.change()
            return None
        if path.startswith("actions/runs?"):
            params = parse_qs(urlsplit(path).query)
            runs = {"queued": self.queued, "in_progress": self.running}[params["status"][0]]
            return dict(total_count=len(runs), workflow_runs=runs)
        if path == "git/ref/heads/main":
            return {"object": {"sha": self.head}}
        self.assertTrue(path.startswith("actions/caches?"))
        params = parse_qs(urlsplit(path).query)
        rows = self.rows
        if "ref" in params:
            rows = [r for r in rows if r["ref"] == params["ref"][0]]
        if "key" in params:
            prefix = params["key"][0]
            rows = [r for r in rows if r["key"].startswith(prefix)]
        start = (int(params.get("page", ["1"])[0]) - 1) * 100
        return dict(total_count=len(rows), actions_caches=[r.copy() for r in rows[start : start + 100]])

    def test_dry_run_and_apply(self):
        for val in ("true", "", "False"):
            os.environ["DRY_RUN"] = val
            with redirect_stdout(StringIO()):
                p.run()
            self.assertEqual(self.deleted, [])
        os.environ["DRY_RUN"] = "false"
        with redirect_stdout(StringIO()):
            p.run()
        self.assertEqual(self.deleted, ["actions/caches/10", "actions/caches/11"])

    def test_busy_defers_toolchains_only(self):
        self.running.append(dict(id=100, status="in_progress"))
        with redirect_stdout(StringIO()):
            p.run()
        self.assertEqual(self.deleted, ["actions/caches/10"])

    def test_missing_toolchain_defers_when_busy_and_raises_when_idle(self):
        self.rows = [PINS[0]]
        self.running.append(dict(id=100, status="in_progress"))
        out = StringIO()
        with redirect_stdout(out):
            self.assertIsNone(p.run())
        self.assertIn("deferring maintenance", out.getvalue())

        self.running = [dict(id=99, status="in_progress")]
        with self.assertRaises(p.MissingToolchainCache):
            p.run()

    def test_head_moved_stops_pruning(self):
        self.change = lambda: setattr(self, "head", PIN)
        out = StringIO()
        with redirect_stdout(out):
            p.run()
        self.assertIn("Main moved, deferring maintenance", out.getvalue())
        self.assertEqual(self.deleted, ["actions/caches/10"])

    def test_verify_entry_skips_changed_row(self):
        self.rows = PINS + [
            item(10, f"pion-cas-linux-x86_64-{OLD_PIN}-{1:064x}"),
            item(11, f"pion-cas-linux-x86_64-{OLD_PIN}-{2:064x}"),
        ]
        self.change = lambda: next(r for r in self.rows if r["id"] == 11).update(last_accessed_at=EDGE_24H)
        with redirect_stdout(StringIO()):
            p.run()
        self.assertEqual(self.deleted, ["actions/caches/10"])

    def test_delete_404_ignored_500_raises(self):
        base = self.fake

        def side_404(path, deadline, method="GET"):
            if method == "DELETE" and path == "actions/caches/10":
                raise p.HTTPError("https://api.github.com", 404, "not found", {}, BytesIO())
            return base(path, deadline, method)

        p.api.side_effect = side_404
        with redirect_stdout(StringIO()):
            p.run()
        self.assertEqual(self.deleted, ["actions/caches/11"])

        self.deleted.clear()
        self.rows = PINS + [item(10, f"pion-cas-linux-x86_64-{OLD_PIN}-{1:064x}")]

        def side_500(path, deadline, method="GET"):
            if method == "DELETE":
                raise p.HTTPError("https://api.github.com", 500, "err", {}, BytesIO())
            return base(path, deadline, method)

        p.api.side_effect = side_500
        with redirect_stdout(StringIO()), self.assertRaises(p.HTTPError):
            p.run()

    def test_stale_queued_run_ignored(self):
        self.queued = [queued(97)]
        with redirect_stdout(StringIO()):
            p.run()
        self.assertEqual(self.deleted, ["actions/caches/10", "actions/caches/11"])

    def test_snapshot_concurrent_change_defers(self):
        first = dict(total_count=101, actions_caches=[item(i, f"pion-cas-linux-x86_64-{OLD_PIN}-{i:064x}") for i in range(1, 101)])
        p.api.side_effect = [
            {"object": {"sha": HEAD}},
            dict(total_count=0, workflow_runs=[]),
            dict(total_count=1, workflow_runs=self.running),
            first,
            dict(total_count=102, actions_caches=[item(101, f"pion-cas-linux-x86_64-{OLD_PIN}-{101:064x}")]),
        ]
        out = StringIO()
        with redirect_stdout(out):
            self.assertIsNone(p.run())
        self.assertIn("deferring maintenance", out.getvalue())
        self.assertEqual(self.deleted, [])


if __name__ == "__main__":
    unittest.main()
