# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""MCP tools for ECS metadata and tag management."""
from __future__ import annotations
from typing import Any
from huaweicloud_mcp_core.security import ToolRisk, guard
from mcp_huaweicloud_ecs_extras.server import mcp
from mcp_huaweicloud_ecs_extras.service.extras_service import EcsExtrasService

@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def set_server_metadata(server_id: str, key: str, value: str, confirm: bool = False) -> dict[str, Any]:
    """Set (add or update) a metadata key-value pair on a server.
    Scenario: the user wants to set server metadata, e.g. "set metadata env=prod on server srv-001".
    Args:
        server_id: The ECS server id.
        key: Metadata key to set.
        value: Metadata value.
        confirm: Must be true to actually set; false returns a preview only.
    """
    return await EcsExtrasService().set_server_metadata(server_id=server_id, key=key, value=value, confirm=confirm)

@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def delete_server_metadata(server_id: str, key: str, confirm: bool = False) -> dict[str, Any]:
    """Delete a metadata key from a server.
    Scenario: the user wants to remove server metadata, e.g. "delete metadata key env from server srv-001".
    Args:
        server_id: The ECS server id.
        key: Metadata key to delete.
        confirm: Must be true to actually delete; false returns a preview only.
    """
    return await EcsExtrasService().delete_server_metadata(server_id=server_id, key=key, confirm=confirm)

@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def add_server_tags(server_id: str, tags: dict[str, str], confirm: bool = False) -> dict[str, Any]:
    """Add tags to a server.
    Scenario: the user wants to add tags, e.g. "add tags owner=dev-team and env=test to server srv-001".
    Args:
        server_id: The ECS server id.
        tags: Key-value pairs of tags to add, e.g. {"owner": "dev-team", "env": "test"}.
        confirm: Must be true to actually add; false returns a preview only.
    """
    return await EcsExtrasService().add_server_tags(server_id=server_id, tags=tags, confirm=confirm)

@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def remove_server_tags(server_id: str, tags: dict[str, str], confirm: bool = False) -> dict[str, Any]:
    """Remove tags from a server.
    Scenario: the user wants to remove tags, e.g. "remove tag env from server srv-001".
    Args:
        server_id: The ECS server id.
        tags: Key-value pairs of tags to remove.
        confirm: Must be true to actually remove; false returns a preview only.
    """
    return await EcsExtrasService().remove_server_tags(server_id=server_id, tags=tags, confirm=confirm)
