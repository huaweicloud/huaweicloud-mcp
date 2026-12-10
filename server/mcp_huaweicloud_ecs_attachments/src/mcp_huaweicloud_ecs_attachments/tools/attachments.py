# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""MCP tools for ECS external device management (volumes/NICs/EIPs/security groups)."""
from __future__ import annotations
from typing import Any
from huaweicloud_mcp_core.security import ToolRisk, guard
from mcp_huaweicloud_ecs_attachments.server import mcp
from mcp_huaweicloud_ecs_attachments.service.attachments_service import EcsAttachmentsService

@mcp.tool()
@guard(risk=ToolRisk.READ)
async def list_volumes(server_id: str | None = None, limit: int = 20) -> dict[str, Any]:
    """List data volumes, optionally filtered to one server's disks.
    Scenario: the user wants to browse available disks or check disks on a server.
    Args:
        server_id: Optional server id to filter volumes by.
        limit: Max volumes to return, clamped to 1-100 (default 20). Use the
            returned "total" to know how many matched.
    Returns:
        Envelope with total, count, items (id, name, status, size,
        volume_type, availability_zone, attachments, created_at).
    """
    return await EcsAttachmentsService().list_volumes(server_id=server_id, limit=limit)

@mcp.tool()
@guard(risk=ToolRisk.READ)
async def list_security_groups(limit: int = 20) -> dict[str, Any]:
    """List security groups available in the region.
    Scenario: the user wants to browse security groups before attaching one.
    Args:
        limit: Max security groups to return, clamped to 1-100 (default 20).
    Returns:
        Envelope with total, count, items (id, name, description, vpc_id).
    """
    return await EcsAttachmentsService().list_security_groups(limit=limit)

@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def attach_volume(server_id: str, volume_id: str, device: str | None = None, confirm: bool = False) -> dict[str, Any]:
    """Attach (mount) a data volume to a server -- adds a disk, NOT a NIC.
    Scenario: the user wants to add a disk to a server, e.g. "attach volume vol-001 to server srv-001".
    Use attach_nic (not this tool) when the user wants to add a network interface.
    Args:
        server_id: The ECS server id to attach the volume to.
        volume_id: The volume id to attach.
        device: Optional mount point, e.g. "/dev/sdb".
        confirm: Must be true to actually attach; false returns a preview only.
    """
    return await EcsAttachmentsService().attach_volume(server_id=server_id, volume_id=volume_id, device=device, confirm=confirm)

@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def detach_volume(server_id: str, volume_id: str, confirm: bool = False) -> dict[str, Any]:
    """Detach (unmount) a data volume from a server -- removes a disk, NOT a NIC.
    Scenario: the user wants to remove a disk from a server, e.g. "detach volume vol-001 from server srv-001".
    Use detach_nic (not this tool) when the user wants to remove a network interface.
    Args:
        server_id: The ECS server id to detach the volume from.
        volume_id: The volume id to detach.
        confirm: Must be true to actually detach; false returns a preview only.
    """
    return await EcsAttachmentsService().detach_volume(server_id=server_id, volume_id=volume_id, confirm=confirm)

@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def resize_volume(volume_id: str, new_size_gb: int, confirm: bool = False) -> dict[str, Any]:
    """Expand (resize) a data volume capacity -- changes disk size, NOT server CPU/RAM.
    Scenario: the user wants to expand a disk, e.g. "expand volume vol-001 to 100GB".
    This changes disk capacity, NOT server compute specs. Use resize_server on the
    operations MCP (not this tool) when the user wants to change CPU/RAM.
    Args:
        volume_id: The volume id to expand.
        new_size_gb: New size in GB (must be larger than current size).
        confirm: Must be true to actually expand; false returns a preview only.
    """
    return await EcsAttachmentsService().resize_volume(volume_id=volume_id, new_size_gb=new_size_gb, confirm=confirm)

@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def attach_nic(server_id: str, subnet_id: str, confirm: bool = False) -> dict[str, Any]:
    """Attach (add) a network interface (NIC) to a server -- adds a network card, NOT a disk.
    Scenario: the user wants to add a network interface, e.g. "attach NIC to server srv-001 on subnet sub-001".
    Use attach_volume (not this tool) when the user wants to add a disk.
    Args:
        server_id: The ECS server id to attach the NIC to.
        subnet_id: The subnet id for the new NIC.
        confirm: Must be true to actually attach; false returns a preview only.
    """
    return await EcsAttachmentsService().attach_nic(server_id=server_id, subnet_id=subnet_id, confirm=confirm)

@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def detach_nic(server_id: str, port_id: str, confirm: bool = False) -> dict[str, Any]:
    """Detach (remove) a network interface (NIC) from a server -- removes a network card, NOT a disk.
    Scenario: the user wants to remove a network interface, e.g. "detach NIC from server srv-001".
    Use detach_volume (not this tool) when the user wants to remove a disk.
    Args:
        server_id: The ECS server id to detach the NIC from.
        port_id: The port id of the NIC to detach.
        confirm: Must be true to actually detach; false returns a preview only.
    """
    return await EcsAttachmentsService().detach_nic(server_id=server_id, port_id=port_id, confirm=confirm)

@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def associate_eip(server_id: str, publicip_id: str, confirm: bool = False) -> dict[str, Any]:
    """Assign (associate) a public IP (EIP) to a server -- adds internet access, NOT a disk.
    Scenario: the user wants to give a server a public IP, e.g. "assign public IP to server srv-001".
    Args:
        server_id: The ECS server id to assign the EIP to.
        publicip_id: The EIP id to associate.
        confirm: Must be true to actually associate; false returns a preview only.
    """
    return await EcsAttachmentsService().associate_eip(server_id=server_id, publicip_id=publicip_id, confirm=confirm)

@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def disassociate_eip(server_id: str, publicip_id: str, confirm: bool = False) -> dict[str, Any]:
    """Remove (disassociate) a public IP (EIP) from a server -- removes internet access, NOT a disk.
    Scenario: the user wants to remove a public IP, e.g. "remove public IP from server srv-001".
    Args:
        server_id: The ECS server id to remove the EIP from.
        publicip_id: The EIP id to disassociate.
        confirm: Must be true to actually disassociate; false returns a preview only.
    """
    return await EcsAttachmentsService().disassociate_eip(server_id=server_id, publicip_id=publicip_id, confirm=confirm)

@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def change_security_groups(server_id: str, security_group_ids: list[str], confirm: bool = False) -> dict[str, Any]:
    """Change (update) the security groups associated with a server.
    Scenario: the user wants to update firewall rules, e.g. "change security groups for server srv-001".
    Args:
        server_id: The ECS server id to change security groups for.
        security_group_ids: List of security group ids to associate.
        confirm: Must be true to actually change; false returns a preview only.
    """
    return await EcsAttachmentsService().change_security_groups(server_id=server_id, security_group_ids=security_group_ids, confirm=confirm)

