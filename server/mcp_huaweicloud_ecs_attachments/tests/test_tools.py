# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""Tests for the ECS attachments tool layer."""
from __future__ import annotations
import pytest
from huaweicloud_mcp_core.security import ToolRisk, get_tool_risk
import mcp_huaweicloud_ecs_attachments.server  # noqa: F401

_TOOL_NAMES = {
    "list_volumes", "list_security_groups",
    "attach_volume", "detach_volume", "resize_volume",
    "attach_nic", "detach_nic",
    "associate_eip", "disassociate_eip",
    "change_security_groups",
}
_WRITE_TOOLS = {
    "attach_volume", "detach_volume", "resize_volume",
    "attach_nic", "detach_nic",
    "associate_eip", "disassociate_eip",
    "change_security_groups",
}

def test_tool_risk_declarations():
    for name in _WRITE_TOOLS:
        assert get_tool_risk(name) is ToolRisk.WRITE, name

async def test_tools_are_registered_on_server():
    from mcp_huaweicloud_ecs_attachments.server import mcp
    tools = await mcp.list_tools()
    tool_names = {tool.name for tool in tools}
    assert tool_names == _TOOL_NAMES

async def test_mutating_tools_expose_confirm_parameter():
    from mcp_huaweicloud_ecs_attachments.server import mcp
    tools = {tool.name: tool for tool in await mcp.list_tools()}
    for name in _WRITE_TOOLS:
        schema = tools[name].input_schema
        assert "confirm" in schema["properties"], f"{name} lacks confirm"
        assert "confirm" not in schema.get("required", [])

async def test_read_tools_no_confirm():
    from mcp_huaweicloud_ecs_attachments.server import mcp
    tools = {tool.name: tool for tool in await mcp.list_tools()}
    read_tools = _TOOL_NAMES - _WRITE_TOOLS
    for name in read_tools:
        assert "confirm" not in tools[name].input_schema["properties"], name

