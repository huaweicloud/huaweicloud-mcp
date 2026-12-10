# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""MCP tools for ECS runtime operations (start/stop/reboot/resize/changeOS/resetPassword)."""

from __future__ import annotations

from typing import Any

from huaweicloud_mcp_core.security import ToolRisk, guard

from mcp_huaweicloud_ecs_operations.server import mcp
from mcp_huaweicloud_ecs_operations.service.operations_service import EcsOperationsService


@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def start_server(
    server_ids: list[str], confirm: bool = False,
) -> dict[str, Any]:
    """Start (power on) one or more ECS servers.

    Scenario: the user wants to boot up stopped servers, e.g. "start server srv-001".
    This changes server power state, NOT server attributes. Use resize_server (not this
    tool) when the user wants to change CPU/RAM specs.

    Args:
        server_ids: Ids of the servers to start.
        confirm: Must be true to actually start; false returns a preview only.

    Returns:
        Preview with confirmation_required=true when confirm=false; otherwise
        {job_id, server_ids, hints}.
    """
    return await EcsOperationsService().start_server(server_ids=server_ids, confirm=confirm)


@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def stop_server(
    server_ids: list[str], type: str = "SOFT", confirm: bool = False,
) -> dict[str, Any]:
    """Stop (shut down) one or more ECS servers.

    Scenario: the user wants to shut down running servers, e.g. "stop server srv-001".
    This changes server power state, NOT server attributes. Use detach_volume (not this
    tool) when the user wants to detach a disk.

    Args:
        server_ids: Ids of the servers to stop.
        type: Shutdown type, "SOFT" (graceful) or "HARD" (force).
        confirm: Must be true to actually stop; false returns a preview only.

    Returns:
        Preview with confirmation_required=true when confirm=false; otherwise
        {job_id, server_ids, hints}.
    """
    return await EcsOperationsService().stop_server(
        server_ids=server_ids, type=type, confirm=confirm,
    )


@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def reboot_server(
    server_ids: list[str], type: str = "SOFT", confirm: bool = False,
) -> dict[str, Any]:
    """Reboot one or more ECS servers.

    Scenario: the user wants to restart running servers, e.g. "reboot server srv-001".
    This changes server power state, NOT server attributes. Use change_os (not this tool)
    when the user wants to reinstall the operating system.

    Args:
        server_ids: Ids of the servers to reboot.
        type: Reboot type, "SOFT" (graceful) or "HARD" (force).
        confirm: Must be true to actually reboot; false returns a preview only.

    Returns:
        Preview with confirmation_required=true when confirm=false; otherwise
        {job_id, server_ids, hints}.
    """
    return await EcsOperationsService().reboot_server(
        server_ids=server_ids, type=type, confirm=confirm,
    )


@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def resize_server(
    server_id: str, flavor_ref: str, confirm: bool = False,
) -> dict[str, Any]:
    """Resize (change) a server flavor (CPU/RAM) -- changes compute specs, NOT disk size.

    Scenario: the user wants to upgrade or downgrade server CPU/RAM, e.g. "resize
    server srv-001 to c7.large.4". This changes compute specs, NOT disk size. Use
    resize_volume on the attachments MCP (not this tool) when the user wants to expand
    a data disk. Server must be stopped before resizing.

    Args:
        server_id: The ECS server id to resize.
        flavor_ref: Target flavor id, e.g. "c7.large.4".
        confirm: Must be true to actually resize; false returns a preview only.

    Returns:
        Preview with confirmation_required=true when confirm=false; otherwise
        {job_id, server_id, flavor_ref, hints}.
    """
    return await EcsOperationsService().resize_server(
        server_id=server_id, flavor_ref=flavor_ref, confirm=confirm,
    )


@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def change_os(
    server_id: str, image_ref: str, key_name: str | None = None,
    admin_pass: str | None = None, confirm: bool = False,
) -> dict[str, Any]:
    """Reinstall the operating system on a server -- ERASES system disk data.

    Scenario: the user wants to reinstall the OS, e.g. "reinstall OS on server srv-001
    to Ubuntu 22.04". This will ERASE all data on the system disk. Use resize_server
    (not this tool) when the user only wants to change CPU/RAM specs.

    Args:
        server_id: The ECS server id to reinstall OS on.
        image_ref: Target image id for the new OS.
        key_name: SSH key pair name for the new OS (provide this or admin_pass).
        admin_pass: Login password for the new OS (provide this or key_name).
        confirm: Must be true to actually reinstall; false returns a preview only.

    Returns:
        Preview with confirmation_required=true when confirm=false; otherwise
        {job_id, server_id, image_ref, hints}.
    """
    return await EcsOperationsService().change_os(
        server_id=server_id, image_ref=image_ref, key_name=key_name,
        admin_pass=admin_pass, confirm=confirm,
    )


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def reset_password(
    server_ids: list[str], new_password: str, confirm: bool = False,
) -> dict[str, Any]:
    """Reset the login password of one or more ECS servers.

    Scenario: the user wants to reset the server password, e.g. "reset password of
    server srv-001". Servers must be stopped before resetting password. This is a
    DANGEROUS operation -- it changes login credentials.

    Args:
        server_ids: Ids of the servers to reset password for.
        new_password: The new login password.
        confirm: Must be true to actually reset; false returns a preview only.

    Returns:
        Preview with confirmation_required=true when confirm=false; otherwise
        {server_ids, reset, hints}.
    """
    return await EcsOperationsService().reset_password(
        server_ids=server_ids, new_password=new_password, confirm=confirm,
    )

