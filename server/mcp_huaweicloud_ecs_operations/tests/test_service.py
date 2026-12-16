# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""Tests for the ECS operations service layer."""
from __future__ import annotations
import pytest
from huaweicloud_mcp_core.errors import McpToolError

class TestStartServer:
    async def test_preview_no_confirm(self, fake_client, service):
        result = await service.start_server(server_ids=["srv-1"], confirm=False)
        assert result["confirmation_required"] is True
        assert "start_server" in result["preview"]["operation"]
        assert result["preview"]["server_ids"] == ["srv-1"]
        assert fake_client.calls == []

    async def test_confirm_executes(self, fake_client, service):
        result = await service.start_server(server_ids=["srv-1", "srv-2"], confirm=True)
        assert result["job_id"] == "job-start-1"
        assert result["server_ids"] == ["srv-1", "srv-2"]
        assert fake_client.calls == [("start_servers", {"server_ids": ["srv-1", "srv-2"]})]

    async def test_empty_ids_raises(self, service):
        with pytest.raises(McpToolError) as excinfo:
            await service.start_server(server_ids=[], confirm=False)
        assert excinfo.value.code == "MCP_INVALID_ARGS"

class TestStopServer:
    async def test_preview_no_confirm(self, fake_client, service):
        result = await service.stop_server(server_ids=["srv-1"], confirm=False)
        assert result["confirmation_required"] is True
        assert result["preview"]["type"] == "SOFT"
        assert fake_client.calls == []

    async def test_confirm_hard_stop(self, fake_client, service):
        result = await service.stop_server(server_ids=["srv-1"], type="HARD", confirm=True)
        assert result["job_id"] == "job-stop-1"
        assert fake_client.calls == [("stop_servers", {"server_ids": ["srv-1"], "type": "HARD"})]

class TestRebootServer:
    async def test_preview_no_confirm(self, fake_client, service):
        result = await service.reboot_server(server_ids=["srv-1"], confirm=False)
        assert result["confirmation_required"] is True
        assert fake_client.calls == []

    async def test_confirm_executes(self, fake_client, service):
        await service.reboot_server(server_ids=["srv-1"], confirm=True)
        assert fake_client.calls == [("reboot_servers", {"server_ids": ["srv-1"], "type": "SOFT"})]

class TestResizeServer:
    async def test_preview_no_confirm(self, fake_client, service):
        result = await service.resize_server(server_id="srv-1", flavor_ref="c7.large.4", confirm=False)
        assert result["confirmation_required"] is True
        assert result["preview"]["flavor_ref"] == "c7.large.4"
        assert fake_client.calls == []

    async def test_confirm_executes(self, fake_client, service):
        result = await service.resize_server(server_id="srv-1", flavor_ref="c7.large.4", confirm=True)
        assert result["job_id"] == "job-resize-1"
        assert fake_client.calls == [("resize_server", {"server_id": "srv-1", "flavor_ref": "c7.large.4"})]

    async def test_missing_args_raises(self, service):
        with pytest.raises(McpToolError) as excinfo:
            await service.resize_server(server_id="", flavor_ref="c7.large.4", confirm=False)
        assert excinfo.value.code == "MCP_INVALID_ARGS"

class TestChangeOS:
    async def test_preview_no_confirm(self, fake_client, service):
        result = await service.change_os(server_id="srv-1", image_ref="img-1", key_name="kp-1", confirm=False)
        assert result["confirmation_required"] is True
        assert "ERASE" in result["message"]
        assert fake_client.calls == []

    async def test_confirm_executes(self, fake_client, service):
        result = await service.change_os(server_id="srv-1", image_ref="img-1", key_name="kp-1", confirm=True)
        assert result["job_id"] == "job-changeos-1"
        assert fake_client.calls[0][0] == "change_os"

    async def test_no_auth_raises(self, service):
        with pytest.raises(McpToolError) as excinfo:
            await service.change_os(server_id="srv-1", image_ref="img-1", confirm=False)
        assert excinfo.value.code == "MCP_INVALID_ARGS"

class TestResetPassword:
    async def test_preview_no_confirm(self, fake_client, service):
        result = await service.reset_password(server_ids=["srv-1"], new_password="NewPass123!", confirm=False)
        assert result["confirmation_required"] is True
        assert fake_client.calls == []

    async def test_confirm_executes(self, fake_client, service):
        result = await service.reset_password(server_ids=["srv-1"], new_password="NewPass123!", confirm=True)
        assert result["reset"] is True
        assert fake_client.calls == [("reset_password", {"server_ids": ["srv-1"], "new_password": "NewPass123!"})]

    async def test_empty_ids_raises(self, service):
        with pytest.raises(McpToolError) as excinfo:
            await service.reset_password(server_ids=[], new_password="x", confirm=False)
        assert excinfo.value.code == "MCP_INVALID_ARGS"

