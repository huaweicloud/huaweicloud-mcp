# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Credential-driven context discovery: resolve projects and a candidate RDS origin.

Runs before the MCP server is fully configured: uses the configured AK/SK
credentials to list IAM projects, derives the standard regional RDS endpoint
per project and optionally probes reachability with one bounded read-only
call. Never returns credentials or resource values; project identifiers and
names are returned for user selection.
"""

import os
import re

from mcp_huaweicloud_rds_supabase_mgr.client.sdk_core import SdkCoreClient
from mcp_huaweicloud_rds_supabase_mgr.service.operations import ROOT

IAM_ORIGIN = "https://iam.myhuaweicloud.com"
_REGION = re.compile(r"[a-z]{2,}-[a-z]+-\d+")


def derive_endpoint(region):
    """Standard regional RDS origin; only a successful probe confirms reachability."""
    return f"https://rds.{region}.myhuaweicloud.com"


def _region_of(name):
    return name if _REGION.fullmatch(name or "") else None


def _iam_client():
    """Client for the fixed global IAM origin; no project scoping is required."""
    ak = os.getenv("HUAWEICLOUD_ACCESS_KEY", "")
    sk = os.getenv("HUAWEICLOUD_SECRET_KEY", "")
    if not ak or not sk or any(c in v for v in (ak, sk) for c in ("\r", "\n")):
        return None, "Missing or invalid SDK credentials"
    return SdkCoreClient(endpoint=IAM_ORIGIN, project="", ak=ak, sk=sk, allow_loopback=True), None


async def _projects():
    """Return (projects, error, network_attempted); never raises, never echoes credentials."""
    client, error = _iam_client()
    if error:
        return None, error, False
    try:
        _, data = await client.request("GET", "/v3/projects")
        projects = data.get("projects") if isinstance(data, dict) else None
        if not isinstance(projects, list) or not projects:
            return None, "No projects are visible to these credentials", True
        return projects[:50], None, True
    except Exception:
        return (
            None,
            "IAM query failed; verify credentials, IAM reachability and proxy/CA settings",
            True,
        )


async def _probe(endpoint, project_id):
    """One bounded read-only application-list call; response values are discarded."""
    try:
        ak = os.getenv("HUAWEICLOUD_ACCESS_KEY", "")
        sk = os.getenv("HUAWEICLOUD_SECRET_KEY", "")
        client = SdkCoreClient(
            endpoint=endpoint, project=project_id, ak=ak, sk=sk, allow_loopback=True
        )
        status, _ = await client.request(
            "GET", ROOT + "/applications", query={"limit": 1, "offset": 0, "type": "supabase"}
        )
        return {"reachable": bool(200 <= status < 300), "verified": False}
    except Exception:
        return {"reachable": False, "verified": False}


async def discover(probe=False):
    """Resolve selectable candidates (project + endpoint) from the configured credentials."""
    projects, error, attempted = await _projects()
    if error:
        return {"mode": "discover", "passed": False, "network_attempted": attempted, "error": error}
    explicit = os.getenv("HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_ENDPOINT", "").strip()
    candidates = []
    for project in projects:
        pid = str(project.get("id") or "")
        name = str(project.get("name") or "")
        region = _region_of(name)
        if explicit:
            endpoint, source = explicit, "explicit"
        elif region:
            endpoint, source = derive_endpoint(region), "derived"
        else:
            endpoint, source = None, "manual"
        candidate = {
            "project_id": pid,
            "project_name": name,
            "region": region,
            "endpoint": endpoint,
            "endpoint_source": source,
            "suggested_env": {
                "HUAWEICLOUD_PROJECT_ID": pid,
                "HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_ENDPOINT": endpoint,
            }
            if endpoint
            else None,
        }
        if probe and endpoint:
            candidate["probe"] = await _probe(endpoint, pid)
        candidates.append(candidate)
    return {
        "mode": "discover",
        "passed": bool(candidates),
        "transport": "sdk_core",
        "network_attempted": True,
        "explicit_endpoint_configured": bool(explicit),
        "candidates": candidates,
        "note": "Pick one candidate and write its suggested_env into the MCP client "
        "environment. Derived endpoints follow the standard regional RDS pattern; "
        "only a successful probe confirms reachability, which is not permission "
        "or production acceptance.",
    }
