# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Creation-flow tools: create applications with a new or existing instance."""

from huaweicloud_mcp_core.security import ToolRisk, guard

from mcp_huaweicloud_rds_supabase_mgr import visual
from mcp_huaweicloud_rds_supabase_mgr.server import mcp
from mcp_huaweicloud_rds_supabase_mgr.service.creation_flow import CreationFlowService
from mcp_huaweicloud_rds_supabase_mgr.service.ledger import ResourceLedger


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def create_supabase_with_new_instance(
    request_ref: str,
    public_access_cidr: str = "auto",
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Create a Supabase application with a new managed PostgreSQL instance.

    Scenario: the recommended creation path. Security groups and the OBS
    bucket are prepared automatically and their identifiers are backfilled
    into the request before a single submission — the request file must not
    carry security_group_id (rejected with a removal hint, both at top level
    and inside managed_instance; a self-supplied group can be bound afterwards
    via change_supabase_security_group). public_access_cidr defines the
    ingress source for port 8443 with three choices. The response includes a
    workflow id for tracking and a visual chart.

    Args:
        request_ref: reference to the local request file with parameters.
        public_access_cidr: ingress source for port 8443 ('auto' by default).
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    result = await CreationFlowService(ledger=ResourceLedger()).with_new_instance(
        request_ref,
        public_access_cidr,
        confirm,
        plan_id,
    )
    result["visual"] = visual.render_creation_flow(result)
    return result


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def create_supabase_link_exist_instance(
    request_ref: str,
    public_access_cidr: str = "auto",
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Link an existing PostgreSQL instance and create a Supabase application.

    Scenario: user reuses an existing instance instead of creating one. The
    application security group is prepared and injected automatically while
    the instance's own groups stay untouched. The request file must not carry
    security_group_id (rejected with a removal hint); after the prepared
    identifiers are backfilled, everything is submitted in one go — all
    parameters and secrets live in the local request file. The response
    includes a workflow id and a visual chart.

    Args:
        request_ref: reference to the local request file with parameters.
        public_access_cidr: ingress source for port 8443 ('auto' by default).
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    result = await CreationFlowService(ledger=ResourceLedger()).link_exist_instance(
        request_ref,
        public_access_cidr,
        confirm,
        plan_id,
    )
    result["visual"] = visual.render_creation_flow(result)
    return result
