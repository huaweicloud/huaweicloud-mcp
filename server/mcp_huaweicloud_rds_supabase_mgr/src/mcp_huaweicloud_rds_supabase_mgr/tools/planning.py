# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Planning tools: capability declaration, creation arrangement and SSL planning."""

from typing import Literal

from huaweicloud_mcp_core.security import ToolRisk, guard

from mcp_huaweicloud_rds_supabase_mgr import visual
from mcp_huaweicloud_rds_supabase_mgr.server import mcp
from mcp_huaweicloud_rds_supabase_mgr.service.planning import PlanningService

# Module-level service keeps the original registration-time singleton semantics.
_service = PlanningService()


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def get_supabase_capabilities() -> dict[str, object]:
    """Declare this MCP's capability envelope.

    Scenario: the session starts and the caller wants to confirm the operation
    boundary before anything else. Returns transport mode, execution policy,
    implemented operations and the six scenario contracts. Purely offline
    declaration; no cloud state is probed. Call this first in a session.

    Returns:
        Capability declaration including supported operations and contracts.
    """
    return _service.capabilities()


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def plan_supabase_creation_arrangement(
    manage_type: Literal["newly_instance", "existed_instance"],
    az_code: str | None = None,
    mode: Literal["Single", "Ha"] | None = None,
    page: int = 1,
    instance_id: str | None = None,
    detect_access_ip: bool = False,
    needs_storage: bool | None = None,
    needs_public_access: bool | None = None,
    needs_ssl: bool | None = None,
    needs_email_login: bool | None = None,
    needs_github_login: bool | None = None,
    include_visual: bool = False,
) -> dict[str, object]:
    """Plan the end-to-end creation arrangement and parameter baseline.

    Scenario: user wants to create a Supabase application and needs the
    orchestration flow, network plan, managed-instance flavor and intent
    branches before committing. Planning only — no resources are created.
    SSL and the public EIP are independent configuration modules and are not
    part of the arrangement. The visual chart duplicates the structured
    baseline; it is omitted by default to keep the payload compact — pass
    include_visual=true to receive it.

    Args:
        manage_type: newly_instance (create the managed PG together with
            the application, recommended) or existed_instance (attach an
            existing PG).
        az_code: target availability zone for instance placement.
        mode: deployment mode filter (Single/Ha).
        page: arrangement page to return.
        instance_id: existing PostgreSQL instance when linking.
        detect_access_ip: include the caller's source-IP detection step.
        needs_storage: intent flag for OBS storage wiring.
        needs_public_access: intent flag for public EIP access.
        needs_ssl: intent flag for HTTPS/SSL.
        needs_email_login: intent flag for email-based sign-in.
        needs_github_login: intent flag for GitHub sign-in.
        include_visual: attach the visual chart of the arrangement
            (default false).

    Returns:
        Arrangement baseline with flow steps; the visual chart only when
        include_visual is true.
    """
    result = await _service.arrangement(
        manage_type,
        az_code,
        mode,
        page,
        instance_id,
        detect_access_ip,
        needs_storage,
        needs_public_access,
        needs_ssl,
        needs_email_login,
        needs_github_login,
    )
    if include_visual and result.get("status") == "arrangement_baseline":
        result["visual"] = visual.render_arrangement(result)
    return result


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def plan_supabase_ssl(enable_ssl: bool = True) -> dict[str, object]:
    """Plan an SSL enable/disable switch without executing the change.

    Scenario: user prepares to toggle SSL on a Supabase application and wants
    to review the plan and missing contracts first. Purely local planning with
    no cloud calls; use it to verify before submitting change_supabase_ssl.

    Args:
        enable_ssl: true plans enabling SSL, false plans disabling it.

    Returns:
        Planned switch state and any missing contract items.
    """
    return await _service.ssl(enable_ssl)
