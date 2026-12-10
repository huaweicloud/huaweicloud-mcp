# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""Tests for the ECS extras service layer."""
from __future__ import annotations
import pytest
from huaweicloud_mcp_core.errors import McpToolError

async def test_set_metadata_preview(fake_client, service):
    result = await service.set_server_metadata(server_id="srv-1", key="env", value="prod", confirm=False)
    assert result["confirmation_required"] is True
    assert fake_client.calls == []

async def test_set_metadata_confirm(fake_client, service):
    result = await service.set_server_metadata(server_id="srv-1", key="env", value="prod", confirm=True)
    assert result["set"] is True
    assert len(fake_client.calls) == 1

async def test_set_metadata_missing_args(service):
    with pytest.raises(McpToolError):
        await service.set_server_metadata(server_id="", key="env", value="prod", confirm=False)

async def test_delete_metadata_preview(fake_client, service):
    result = await service.delete_server_metadata(server_id="srv-1", key="env", confirm=False)
    assert result["confirmation_required"] is True

async def test_delete_metadata_confirm(fake_client, service):
    result = await service.delete_server_metadata(server_id="srv-1", key="env", confirm=True)
    assert result["deleted"] is True

async def test_add_tags_preview(fake_client, service):
    result = await service.add_server_tags(server_id="srv-1", tags={"env": "test"}, confirm=False)
    assert result["confirmation_required"] is True

async def test_add_tags_confirm(fake_client, service):
    result = await service.add_server_tags(server_id="srv-1", tags={"env": "test"}, confirm=True)
    assert result["added"] is True

async def test_add_tags_missing_args(service):
    with pytest.raises(McpToolError):
        await service.add_server_tags(server_id="srv-1", tags={}, confirm=False)

async def test_remove_tags_preview(fake_client, service):
    result = await service.remove_server_tags(server_id="srv-1", tags={"env": "test"}, confirm=False)
    assert result["confirmation_required"] is True

async def test_remove_tags_confirm(fake_client, service):
    result = await service.remove_server_tags(server_id="srv-1", tags={"env": "test"}, confirm=True)
    assert result["removed"] is True

