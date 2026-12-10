# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Local, durable, one-use intent ledger. Stores digests, not request bodies or tokens."""

import hashlib
import json
import os
import secrets
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

from huaweicloud_mcp_core.errors import McpToolError


# Unresolved ledger rows (submitted/unknown) auto-release this many seconds
# after their plan expiry: crash orphans and unknown-outcome records keep their
# evidence but stop blocking equivalent intents once the window passes.
_UNRESOLVED_WINDOW = 86400


def fingerprint(scope):
    return hashlib.sha256(
        json.dumps(scope, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


class PlanStore:
    def __init__(self, path=None):
        self.path = Path(
            path
            or os.getenv(
                "HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_STATE_FILE",
                str(Path.home() / ".local/state/huaweicloud-supabase/plans.sqlite3"),
            )
        )

    @contextmanager
    def connect(self):
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        if self.path.is_symlink():
            raise McpToolError("MCP_GUARDRAIL_BLOCKED", "State file must not be a symlink")
        fd = os.open(self.path, os.O_CREAT | os.O_RDWR, 0o600)
        os.close(fd)
        if os.name != "nt":
            os.chmod(self.path, 0o600)
        db = sqlite3.connect(self.path, timeout=10)
        db.execute(
            "CREATE TABLE IF NOT EXISTS plans (id TEXT PRIMARY KEY, digest TEXT, expires REAL, state TEXT, job TEXT)"
        )
        db.execute(
            "CREATE TABLE IF NOT EXISTS verification (plan TEXT PRIMARY KEY, checked_at REAL, kind TEXT)"
        )
        db.commit()
        self._sweep(db)
        try:
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def _sweep(self, db):
        """Opportunistic ledger maintenance on every connection.

        Expired prepared plans become 'expired' (they never blocked equivalent
        intents, this only keeps the table honest); submitted/unknown records
        older than the unresolved window become 'unresolved_timeout' so crash
        orphans and unknown outcomes stop blocking after a bounded time.
        """
        now = time.time()
        db.execute(
            "UPDATE plans SET state='expired' WHERE state='prepared' AND expires < ?",
            (now,),
        )
        db.execute(
            "UPDATE plans SET state='unresolved_timeout'"
            " WHERE state IN ('submitted','unknown') AND expires < ?",
            (now - _UNRESOLVED_WINDOW,),
        )
        db.commit()

    def issue(self, digest, ttl=600):
        plan = secrets.token_urlsafe(24)
        expires = time.time() + ttl
        with self.connect() as db:
            db.execute(
                "INSERT INTO plans VALUES (?,?,?,?,NULL)", (plan, digest, expires, "prepared")
            )
        return {"plan_id": plan, "expires_at": expires}

    def claim(self, plan, digest):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT digest,expires,state FROM plans WHERE id=?", (plan,)
            ).fetchone()
            if not row or row[0] != digest or row[1] < time.time() or row[2] != "prepared":
                raise McpToolError(
                    "MCP_GUARDRAIL_BLOCKED",
                    "Plan missing, changed, expired or already used",
                    hint="Preview again only after reconciling prior executions.",
                )
            # 'accepted' records no longer block: the cloud-side target re-read
            # before mutation is the in-flight guard; a finished execution is a
            # resolved outcome, and legitimate repeats of the same intent
            # (start/stop cycles, re-tests, config re-applies) must pass.
            blocker = db.execute(
                "SELECT id,state,job,expires FROM plans WHERE digest=?"
                " AND state IN ('submitted','unknown') ORDER BY expires DESC LIMIT 1",
                (digest,),
            ).fetchone()
            if blocker:
                age = max(0, int(time.time() - blocker[3]))
                raise McpToolError(
                    "MCP_GUARDRAIL_BLOCKED",
                    "Equivalent intent has an unresolved execution"
                    f" (prior record {blocker[0]}, state {blocker[1]},"
                    f" job {blocker[2] or 'n/a'}, recorded ~{age}s ago)",
                    hint=(
                        "Observe that job with show_operation_job_status to its"
                        " terminal state to resolve it; records without a job id or"
                        " left unobserved auto-release after the unresolved window"
                        f" ({_UNRESOLVED_WINDOW}s). Reconcile the outcome; do not"
                        " replay or delete ledger rows."
                    ),
                )
            db.execute("UPDATE plans SET state='submitted' WHERE id=?", (plan,))

    def resolve_job(self, job, resolved_state):
        """Mark ledger rows bound to a job as resolved once its terminal state is observed.

        Called from job observation: 'accepted'/'unknown' rows carrying the job
        id become 'completed' (job succeeded) or 'failed' (job failed), which
        releases the equivalent-intent guard while keeping the record.
        """
        if resolved_state not in ("completed", "failed"):
            raise ValueError("Invalid resolution state")
        with self.connect() as db:
            db.execute(
                "UPDATE plans SET state=? WHERE job=? AND state IN ('accepted','submitted','unknown')",
                (resolved_state, job),
            )

    def finish(self, plan, state, job=None):
        if state not in ("accepted", "unknown", "failed"):
            raise ValueError("Invalid execution state")
        with self.connect() as db:
            db.execute(
                "UPDATE plans SET state=?,job=? WHERE id=? AND state='submitted'",
                (state, job, plan),
            )

    def record(self, plan):
        """Internal only: never expose binding digest as a tool response."""
        with self.connect() as db:
            row = db.execute(
                "SELECT expires,state,job,digest FROM plans WHERE id=?", (plan,)
            ).fetchone()
            evidence = db.execute(
                "SELECT checked_at FROM verification WHERE plan=?", (plan,)
            ).fetchone()
        if not row:
            raise McpToolError("MCP_NOT_FOUND", "Unknown plan")
        return {
            "plan_id": plan,
            "expires_at": row[0],
            "state": row[1],
            "job_id": row[2],
            "digest": row[3],
            "resource_checked_at": evidence[0] if evidence else None,
        }

    def inspect(self, plan):
        result = self.record(plan)
        result.pop("digest")
        return {
            **result,
            "resource_verified": result["state"] == "verified",
            "business_verified": False,
            "completion_verified": False,
        }
