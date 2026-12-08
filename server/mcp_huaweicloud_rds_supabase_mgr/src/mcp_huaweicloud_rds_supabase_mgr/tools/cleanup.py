# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Cleanup tools: residual inventory, one-click cleanup and per-item deletion."""

from huaweicloud_mcp_core.security import ToolRisk, guard

from mcp_huaweicloud_rds_supabase_mgr.server import mcp
from mcp_huaweicloud_rds_supabase_mgr.service.cleanup import CleanupService
from mcp_huaweicloud_rds_supabase_mgr.service.ledger import ResourceLedger

# Module-level service keeps the original registration-time singleton semantics.
_service = CleanupService(ledger=ResourceLedger())


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def delete_supabase_eip(
    public_ip_id: str,
    public_ip: str | None = None,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Delete an EIP (KooCLI EIP DeletePublicip), two-phase commit.

    Scenario: user cleans up the related EIP resource after a Supabase
    application is deleted — used explicitly by the business side or triggered
    by the automated flow. Before committing, the EIP is read back to verify
    its identity, with optional address cross-check. All applications are
    scanned: an EIP still referenced by a live application's public address is
    blocked; a bound EIP is rejected by the backend (unbind first). Deletion
    is irreversible and immediately stops the IP retention fee.

    Args:
        public_ip_id: UUID of the EIP resource.
        public_ip: optional IPv4 address for identity cross-check.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.delete_eip(public_ip_id, public_ip, confirm, plan_id)


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def delete_supabase_obs(
    bucket: str, confirm: bool = False, plan_id: str | None = None
) -> dict:
    """Delete an OBS bucket (KooCLI embedded obsutil rm), two-phase commit.

    Scenario: user cleans up the related OBS bucket after a Supabase
    application is deleted — used explicitly by the business side or triggered
    by the automated flow. A missing bucket returns already_absent directly.
    All applications are scanned: a bucket still referenced by a live
    application's storage_component is blocked; a non-empty bucket is blocked
    to protect shared buckets — first clean each application's data directory
    with clean_supabase_obs_ws and manually review the remaining objects
    before deleting. Deletion is irreversible.

    Args:
        bucket: bucket name to delete.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.delete_bucket(bucket, confirm, plan_id)


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def clean_supabase_obs_ws(
    bucket: str,
    application_id: str,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Clean an application's data directory inside an OBS bucket.

    Scenario: user removes the application data space (not the bucket) after
    a Supabase application is deleted — used explicitly by the business side
    or triggered by the automated flow. The deletion target is the folder
    directly under the bucket root whose name equals the application ID: its
    full content is emptied first, then the folder itself is removed (the
    bucket and every other directory stay untouched). The application ID must
    be a canonical in32 value; caller-supplied path fragments are never
    accepted as the deletion scope. IDs of live applications are blocked
    (delete the application first). A missing or empty directory returns
    already_clean.

    Args:
        bucket: bucket containing the data directory.
        application_id: in32 application ID naming the directory.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.clean_workspace(bucket, application_id, confirm, plan_id)


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def show_supabase_residuals(application_id: str) -> dict:
    """Show an application's related-resource residual inventory (scenario 8).

    Scenario: user takes an application offline and wants to know exactly
    what is left behind. Combines the resource ledger scope with a live cloud
    re-check — EIP (still present? address? flow-created? deletion advice),
    OBS bucket (present? deletion advice) and the application data directory
    (object count, high-risk ongoing-billing reminder when the bucket is
    kept), security groups (application/database groups; the database group
    cannot be deleted while the instance is kept) and the managed instance
    status. Includes the one-click cleanup option description. When the ledger
    has no records, the tool refuses to guess the scope instead of inventing
    one.

    Args:
        application_id: in32 application ID to inventory.

    Returns:
        Residual inventory per resource category with cleanup advice.
    """
    return await _service.residuals(application_id)


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def cleanup_supabase_residuals(
    application_id: str,
    cleanup_eip: bool,
    cleanup_obs_bucket: bool,
    cleanup_obs_workspace: bool,
    cleanup_security_groups: bool,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Clean up all related resources of one application with one call.

    Scenario: the one-shot path of scenario 8. The four category switches are
    all mandatory booleans (all true cleans everything on the residual list in
    one pass; false keeps that category). One confirmation, one plan. During
    execution each item is re-checked by its guard (referenced EIP blocked,
    non-empty bucket blocked, live-application directory blocked, database
    group skipped with an explanation when the instance is kept); blocked and
    failed items are reported honestly one by one without interrupting the
    other categories; successful items are written back to the resource
    ledger. For partial cleanup the single-item tools are usually the better
    fit.

    Args:
        application_id: in32 application ID to clean up.
        cleanup_eip: also release the related EIP.
        cleanup_obs_bucket: also delete the related OBS bucket.
        cleanup_obs_workspace: also clean the application data directory.
        cleanup_security_groups: also delete the related security groups.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.cleanup_all(
        application_id,
        cleanup_eip,
        cleanup_obs_bucket,
        cleanup_obs_workspace,
        cleanup_security_groups,
        confirm,
        plan_id,
    )
