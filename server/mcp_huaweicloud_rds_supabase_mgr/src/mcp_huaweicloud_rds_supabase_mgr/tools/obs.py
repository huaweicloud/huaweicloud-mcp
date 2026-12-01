# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""OBS storage tools: discovery of access options and private bucket creation."""

from huaweicloud_mcp_core.security import ToolRisk, guard

from mcp_huaweicloud_rds_supabase_mgr import visual
from mcp_huaweicloud_rds_supabase_mgr.server import mcp
from mcp_huaweicloud_rds_supabase_mgr.service.ledger import ResourceLedger
from mcp_huaweicloud_rds_supabase_mgr.service.obs import ObsService


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def discover_supabase_storage(app_name: str | None = None) -> dict:
    """Discover OBS storage access options.

    Scenario: user decides between reusing an existing bucket or creating a
    new one. Detects temporary credentials and prompts for persistent AK/SK
    when needed; includes a read test with the current credentials, and the
    new-bucket option carries the fixed private specification. The response
    includes a visual chart.

    Args:
        app_name: application name used to derive the bucket name.

    Returns:
        Storage access options with a visual chart.
    """
    result = await ObsService(ledger=ResourceLedger()).discover_storage(app_name)
    result["visual"] = visual.render_storage(result)
    return result


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def create_supabase_new_obs(
    app_name: str,
    redundancy: str = "multi_az",
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Create a private OBS bucket for a Supabase application, two-phase commit.

    Scenario: user provisions the storage component for a new application.
    Fixed specification: private type, standard storage, public access blocked
    and multi-AZ by default. The bucket name is derived from the application
    name; a name collision retries with a short uuid suffix. The response
    includes a visual chart.

    Args:
        app_name: application name the bucket name is derived from.
        redundancy: redundancy mode (default multi_az).
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    result = await ObsService(ledger=ResourceLedger()).create_bucket(
        app_name,
        redundancy,
        confirm,
        plan_id,
    )
    result["visual"] = visual.render_storage(result)
    return result
