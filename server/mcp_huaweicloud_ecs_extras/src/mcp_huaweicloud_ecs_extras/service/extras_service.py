# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""Service layer for ECS metadata and tag management."""
from __future__ import annotations
from typing import Any
from huaweicloud_mcp_core.errors import McpToolError
from huaweicloud_mcp_core.guardrails import assert_not_protected
from mcp_huaweicloud_ecs_extras.client.ecs_extras_client import EcsExtrasClient
_CONFIRM_SUFFIX = "Call again with confirm=true to proceed."

class EcsExtrasService:
    def __init__(self, client: EcsExtrasClient | None = None) -> None:
        self._client = client or EcsExtrasClient()

    async def set_server_metadata(self, *, server_id: str, key: str, value: str, confirm: bool = False) -> dict[str, Any]:
        if not server_id or not key:
            raise McpToolError("MCP_INVALID_ARGS", "server_id and key are required.")
        if not confirm:
            return {"confirmation_required": True, "preview": {"operation": "set_server_metadata", "server_id": server_id, "key": key}, "message": f"Setting metadata {key}={value} on server {server_id}. {_CONFIRM_SUFFIX}"}
        assert_not_protected({"id": server_id}, [], tool_name="set_server_metadata")
        await self._client.set_server_metadata(server_id, key, value)
        return {"server_id": server_id, "key": key, "value": value, "set": True}

    async def delete_server_metadata(self, *, server_id: str, key: str, confirm: bool = False) -> dict[str, Any]:
        if not server_id or not key:
            raise McpToolError("MCP_INVALID_ARGS", "server_id and key are required.")
        if not confirm:
            return {"confirmation_required": True, "preview": {"operation": "delete_server_metadata", "server_id": server_id, "key": key}, "message": f"Deleting metadata key {key} from server {server_id}. {_CONFIRM_SUFFIX}"}
        assert_not_protected({"id": server_id}, [], tool_name="delete_server_metadata")
        await self._client.delete_server_metadata(server_id, key)
        return {"server_id": server_id, "key": key, "deleted": True}

    async def add_server_tags(self, *, server_id: str, tags: dict[str, str], confirm: bool = False) -> dict[str, Any]:
        if not server_id or not tags:
            raise McpToolError("MCP_INVALID_ARGS", "server_id and tags are required.")
        if not confirm:
            return {"confirmation_required": True, "preview": {"operation": "add_server_tags", "server_id": server_id, "tags": tags}, "message": f"Adding {len(tags)} tag(s) to server {server_id}. {_CONFIRM_SUFFIX}"}
        assert_not_protected({"id": server_id}, [], tool_name="add_server_tags")
        await self._client.add_server_tags(server_id, tags)
        return {"server_id": server_id, "tags": tags, "added": True}

    async def remove_server_tags(self, *, server_id: str, tags: dict[str, str], confirm: bool = False) -> dict[str, Any]:
        if not server_id or not tags:
            raise McpToolError("MCP_INVALID_ARGS", "server_id and tags are required.")
        if not confirm:
            return {"confirmation_required": True, "preview": {"operation": "remove_server_tags", "server_id": server_id, "tags": tags}, "message": f"Removing {len(tags)} tag(s) from server {server_id}. {_CONFIRM_SUFFIX}"}
        assert_not_protected({"id": server_id}, [], tool_name="remove_server_tags")
        await self._client.remove_server_tags(server_id, tags)
        return {"server_id": server_id, "tags": tags, "removed": True}
