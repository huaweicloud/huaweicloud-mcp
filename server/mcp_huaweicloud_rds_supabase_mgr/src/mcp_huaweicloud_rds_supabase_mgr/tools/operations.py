# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Operational tools: applications, keys, jobs, lifecycle, auth and catalog."""

from huaweicloud_mcp_core.security import ToolRisk, guard

from mcp_huaweicloud_rds_supabase_mgr import visual
from mcp_huaweicloud_rds_supabase_mgr.server import mcp
from mcp_huaweicloud_rds_supabase_mgr.service.instance_catalog import (
    BasicOptionsDiscovery,
    InstanceCatalog,
    NetworkDiscovery,
)
from mcp_huaweicloud_rds_supabase_mgr.service.instance_lifecycle import (
    lifecycle as managed_instance_lifecycle,
)
from mcp_huaweicloud_rds_supabase_mgr.service.instance_lifecycle import (
    show as show_managed_instance,
)
from mcp_huaweicloud_rds_supabase_mgr.service.ledger import ResourceLedger
from mcp_huaweicloud_rds_supabase_mgr.service.operations import Operations
from mcp_huaweicloud_rds_supabase_mgr.service.security_group_set import (
    change as change_security_group,
)

# Module-level singletons keep the original registration-time semantics; the
# Operations service holds the plan store, so per-call instantiation would
# lose two-phase plan state across tool calls.
_service = Operations(ledger=ResourceLedger())
_catalog = InstanceCatalog()


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def list_supabase_applications(
    limit: int = 10,
    offset: int = 0,
    name: str | None = None,
    application_id: str | None = None,
    sort_key: str = "created_time",
    sort_dir: str = "desc",
) -> dict:
    """List all RDS Supabase applications in the current project.

    Scenario: user browses applications with pagination and filtering (name
    substring, ID exact). Records are masked and contain only this project's
    Supabase applications; verify the application identity before choosing a
    target.

    Args:
        limit: records per page.
        offset: pagination offset.
        name: case-insensitive name substring filter.
        application_id: exact application ID filter.
        sort_key: sort field (default created_time).
        sort_dir: sort direction (default desc).

    Returns:
        Paginated application list.
    """
    return await _service.read(
        "applications",
        limit=limit,
        offset=offset,
        name=name,
        application_id=application_id,
        sort_key=sort_key,
        sort_dir=sort_dir,
    )


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def show_supabase_application(application_id: str) -> dict:
    """Show one RDS Supabase application in detail.

    Scenario: user inspects status, SSL and public/private addresses. The
    query is exact by the in32 application ID. Status fields are not proof of
    completion — business results must be verified by reading the resource
    back.

    Args:
        application_id: in32 application ID to query.

    Returns:
        Application details (status, SSL, addresses).
    """
    return await _service.read("application", application_id)


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def list_supabase_api_keys(
    application_id: str,
    limit: int = 10,
    offset: int = 0,
    status: str | None = None,
    key_type: str | None = None,
    sort_key: str = "created_time",
    sort_dir: str = "desc",
    key_id: str | None = None,
) -> dict:
    """List the metadata of an application's API keys.

    Scenario: user inspects key types, status and timestamps with filtering
    and sorting. Only metadata records containing ids are returned — the key
    plaintext is never returned; obtaining the key value requires the
    controlled delivery of deliver_supabase_api_key.

    Args:
        application_id: in32 application ID owning the keys.
        limit: records per page.
        offset: pagination offset.
        status: status filter.
        key_type: key type filter.
        sort_key: sort field (default created_time).
        sort_dir: sort direction (default desc).
        key_id: exact key ID filter.

    Returns:
        Paginated API key metadata list.
    """
    return await _service.read(
        "keys",
        application_id,
        limit,
        offset,
        status=status,
        key_type=key_type,
        sort_key=sort_key,
        sort_dir=sort_dir,
        key_id=key_id,
    )


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def show_supabase_auth_config(application_id: str) -> dict:
    """Show an application's Auth configuration.

    Scenario: user reviews sign-up switches, redirect URLs, email and GitHub
    identity sources and email templates. Sensitive credentials are never
    returned at any level; the result doubles as the preview and baseline for
    Auth changes.

    Args:
        application_id: in32 application ID to query.

    Returns:
        Auth configuration without secrets.
    """
    return await _service.read("auth", application_id)


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def show_operation_job_status(job_id: str) -> dict:
    """Show the current status of one submitted operation job.

    Scenario: user tracks a change (creation, deletion, SSL, EIP and other
    mutations). Only the raw job status is returned; a successful job does not
    prove the business outcome — read the resource back to verify.

    Args:
        job_id: job identifier returned by the submitting call.

    Returns:
        Raw job status record.
    """
    return await _service.job(job_id)


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def wait_operation_job_complete(
    job_id: str,
    max_attempts: int = 3,
    interval_seconds: int = 2,
) -> dict:
    """Poll one operation job until it reaches a terminal state.

    Scenario: user waits for a job to finish within a bounded timeout.
    Observe-only: never submits, replays or cancels; a timeout without a
    terminal state does not mean failure — poll again as needed.

    Args:
        job_id: job identifier to wait for.
        max_attempts: maximum polling attempts (1-600).
        interval_seconds: seconds between attempts (1-300); the total wait
            (attempts × interval) is capped at 3600 seconds. Keep one call
            shorter than the host MCP request timeout (for example
            interval_seconds=5 with max_attempts=6 is about 30 seconds) and
            call again as needed; for creation jobs, poll with
            show_supabase_creation_progress instead of a long single wait.

    Returns:
        Final or latest job status.
    """
    return await _service.wait_job(job_id, max_attempts, interval_seconds)


@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def change_supabase_ssl(
    application_id: str,
    enable_ssl: bool,
    cert_id: str | None = None,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Toggle SSL on an RDS Supabase application, two-phase commit.

    Scenario: user enables or disables HTTPS. Enabling requires a certificate
    ID; disabling must not carry one. Server-side write support must be
    explicitly enabled. Asynchronous — after acceptance, track the job_id to
    its terminal state.

    Args:
        application_id: in32 application ID to change.
        enable_ssl: true enables SSL, false disables it.
        cert_id: certificate ID (required when enabling).
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.mutate(
        application_id, "ssl", {"enable_ssl": enable_ssl, "cert_id": cert_id}, confirm, plan_id
    )


@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def change_supabase_eip(
    application_id: str,
    is_bind: bool,
    public_ip_id: str | None = None,
    public_ip_address: str | None = None,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Change an application's EIP binding, two-phase commit.

    Scenario: user attaches or detaches the public entry. Binding requires
    both the EIP ID and the IPv4 address; detaching carries neither. The
    change immediately affects the public exposure surface. Asynchronous —
    after acceptance, track the job_id to its terminal state.

    Args:
        application_id: in32 application ID to change.
        is_bind: true binds, false unbinds.
        public_ip_id: EIP resource UUID (required when binding).
        public_ip_address: EIP IPv4 address (required when binding).
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.mutate(
        application_id,
        "eip",
        {"is_bind": is_bind, "public_ip_id": public_ip_id, "public_ip_address": public_ip_address},
        confirm,
        plan_id,
    )


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def delete_supabase_application(
    application_id: str,
    delete_managed_instance: bool | None = None,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Delete an RDS Supabase application, two-phase commit.

    Scenario: user tears down an application. delete_managed_instance is
    mandatory and has no default: false deletes only the application and the
    managed instance keeps billing; true deletes both and the instance
    deletion is irreversible. Two jobs are accepted and each must be tracked
    separately by its job_id.

    Args:
        application_id: in32 application ID to delete.
        delete_managed_instance: also delete the managed instance (required,
            no default — false keeps the instance and its billing).
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.delete_application(
        application_id, delete_managed_instance, confirm, plan_id
    )


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def delete_supabase_managed_instance(
    application_id: str,
    instance_id: str,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Delete an application's managed instance, two-phase commit.

    Scenario: user removes the managed PostgreSQL instance. The instance must
    be the application's own managed_instance with no other application
    referencing it, verified by four layers of checks. Deletion is
    irreversible and destroys all data. Asynchronous — track the job_id to its
    terminal state.

    Args:
        application_id: owning in32 application ID.
        instance_id: managed instance to delete.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.delete_managed_instance(application_id, instance_id, confirm, plan_id)


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def start_supabase_application(
    application_id: str,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Start a stopped RDS Supabase application, two-phase commit.

    Scenario: user brings a stopped application back. Only stopped
    applications can start, and the managed instance is not started
    automatically. Asynchronous — track the job_id to its terminal state.

    Args:
        application_id: in32 application ID to start.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.lifecycle(application_id, "start", confirm, plan_id)


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def stop_supabase_application(
    application_id: str,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Stop a running RDS Supabase application, two-phase commit.

    Scenario: user suspends an application. Only running applications can
    stop; the managed instance is not stopped and keeps billing.
    Asynchronous — track the job_id to its terminal state.

    Args:
        application_id: in32 application ID to stop.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.lifecycle(application_id, "stop", confirm, plan_id)


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def restart_supabase_application(
    application_id: str,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Restart a running RDS Supabase application, two-phase commit.

    Scenario: user recycles an application. Only running applications can
    restart; a stopped one must be started first. The service is briefly
    unavailable during the restart. Asynchronous — track the job_id to its
    terminal state.

    Args:
        application_id: in32 application ID to restart.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.lifecycle(application_id, "restart", confirm, plan_id)


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def show_supabase_managed_instance(application_id: str) -> dict:
    """Show the managed instance bound to an application.

    Scenario: user inspects status, flavor, disk, availability zones and
    actions in progress. The target is always resolved from the application's
    managed_instance field — a bare instance_id is not accepted and
    standalone instances do not apply.

    Args:
        application_id: in32 application ID owning the managed instance.

    Returns:
        Managed instance details plus a visual table.
    """
    result = await show_managed_instance(_service, application_id)
    row = result["instance"]
    result["visual"] = visual.block(
        "托管实例详情",
        visual.table(
            ["实例 ID", "名称", "引擎", "状态", "规格", "磁盘", "可用区", "进行中动作"],
            [
                [
                    row.get("id"),
                    row.get("name"),
                    (row.get("engine_name") or "-") + " " + (row.get("engine_version") or ""),
                    result["status_note"],
                    row.get("spec_code"),
                    (row.get("volume_type") or "-")
                    + (
                        " " + str(row["volume_size"]) + "GB"
                        if row.get("volume_size") is not None
                        else ""
                    ),
                    ",".join(row.get("availability_zone_ids") or []) or "-",
                    ",".join(str(item) for item in (row.get("current_actions") or [])) or "-",
                ]
            ],
        ),
    )
    return result


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def stop_supabase_managed_instance(
    application_id: str,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Stop an application's managed instance, two-phase commit.

    Scenario: user suspends the database. The target is resolved from the
    application's managed_instance — a bare instance_id is not accepted. Only
    a running instance can stop; while the VM stops billing, the EIP, storage
    and backups keep billing. Asynchronous — track the job_id to its terminal
    state.

    Args:
        application_id: owning in32 application ID.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await managed_instance_lifecycle(_service, application_id, "stop", confirm, plan_id)


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def start_supabase_managed_instance(
    application_id: str,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Start an application's managed instance, two-phase commit.

    Scenario: user brings the database back. The target is resolved from
    the application's managed_instance — a bare instance_id is not accepted.
    Only a stopped, unfrozen instance can start. Asynchronous — track the
    job_id to its terminal state.

    Args:
        application_id: owning in32 application ID.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await managed_instance_lifecycle(_service, application_id, "start", confirm, plan_id)


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def restart_supabase_managed_instance(
    application_id: str,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Restart an application's managed instance, two-phase commit.

    Scenario: user recycles the database. The target is resolved from the
    application's managed_instance — a bare instance_id is not accepted. Only
    a running, unfrozen instance can restart; the instance is unavailable
    during the restart. Asynchronous — track the job_id to its terminal state.

    Args:
        application_id: owning in32 application ID.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await managed_instance_lifecycle(_service, application_id, "restart", confirm, plan_id)


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def change_supabase_security_group(
    target: str,
    security_group_ids: list[str],
    application_id: str | None = None,
    instance_id: str | None = None,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Change security-group bindings, two-phase commit.

    Scenario: user rebinds groups. Three mutually exclusive targets: the
    application itself, the managed instance (resolved from the application's
    managed_instance) and an instance about to be linked. Multiple groups are
    full replacement — any existing group not listed is detached. Acceptance
    returns a workflowId that must be tracked to its terminal state.

    Args:
        target: one of the three binding targets (application /
            managed_instance / linking instance).
        security_group_ids: full list of groups to bind.
        application_id: in32 application ID (for application/instance targets).
        instance_id: instance ID (for the linking-instance target).
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await change_security_group(
        _service, target, security_group_ids, application_id, instance_id, confirm, plan_id
    )


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def reset_supabase_api_key(
    application_id: str,
    key_id: str,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Reset an API key, two-phase commit.

    Scenario: user rotates a key. Asynchronous — track the job_id after
    acceptance. The old key fails over progressively and existing clients may
    lose connectivity; the new key value is never returned by this tool and
    requires a separate controlled delivery.

    Args:
        application_id: in32 application ID owning the key.
        key_id: key to reset.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.mutate(application_id, "reset_key", {"key_id": key_id}, confirm, plan_id)


@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def update_supabase_auth_flags(
    application_id: str,
    enable_account_sign_up: bool | None = None,
    enable_anonymous_users: bool | None = None,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Update an application's Auth sign-up switches, two-phase commit.

    Scenario: user toggles account sign-up or anonymous access. Only the
    switches explicitly passed are modified; omitted ones stay unchanged.
    The anonymous-access switch affects the public exposure surface — review
    carefully before changing.

    Args:
        application_id: in32 application ID to change.
        enable_account_sign_up: enable or disable account sign-up.
        enable_anonymous_users: enable or disable anonymous access.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    body = {
        k: v
        for k, v in {
            "enable_account_sign_up": enable_account_sign_up,
            "enable_anonymous_users": enable_anonymous_users,
        }.items()
        if v is not None
    }
    return await _service.mutate(application_id, "auth_flags", body, confirm, plan_id)


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def change_supabase_application_password(
    application_id: str,
    request_ref: str,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Change an application's login password, two-phase commit.

    Scenario: user rotates the dashboard (user supabase) password. Scope:
    only the application login password — the managed instance root password
    is out of scope. The new password is supplied through a local request
    file; the old password stops working immediately after the change.

    Args:
        application_id: in32 application ID to change.
        request_ref: reference to the local request file with the new password.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.mutate_reference(
        application_id, "password", request_ref, confirm, plan_id
    )


@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def update_supabase_auth_config(
    application_id: str,
    request_ref: str,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Partially update an application's Auth configuration, two-phase commit.

    Scenario: user edits redirect URLs, email and GitHub identity sources or
    confirmation email templates. Sensitive fields are always supplied through
    a local request file and never via tool arguments; omitted fields stay
    unchanged.

    Args:
        application_id: in32 application ID to change.
        request_ref: reference to the local request file with the changes.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.mutate_reference(
        application_id, "auth_config", request_ref, confirm, plan_id
    )


@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def update_supabase_storage(
    application_id: str,
    request_ref: str,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Configure an application's OBS storage integration, two-phase commit.

    Scenario: user wires or rotates the storage bucket. Credentials are
    supplied through a local request file; the first enablement requires the
    full bucket and AK/SK. An accepted job is not a finished integration —
    track it and verify by reading the configuration back.

    Args:
        application_id: in32 application ID to configure.
        request_ref: reference to the local request file with credentials.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.mutate_reference(application_id, "storage", request_ref, confirm, plan_id)


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def list_supabase_flavors_with_azs(az_code: str, mode: str) -> dict:
    """List sellable Supabase application flavors for an availability zone.

    Scenario: user picks a flavor for a new application under a given
    availability zone and Single/Ha mode. Each flavor carries its supported
    availability zones, so this also serves as the AZ-selection basis. No
    default values or pricing are included.

    Args:
        az_code: availability zone to query.
        mode: deployment mode (Single/Ha).

    Returns:
        Flavors with their supported availability zones.
    """
    return await _service.creation_candidates("flavors", az_code, mode)


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def list_supabase_manageable_instances() -> dict:
    """List PostgreSQL instances that can be linked to a Supabase application.

    Scenario: user considers reusing an existing instance. Candidates only —
    a candidate being listed does not mean creation-ready; whether an
    instance can be linked must be verified item by item in the creation
    flow.

    Returns:
        Candidate instance list.
    """
    return await _service.creation_candidates("manageable")


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def show_supabase_creation_progress(
    application_id: str,
    application_job_id: str,
    instance_job_id: str | None = None,
    instance_id: str | None = None,
) -> dict:
    """Show the end-to-end progress of an application creation.

    Scenario: user watches the two-stage job (instance then application).
    Returns the stage verdict: instance creating, application creating,
    success, or failure naming the failed stage. The `scenario` field uses
    `new_instance` / `existing_instance`, which correspond to `newly_instance`
    / `existed_instance` in the creation and planning tools.

    Args:
        application_id: in32 application ID being created.
        application_job_id: application-stage job identifier.
        instance_job_id: instance-stage job identifier, when applicable.
        instance_id: instance identifier, when applicable.

    Returns:
        Stage verdict of the creation.
    """
    return await _service.creation_progress(
        application_id, application_job_id, instance_job_id, instance_id
    )


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def deliver_supabase_api_key(
    application_id: str,
    key_id: str,
    delivery_ref: str,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Deliver a selected API key to the protected local file, two-phase commit.

    Scenario: user hands the key to the operator-configured protected file.
    Red lines: the key value is written only to that local file and never
    enters the conversation, tool arguments or outputs; reading the delivery
    file with Agent tools is forbidden.

    Args:
        application_id: in32 application ID owning the key.
        key_id: key to deliver.
        delivery_ref: reference to the configured delivery target.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    return await _service.deliver_key(application_id, key_id, delivery_ref, confirm, plan_id)


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def list_db_instance_engine_versions() -> dict:
    """List PostgreSQL engine versions available for new managed instances.

    Scenario: user picks an engine version for a new instance. Only the
    version list is returned; flavors and storage types are queried
    separately. Unless a specific older version is required, the highest
    version is recommended.

    Returns:
        Available engine versions.
    """
    return await _catalog.list_engine_versions()


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def list_db_instance_flavors_with_azs(version_name: str | None = None) -> dict:
    """List PostgreSQL flavors for new managed instances.

    Scenario: user picks a flavor, optionally filtered by major version.
    Each flavor carries its availability-zone sell status, so this also
    serves as the AZ-availability source.

    Args:
        version_name: optional major-version filter.

    Returns:
        Flavors with availability-zone sell status.
    """
    return await _catalog.list_flavors(version_name)


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def list_db_instance_storage_types(version_name: str, ha_mode: str) -> dict:
    """List storage types available for new managed instances.

    Scenario: user picks a disk type, filtered by engine version and
    deployment mode (Single/Ha). Available disk types differ across versions
    and modes — fetch the version and flavor first, then decide the storage.

    Args:
        version_name: engine version to filter by.
        ha_mode: deployment mode (Single/Ha).

    Returns:
        Available storage types for the combination.
    """
    return await _catalog.list_storage_types(version_name, ha_mode)


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def discover_supabase_create_basic_options(az_code: str) -> dict:
    """Discover the basic options for creating an application in a zone.

    Scenario: user prepares creation parameters for a given availability
    zone: engine versions, Single/Ha support, sellable flavors, name/password
    and storage defaults, and the security-group policy. Only the
    application's own fields are covered; this is discovery only and creates
    nothing.

    Args:
        az_code: availability zone to discover options for.

    Returns:
        Basic creation options plus a visual chart.
    """
    result = await BasicOptionsDiscovery().discover(az_code)
    result["visual"] = visual.render_basic_options(result)
    return result


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def discover_network_for_create(
    scenario: str,
    availability_zone: str | None = None,
    instance_id: str | None = None,
    detect_access_ip: bool = False,
) -> dict:
    """Discover network placement and security-group planning for creation.

    Scenario: user plans networking before creating an application (new
    instance or linking an existing one, by scenario). Returns the rule
    configuration of the application group and the database group plus the
    follow-up execution steps; specification only — nothing is created.

    Args:
        scenario: creation scenario (new instance / link existing).
        availability_zone: target availability zone.
        instance_id: existing instance for the linking scenario.
        detect_access_ip: include the caller's source-IP detection step.

    Returns:
        Network plan with group rules and a visual chart.
    """
    network = NetworkDiscovery()
    result = await network.discover_network_for_create(
        scenario, availability_zone, instance_id, detect_access_ip
    )
    result["visual"] = visual.render_network(result)
    return result


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def discover_db_instance_for_create(
    scenario: str,
    mode: str | None = None,
    instance_id: str | None = None,
) -> dict:
    """Discover the managed-instance inputs needed to create an application.

    Scenario: user gathers instance requirements by creation scenario
    (new/link). For a new instance this returns versions, flavors, storage
    types and recommended values; for linking it returns the linkable
    candidates and their details. Read-only discovery — nothing is created or
    changed.

    Args:
        scenario: creation scenario (new instance / link existing).
        mode: deployment mode filter (Single/Ha).
        instance_id: existing instance for the linking scenario.

    Returns:
        Instance requirements plus a visual chart.
    """
    result = await _catalog.discover_db_instance_for_create(scenario, mode, instance_id)
    result["visual"] = visual.render_db_instance(result)
    return result
