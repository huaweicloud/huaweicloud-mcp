# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Local, durable, one-use intent ledger. Stores digests, not request bodies or tokens.

Ported from mcp_server_rds_supabase_mgr/service/plans.py with two RDS-specific
adjustments:

1. The intent digest MUST include the target instance_id so a preview issued
   for instance A can never be claimed for a submit against instance B
   (parameter-grafting defense).
2. The default state-file path is service-specific.
"""

from __future__ import annotations

import hashlib
import json
import os
import secrets
import sqlite3
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from huaweicloud_mcp_core.errors import McpToolError

PLAN_TTL_SECONDS = 600  # previews are valid for 10 minutes, single use

# Crash orphans ('submitted' rows whose finish() never ran) and unobserved
# 'unknown' outcomes stop blocking equivalent intents after this window.
_UNRESOLVED_WINDOW_SECONDS = 86400


def intent_digest(scope: dict[str, Any]) -> str:
    """Stable digest of a write intent.

    The scope dict must include every parameter that identifies the operation:
    at minimum {"instance_id": ..., "method": ..., "operation": ..., "body": ...}.
    For instance-less operations (e.g. create) pass the request-file fingerprint
    under "body_ref" instead of a raw secret body.
    """
    return hashlib.sha256(
        json.dumps(scope, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


class PlanStore:
    """SQLite-backed one-use plan ledger (0700 dir / 0600 file, symlink-rejected)."""

    def __init__(self, path: str | None = None) -> None:
        default_path = str(Path.home() / ".local/state/huaweicloud-rds-pg/plans.sqlite3")
        # New prefixed name wins; unprefixed legacy name kept as fallback.
        env_path: str | None = (
            os.getenv("HUAWEICLOUD_MCP_RDS_PG_STATE_FILE")
            or os.getenv("RDS_PG_STATE_FILE")
        )
        resolved: str = path or env_path or default_path
        self.path = Path(resolved)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        if self.path.is_symlink():
            raise McpToolError(
                "MCP_GUARDRAIL_BLOCKED", "State file must not be a symlink"
            )
        fd = os.open(self.path, os.O_CREAT | os.O_RDWR, 0o600)
        os.close(fd)
        if os.name != "nt":
            os.chmod(self.path, 0o600)
        db = sqlite3.connect(self.path, timeout=10)
        db.execute(
            "CREATE TABLE IF NOT EXISTS plans"
            " (id TEXT PRIMARY KEY, digest TEXT, expires REAL, state TEXT, job TEXT)"
        )
        db.execute(
            "CREATE TABLE IF NOT EXISTS verification"
            " (plan TEXT PRIMARY KEY, checked_at REAL, kind TEXT)"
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

    def _sweep(self, db: sqlite3.Connection) -> None:
        """Opportunistic ledger maintenance on every connection.

        Expired prepared plans become 'expired' (they never blocked equivalent
        intents, this only keeps the table honest); submitted/unknown records
        older than the unresolved window become 'unresolved_timeout' so crash
        orphans and unobserved outcomes stop blocking after a bounded time.
        """
        now = time.time()
        db.execute(
            "UPDATE plans SET state='expired' WHERE state='prepared' AND expires < ?",
            (now,),
        )
        db.execute(
            "UPDATE plans SET state='unresolved_timeout'"
            " WHERE state IN ('submitted','unknown') AND expires < ?",
            (now - _UNRESOLVED_WINDOW_SECONDS,),
        )
        db.commit()

    def issue(self, digest: str, ttl: int = PLAN_TTL_SECONDS) -> dict[str, Any]:
        plan = secrets.token_urlsafe(24)
        expires = time.time() + ttl
        with self.connect() as db:
            db.execute(
                "INSERT INTO plans VALUES (?,?,?,?,NULL)", (plan, digest, expires, "prepared")
            )
        return {"plan_id": plan, "expires_at": expires}

    def claim(self, plan: str, digest: str) -> None:
        """Validate and consume a plan: exists, digest matches, unexpired, unused.

        Anti-replay: rejects when an equivalent intent has an execution whose
        outcome is still unresolved ('submitted' / 'unknown') - the defense
        against blind retries of timed-out async RDS submissions. 'accepted'
        rows no longer block: a finished execution is a resolved outcome, and
        legitimate repeats of the same intent (stop/start cycles, re-tests,
        re-applied config) must pass; the cloud-side target re-read before
        mutation remains the in-flight guard.
        Exit paths for a blocking row: resolve_job(job_id, state) once the
        prior job's terminal state is observed, the unresolved window
        auto-release, or reconcile(digest) after manual verification.
        """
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
            blocker = db.execute(
                "SELECT id,state,job,expires FROM plans WHERE digest=?"
                " AND state IN ('submitted','unknown')"
                " ORDER BY expires DESC LIMIT 1",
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
                        "Observe that job with show_pg_instance_job to its"
                        " terminal state to resolve it; records without a job id"
                        " or left unobserved auto-release after the unresolved"
                        f" window ({_UNRESOLVED_WINDOW_SECONDS}s). Reconcile the"
                        " outcome; do not replay or delete ledger rows."
                    ),
                )
            db.execute("UPDATE plans SET state='submitted' WHERE id=?", (plan,))

    def finish(self, plan: str, state: str, job: str | None = None) -> None:
        if state not in ("accepted", "unknown", "failed"):
            raise ValueError("Invalid execution state")
        with self.connect() as db:
            db.execute(
                "UPDATE plans SET state=?,job=? WHERE id=? AND state='submitted'",
                (state, job, plan),
            )

    def reconcile(self, digest: str) -> int:
        """Mark all resolved executions for a digest as verified.

        Manual exit path for unresolved rows that block legitimate re-runs of
        the same intent. After the caller has confirmed the prior execution's
        outcome (job completed, resource verified), calling reconcile clears
        the replay guard for that digest so the same operation can be
        re-previewed and re-submitted.

        Returns the number of rows transitioned to 'verified'.
        """
        with self.connect() as db:
            cursor = db.execute(
                "UPDATE plans SET state='verified'"
                " WHERE digest=? AND state IN ('submitted','accepted','unknown')",
                (digest,),
            )
            return cursor.rowcount

    def resolve_job(self, job: str, resolved_state: str) -> None:
        """Mark ledger rows bound to a job as resolved once its terminal state is observed.

        Called from job observation: 'accepted'/'submitted'/'unknown' rows
        carrying the job id become 'completed' (job succeeded) or 'failed'
        (job failed), which releases the equivalent-intent guard while
        keeping the record.
        """
        if resolved_state not in ("completed", "failed"):
            raise ValueError("Invalid resolution state")
        with self.connect() as db:
            db.execute(
                "UPDATE plans SET state=? WHERE job=?"
                " AND state IN ('accepted','submitted','unknown')",
                (resolved_state, job),
            )

    def record(self, plan: str) -> dict[str, Any]:
        """Internal only: never expose the binding digest as a tool response."""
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

    def inspect(self, plan: str) -> dict[str, Any]:
        result = self.record(plan)
        result.pop("digest")
        return {
            **result,
            "resource_verified": result["state"] == "verified",
            "business_verified": False,
            "completion_verified": False,
        }
