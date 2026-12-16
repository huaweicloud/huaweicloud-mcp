# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""Service layer for ECS external device management. Confirm protocol + guardrails."""
from __future__ import annotations
from typing import Any
from huaweicloud_mcp_core.errors import McpToolError
from huaweicloud_mcp_core.guardrails import assert_not_protected
from huaweicloud_mcp_core.output import clamp_limit, page_result
from mcp_huaweicloud_ecs_attachments.client.ecs_attachments_client import EcsAttachmentsClient

_CONFIRM_SUFFIX = "Call again with confirm=true to proceed."

_VOLUME_FIELDS = (
    "id",
    "name",
    "status",
    "size",
    "volume_type",
    "availability_zone",
    "attachments",
    "created_at",
    "multiattach",
    "bootable",
)

_SG_FIELDS = ("id", "name", "description", "vpc_id", "enterprise_project_id")


def _pick(source: dict[str, Any], fields: tuple[str, ...]) -> dict[str, Any]:
    return {key: source[key] for key in fields if source.get(key) is not None}


class EcsAttachmentsService:
    def __init__(self, client: EcsAttachmentsClient | None = None) -> None:
        self._client = client or EcsAttachmentsClient()

    async def list_volumes(
        self, server_id: str | None = None, limit: int = 20
    ) -> dict[str, Any]:
        volumes, total = await self._client.list_volumes(server_id=server_id)
        items = [_pick(volume, _VOLUME_FIELDS) for volume in volumes]
        limit = clamp_limit(limit)
        return page_result(items[:limit], total=total)

    async def list_security_groups(self, limit: int = 20) -> dict[str, Any]:
        groups = await self._client.list_security_groups()
        items = [_pick(group, _SG_FIELDS) for group in groups]
        limit = clamp_limit(limit)
        return page_result(items[:limit], total=len(items))

    async def attach_volume(self, server_id: str, volume_id: str, device: str | None = None, confirm: bool = False) -> dict[str, Any]:
        if not server_id or not volume_id:
            raise McpToolError("MCP_INVALID_ARGS", "server_id and volume_id are required.")
        if not confirm:
            return {"confirmation_required": True, "preview": {"operation": "attach_volume", "server_id": server_id, "volume_id": volume_id, "device": device}, "message": f"Attaching volume {volume_id} to server {server_id}. {_CONFIRM_SUFFIX}"}
        assert_not_protected({"id": server_id}, [], tool_name="attach_volume")
        result = await self._client.attach_volume(server_id, volume_id, device)
        return {"server_id": server_id, "volume_id": volume_id, "attached": True, "detail": result}

    async def detach_volume(self, server_id: str, volume_id: str, confirm: bool = False) -> dict[str, Any]:
        if not server_id or not volume_id:
            raise McpToolError("MCP_INVALID_ARGS", "server_id and volume_id are required.")
        if not confirm:
            return {"confirmation_required": True, "preview": {"operation": "detach_volume", "server_id": server_id, "volume_id": volume_id}, "message": f"Detaching volume {volume_id} from server {server_id}. {_CONFIRM_SUFFIX}"}
        assert_not_protected({"id": server_id}, [], tool_name="detach_volume")
        await self._client.detach_volume(server_id, volume_id)
        return {"server_id": server_id, "volume_id": volume_id, "detached": True}

    async def resize_volume(self, volume_id: str, new_size_gb: int, confirm: bool = False) -> dict[str, Any]:
        if not volume_id or not new_size_gb:
            raise McpToolError("MCP_INVALID_ARGS", "volume_id and new_size_gb are required.")
        if not confirm:
            return {"confirmation_required": True, "preview": {"operation": "resize_volume", "volume_id": volume_id, "new_size_gb": new_size_gb}, "message": f"Expanding volume {volume_id} to {new_size_gb}GB. {_CONFIRM_SUFFIX}"}
        assert_not_protected({"id": volume_id}, [], tool_name="resize_volume")
        await self._client.resize_volume(volume_id, new_size_gb)
        return {"volume_id": volume_id, "new_size_gb": new_size_gb, "resized": True}

    async def attach_nic(self, server_id: str, subnet_id: str, confirm: bool = False) -> dict[str, Any]:
        if not server_id or not subnet_id:
            raise McpToolError("MCP_INVALID_ARGS", "server_id and subnet_id are required.")
        if not confirm:
            return {"confirmation_required": True, "preview": {"operation": "attach_nic", "server_id": server_id, "subnet_id": subnet_id}, "message": f"Attaching NIC on subnet {subnet_id} to server {server_id}. {_CONFIRM_SUFFIX}"}
        assert_not_protected({"id": server_id}, [], tool_name="attach_nic")
        result = await self._client.attach_nic(server_id, subnet_id)
        return {"server_id": server_id, "subnet_id": subnet_id, "attached": True, "detail": result}

    async def detach_nic(self, server_id: str, port_id: str, confirm: bool = False) -> dict[str, Any]:
        if not server_id or not port_id:
            raise McpToolError("MCP_INVALID_ARGS", "server_id and port_id are required.")
        if not confirm:
            return {"confirmation_required": True, "preview": {"operation": "detach_nic", "server_id": server_id, "port_id": port_id}, "message": f"Detaching NIC port {port_id} from server {server_id}. {_CONFIRM_SUFFIX}"}
        assert_not_protected({"id": server_id}, [], tool_name="detach_nic")
        await self._client.detach_nic(server_id, port_id)
        return {"server_id": server_id, "port_id": port_id, "detached": True}

    async def associate_eip(self, server_id: str, publicip_id: str, confirm: bool = False) -> dict[str, Any]:
        if not server_id or not publicip_id:
            raise McpToolError("MCP_INVALID_ARGS", "server_id and publicip_id are required.")
        if not confirm:
            return {"confirmation_required": True, "preview": {"operation": "associate_eip", "server_id": server_id, "publicip_id": publicip_id}, "message": f"Assigning public IP {publicip_id} to server {server_id}. {_CONFIRM_SUFFIX}"}
        assert_not_protected({"id": server_id}, [], tool_name="associate_eip")
        await self._client.associate_eip(server_id, publicip_id)
        return {"server_id": server_id, "publicip_id": publicip_id, "associated": True}

    async def disassociate_eip(self, server_id: str, publicip_id: str, confirm: bool = False) -> dict[str, Any]:
        if not server_id or not publicip_id:
            raise McpToolError("MCP_INVALID_ARGS", "server_id and publicip_id are required.")
        if not confirm:
            return {"confirmation_required": True, "preview": {"operation": "disassociate_eip", "server_id": server_id, "publicip_id": publicip_id}, "message": f"Removing public IP {publicip_id} from server {server_id}. {_CONFIRM_SUFFIX}"}
        assert_not_protected({"id": server_id}, [], tool_name="disassociate_eip")
        await self._client.disassociate_eip(server_id, publicip_id)
        return {"server_id": server_id, "publicip_id": publicip_id, "disassociated": True}

    async def change_security_groups(self, server_id: str, security_group_ids: list[str], confirm: bool = False) -> dict[str, Any]:
        if not server_id or not security_group_ids:
            raise McpToolError("MCP_INVALID_ARGS", "server_id and security_group_ids are required.")
        if not confirm:
            return {"confirmation_required": True, "preview": {"operation": "change_security_groups", "server_id": server_id, "security_group_ids": security_group_ids}, "message": f"Changing security groups for server {server_id}. {_CONFIRM_SUFFIX}"}
        assert_not_protected({"id": server_id}, [], tool_name="change_security_groups")
        await self._client.change_security_groups(server_id, security_group_ids)
        return {"server_id": server_id, "security_group_ids": security_group_ids, "changed": True}

