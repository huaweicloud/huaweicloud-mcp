# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Security-group tools: listing, inspection, creation and rule management."""

from huaweicloud_mcp_core.security import ToolRisk, guard

from mcp_huaweicloud_rds_supabase_mgr.server import mcp
from mcp_huaweicloud_rds_supabase_mgr.service.ledger import ResourceLedger
from mcp_huaweicloud_rds_supabase_mgr.service.network import Network

# Module-level service keeps the original registration-time singleton semantics.
_service = Network(ledger=ResourceLedger())


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def list_supabase_security_groups(limit: int = 10, marker: str | None = None) -> dict:
    """List security groups usable for RDS Supabase applications.

    Scenario: user needs to find and pick an existing group before creating
    an application or rebinding groups. Returns one page at a time; walk the
    pages sequentially. Rule details are authoritative per single group query.

    Args:
        limit: groups per page.
        marker: pagination marker from a previous call.

    Returns:
        Paginated security-group list.
    """
    return await _service.list_groups(limit, marker)


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def show_supabase_security_group(group_id: str) -> dict:
    """Show the full rule set of one security group.

    Scenario: user verifies the ingress surface before wiring an RDS Supabase
    application, or compares the impact before/after adding or removing rules.

    Args:
        group_id: security group to inspect.

    Returns:
        Complete rules (direction, protocol, port and source).
    """
    return await _service.show_group(group_id)


@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def create_supabase_security_group(
    name: str,
    description: str | None = None,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Create a security group dedicated to RDS Supabase applications.

    Scenario: user needs a dedicated group for a new application. The group
    is automatically tagged AUTO_CREATE and USE_FOR — only such groups can be
    deleted by this flow. Provide a purpose description for auditing.

    Args:
        name: name of the new group.
        description: purpose description for audit trails.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.create_group(name, description, confirm, plan_id)


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def add_supabase_security_group_rule(
    group_id: str,
    source_cidr: str,
    port: int = 8443,
    direction: str = "ingress",
    protocol: str = "tcp",
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Add one port-allowing rule to a security group, two-phase commit.

    Scenario: user opens a specific port for an application. Wildcard
    all-network ingress sources such as 0.0.0.0/0 are rejected. Changing rules
    of a shared group affects neighbouring instances — confirm before running.

    Args:
        group_id: target security group.
        source_cidr: allowed source CIDR; 0.0.0.0/0-style sources are rejected.
        port: port to open (default 8443).
        direction: rule direction (default ingress).
        protocol: protocol (default tcp).
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.add_rule(
        group_id, source_cidr, port, direction, protocol, confirm, plan_id
    )


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def delete_supabase_security_group_rule(
    group_id: str,
    rule_id: str,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Delete one allowing rule of a security group, two-phase commit.

    Scenario: user narrows the exposure surface, e.g. revoking a stale CIDR.
    Ownership is verified before deletion; deleting may interrupt live
    traffic — confirm before running.

    Args:
        group_id: security group owning the rule.
        rule_id: rule to delete.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.delete_rule(group_id, rule_id, confirm, plan_id)


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def delete_supabase_security_group(
    group_id: str, confirm: bool = False, plan_id: str | None = None
) -> dict:
    """Delete a whole security group, two-phase commit.

    Scenario: user removes an unused group after cleanup. Tag gate: only
    groups created by this flow (AUTO_CREATE/USE_FOR tags) with no remaining
    references can be deleted; everything else is rejected. Groups still in
    use are rejected by the backend.

    Args:
        group_id: security group to delete.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.delete_group(group_id, confirm, plan_id)
