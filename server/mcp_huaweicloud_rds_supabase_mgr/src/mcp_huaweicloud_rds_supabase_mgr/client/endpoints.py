# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Shared client-layer helpers: endpoint/project resolution and path segments."""

import json
import os
import re

from huaweicloud_mcp_core.errors import McpToolError


def segment(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", value):
        raise McpToolError("MCP_INVALID_ARGS", "Invalid resource identifier")
    return value


def error_detail(raw):
    """Parse a backend error body (bytes/str) into a bounded detail dict, or None."""
    try:
        parsed = json.loads(raw) if raw else {}
    except ValueError:
        return None
    if not isinstance(parsed, dict):
        return None
    source = parsed.get("error") if isinstance(parsed.get("error"), dict) else parsed
    detail = {
        k: str(source[k])[:300]
        for k in ("error_code", "error_msg", "code", "message", "request_id")
        if isinstance(source.get(k), (str, int))
    }
    return detail or None


def resolve_endpoint(explicit=None):
    """Endpoint resolution: an explicit HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_ENDPOINT
    override wins; otherwise the standard regional RDS origin is derived from
    HUAWEICLOUD_REGION."""
    if explicit:
        return explicit
    override = os.getenv("HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_ENDPOINT", "").strip()
    if override:
        return override
    region = os.getenv("HUAWEICLOUD_REGION", "").strip()
    if region:
        return f"https://rds.{region}.myhuaweicloud.com"
    return ""


def resolve_project(explicit=None):
    """Explicit value wins; otherwise the GaussDB-style IAM discovery resolves it.

    Lazy: called at construction for the explicit/env fast path only; the IAM
    discovery path runs on first use via ensure_project when the fast path
    yields nothing, keeping client construction side-effect free.
    """
    if explicit:
        return explicit
    return os.getenv("HUAWEICLOUD_PROJECT_ID", "").strip()


def ensure_project(project):
    """Return a usable project id, discovering via IAM when unset."""
    if project:
        return project
    from mcp_huaweicloud_rds_supabase_mgr.client.project import resolve_project_id

    return resolve_project_id()
