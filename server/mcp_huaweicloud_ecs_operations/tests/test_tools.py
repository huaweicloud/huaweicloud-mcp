# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""Tests for the ECS operations tool layer: registration, risk, confirm protocol."""
from __future__ import annotations
from typing import Any
import pytest
from huaweicloud_mcp_core.security import ToolRisk, get_tool_risk

import mcp_huaweicloud_ecs_operations.server  # noqa: F401

_TOOL_NAMES = {
    "start_server", "stop_server", "reboot_server",
    "resize_server", "change_os", "reset_password",
}
_WRITE_TOOLS = {"start_server", "stop_server", "reboot_server", "resize_server", "change_os"}
_DANGEROUS_TOOLS = {"reset_password"}
_MUTATING_TOOLS = _WRITE_TOOLS | _DANGEROUS_TOOLS

def test_tool_risk_declarations() -> None:
    for name in _WRITE_TOOLS:
        assert get_tool_risk(name) is ToolRisk.WRITE, name
    for name in _DANGEROUS_TOOLS:
        assert get_tool_risk(name) is ToolRisk.DANGEROUS, name

async def test_tools_are_registered_on_server() -> None:
    from mcp_huaweicloud_ecs_operations.server import mcp
    tools = await mcp.list_tools()
    tool_names = {tool.name for tool in tools}
    assert tool_names == _TOOL_NAMES

async def test_mutating_tools_expose_confirm_parameter() -> None:
    from mcp_huaweicloud_ecs_operations.server import mcp
    tools = {tool.name: tool for tool in await mcp.list_tools()}
    for name in _MUTATING_TOOLS:
        schema = tools[name].input_schema
        assert "confirm" in schema["properties"], f"{name} lacks the confirm parameter"
        assert "confirm" not in schema.get("required", [])

class StubService:
    def __init__(self, payload: dict[str, Any]) -> None:
        self.payload = payload
        self.calls: list[dict[str, Any]] = []

    async def start_server(self, **kw: Any) -> dict[str, Any]:
        self.calls.append(kw)
        return self.payload

    async def stop_server(self, **kw: Any) -> dict[str, Any]:
        self.calls.append(kw)
        return self.payload

    async def reboot_server(self, **kw: Any) -> dict[str, Any]:
        self.calls.append(kw)
        return self.payload

    async def resize_server(self, **kw: Any) -> dict[str, Any]:
        self.calls.append(kw)
        return self.payload

    async def change_os(self, **kw: Any) -> dict[str, Any]:
        self.calls.append(kw)
        return self.payload

    async def reset_password(self, **kw: Any) -> dict[str, Any]:
        self.calls.append(kw)
        return self.payload

def test_stub_service_injection(monkeypatch: pytest.MonkeyPatch) -> None:
    stub = StubService({"job_id": "job-1"})
    monkeypatch.setattr(
        "mcp_huaweicloud_ecs_operations.tools.operations.EcsOperationsService",
        lambda: stub,
    )

async def test_tool_error_becomes_error_envelope(monkeypatch: pytest.MonkeyPatch) -> None:
    class FailingService:
        async def start_server(self, **kw: Any) -> dict[str, Any]:
            from huaweicloud_mcp_core.errors import McpToolError
            raise McpToolError("MCP_INVALID_ARGS", "test error")
    monkeypatch.setattr(
        "mcp_huaweicloud_ecs_operations.tools.operations.EcsOperationsService",
        lambda: FailingService(),
    )
    from mcp import Client
    from mcp_huaweicloud_ecs_operations.server import mcp
    async with Client(mcp) as client:
        result = await client.call_tool("start_server", {"server_ids": ["srv-1"], "confirm": False})
    import json
    payload = json.loads(result.content[0].text)
    assert payload["error"]["code"] == "MCP_INVALID_ARGS"

