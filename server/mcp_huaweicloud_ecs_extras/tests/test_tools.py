# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""Tests for the ECS extras tool layer."""
from __future__ import annotations
import pytest
from huaweicloud_mcp_core.security import ToolRisk, get_tool_risk
import mcp_huaweicloud_ecs_extras.server  # noqa: F401

_TOOL_NAMES = {"set_server_metadata", "delete_server_metadata", "add_server_tags", "remove_server_tags"}
_WRITE_TOOLS = _TOOL_NAMES

def test_tool_risk_declarations():
    for name in _WRITE_TOOLS:
        assert get_tool_risk(name) is ToolRisk.WRITE, name

async def test_tools_are_registered_on_server():
    from mcp_huaweicloud_ecs_extras.server import mcp
    tools = await mcp.list_tools()
    tool_names = {tool.name for tool in tools}
    assert tool_names == _TOOL_NAMES

async def test_mutating_tools_expose_confirm_parameter():
    from mcp_huaweicloud_ecs_extras.server import mcp
    tools = {tool.name: tool for tool in await mcp.list_tools()}
    for name in _WRITE_TOOLS:
        schema = tools[name].input_schema
        assert "confirm" in schema["properties"], f"{name} lacks confirm"
        assert "confirm" not in schema.get("required", [])

