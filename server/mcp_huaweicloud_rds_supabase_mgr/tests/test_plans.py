# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

import concurrent.futures
import tempfile
import unittest
from pathlib import Path

from huaweicloud_mcp_core.errors import McpToolError

from mcp_huaweicloud_rds_supabase_mgr.service.plans import PlanStore


class PlansTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "plans.db"
        self.store = PlanStore(self.path)

    def test_expiry_binding(self):
        p = self.store.issue("a", ttl=-1)
        with self.assertRaises(McpToolError):
            self.store.claim(p["plan_id"], "a")
        p = self.store.issue("a")
        with self.assertRaises(McpToolError):
            self.store.claim(p["plan_id"], "changed")

    def test_restart_and_equivalent_intent(self):
        p = self.store.issue("a")
        self.store.claim(p["plan_id"], "a")
        self.store.finish(p["plan_id"], "unknown")
        fresh = PlanStore(self.path)
        with self.assertRaises(McpToolError):
            fresh.claim(p["plan_id"], "a")
        q = fresh.issue("a")
        with self.assertRaises(McpToolError):
            fresh.claim(q["plan_id"], "a")
        self.assertEqual(fresh.inspect(p["plan_id"])["state"], "unknown")

    def test_concurrent_claim(self):
        p = self.store.issue("a")

        def claim(_):
            try:
                self.store.claim(p["plan_id"], "a")
                return True
            except McpToolError:
                return False

        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            self.assertEqual(sum(pool.map(claim, range(2))), 1)

    def test_accepted_no_longer_blocks_repeat_intent(self):
        # A finished execution is a resolved outcome: repeating the identical
        # intent (start/stop cycles, re-tests, config re-applies) must pass.
        p = self.store.issue("a")
        self.store.claim(p["plan_id"], "a")
        self.store.finish(p["plan_id"], "accepted", "job-1")
        q = self.store.issue("a")
        self.store.claim(q["plan_id"], "a")
        self.store.finish(q["plan_id"], "accepted", "job-2")
        self.assertEqual(self.store.inspect(p["plan_id"])["state"], "accepted")

    def test_resolve_job_releases_unknown_blocker(self):
        # Observing a job's terminal state resolves unknown-outcome records.
        p = self.store.issue("a")
        self.store.claim(p["plan_id"], "a")
        self.store.finish(p["plan_id"], "unknown", "job-9")
        q = self.store.issue("a")
        with self.assertRaises(McpToolError) as caught:
            self.store.claim(q["plan_id"], "a")
        self.assertIn("job-9", str(caught.exception))
        self.store.resolve_job("job-9", "completed")
        self.assertEqual(self.store.inspect(p["plan_id"])["state"], "completed")
        self.store.claim(q["plan_id"], "a")

    def test_sweep_marks_expired_prepared(self):
        p = self.store.issue("a", ttl=-1)
        self.store.issue("b")  # any later connection sweeps stale rows
        self.assertEqual(self.store.record(p["plan_id"])["state"], "expired")

    def test_sweep_times_out_stale_unresolved(self):
        import sqlite3
        import time as _time

        p = self.store.issue("a")
        self.store.claim(p["plan_id"], "a")
        self.store.finish(p["plan_id"], "unknown", None)
        # Backdate the record beyond the unresolved window, then sweep.
        db = sqlite3.connect(self.path)
        db.execute(
            "UPDATE plans SET expires=? WHERE id=?",
            (_time.time() - 90000, p["plan_id"]),
        )
        db.commit()
        db.close()
        self.store.issue("b")
        self.assertEqual(
            self.store.record(p["plan_id"])["state"], "unresolved_timeout"
        )
        q = self.store.issue("a")
        self.store.claim(q["plan_id"], "a")  # blocker released by the sweep
