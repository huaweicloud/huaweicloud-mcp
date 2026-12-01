# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""M2 tools: catalog reads, creation orchestration, secret requests."""

from __future__ import annotations

from typing import Any

from huaweicloud_mcp_core.security import ToolRisk, guard

from mcp_huaweicloud_rds_pg.server import mcp
from mcp_huaweicloud_rds_pg.service.create_service import (
    CatalogService,
    CreationService,
)
from mcp_huaweicloud_rds_pg.service.request_refs import write_request


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def list_pg_flavors(
    version: str, availability_zone: str | None = None
) -> dict[str, Any]:
    """List PostgreSQL instance flavors (spec codes) for a version.

    Scenario: sizing a new instance or a resize - what vCPU/RAM shapes exist.

    Args:
        version: PostgreSQL engine version (from list_pg_datastores).
        availability_zone: optional AZ filter.

    Returns:
        Paginated flavor summaries (spec_code, vcpus, ram, az).
    """
    return await CatalogService().list_flavors(
        version=version, availability_zone=availability_zone
    )


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def list_pg_datastores() -> dict[str, Any]:
    """List supported PostgreSQL engine versions (newest first).

    Scenario: picking the engine version when creating an instance.

    Returns:
        Engine version list with the newest first (recommended first entry).
    """
    return await CatalogService().list_datastores()


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def list_pg_storage_types(version: str, ha_mode: str) -> dict[str, Any]:
    """List storage (disk) types available for a PG version and HA mode.

    Scenario: choosing volume type when creating an instance.

    Returns:
        Supported storage types with compute-group and version details.
    """
    return await CatalogService().list_storage_types(version=version, ha_mode=ha_mode)


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def show_pg_quotas() -> dict[str, Any]:
    """Show RDS instance/resource quotas for the account.

    Scenario: pre-check before creating instances (quota exhaustion fails at
    create time with a confusing error).

    Returns:
        Instance/resource quota summary for the account.
    """
    return await CatalogService().show_quotas()


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def plan_pg_instance_creation(
    needs_public_access: bool = False, flavor_hint: str | None = None
) -> dict[str, Any]:
    """Plan a new RDS for PostgreSQL instance: live baseline + decision checklist.

    Read-only orchestration. Returns recommended baseline (engine version,
    flavor, volume, HA), a decision checklist with confirmation levels
    (user-only billing items vs user-confirm technical items), and numbered
    apply steps. Present the checklist to the user before calling
    create_pg_instance.

    Scenario: sizing and planning a new instance before spending money.

    Args:
        needs_public_access: include the EIP binding step in the plan.
        flavor_hint: optional substring to preselect a recommended flavor.

    Returns:
        Baseline + decision checklist + numbered apply steps.
    """
    return await CreationService().plan_creation(
        needs_public_access=needs_public_access, flavor_hint=flavor_hint
    )


@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def write_pg_secret_request(password: str) -> dict[str, Any]:
    """Store a secret (instance/db password) in a local 0600 request file.

    The tool returns a request_ref path; pass it to create/reset tools
    instead of the plaintext password. The value never enters tool results,
    previews, or audit logs.

    Scenario: preparing the admin password before create/reset operations.

    Args:
        password: the secret value (kept local, never echoed back).

    Returns:
        request_ref path plus the stored field names (value never echoed).
    """
    return write_request({"password": password})


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def create_pg_instance(
    name: str,
    flavor_ref: str,
    volume_type: str,
    volume_size: int,
    admin_password_ref: str,
    version: str,
    availability_zone: str,
    options: dict[str, Any] | None = None,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict[str, Any]:
    """Create an RDS for PostgreSQL instance (two-stage, billed from creation).

    Scenario: provisioning a new instance after plan_pg_instance_creation.

    Stage 1: confirm=false preview (plan_id). Stage 2: same args + confirm=true.
    The admin password is provided via a request file from
    write_pg_secret_request, never in plaintext.

    prePaid requires an explicit period (months) - a user-only billing choice.
    The region comes from HUAWEICLOUD_REGION (service-level config).

    Args:
        name: instance name.
        flavor_ref: spec code from list_pg_flavors.
        volume_type: disk type from list_pg_storage_types.
        volume_size: disk size GB.
        admin_password_ref: request file path from write_pg_secret_request.
        version: PG engine version.
        availability_zone: AZ code(s); Ha mode requires 'primaryAz,standbyAz'
            (normal-status AZs from list_pg_flavors az_status).
        options: optional low-frequency extras (defaulted when omitted):
            vpc_id, subnet_id, security_group_id (network placement),
            ha_mode ('Ha' | 'Single', default 'Ha'),
            port (default 5432),
            replica_of_id (read-replica creation),
            charge_mode ('postPaid' | 'prePaid', default 'postPaid'),
            period (required when charge_mode='prePaid', months).
            Unknown keys are rejected.
        confirm: stage-2 flag.
        plan_id: plan from the preview call.

    Returns:
        Preview envelope (changes, warnings, plan_id) or submission result.
    """
    return await CreationService().create_instance(
        name=name,
        flavor_ref=flavor_ref,
        volume_type=volume_type,
        volume_size=volume_size,
        admin_password_ref=admin_password_ref,
        version=version,
        availability_zone=availability_zone,
        options=options,
        confirm=confirm,
        plan_id=plan_id,
    )


@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def reset_pg_admin_password(
    instance_id: str,
    password_ref: str,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict[str, Any]:
    """Reset the administrator (root) password of a PG instance (two-stage).

    Scenario: rotating a compromised or forgotten root password.

    Args:
        instance_id: exact instance id.
        password_ref: request file path from write_pg_secret_request.
        confirm: stage-2 flag.
        plan_id: plan from the preview call.

    Returns:
        Preview envelope or submission result.
    """
    return await CreationService().reset_admin_password(
        instance_id=instance_id,
        password_ref=password_ref,
        confirm=confirm,
        plan_id=plan_id,
    )
