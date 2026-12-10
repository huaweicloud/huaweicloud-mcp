# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""Tests for the ECS attachments service layer."""
from __future__ import annotations
import pytest
from huaweicloud_mcp_core.errors import McpToolError

async def test_list_volumes(fake_client, service):
    result = await service.list_volumes()
    assert result["total"] == 1
    assert result["count"] == 1
    assert result["items"][0]["id"] == "vol-1"

async def test_list_volumes_clamps_limit(fake_client, service):
    fake_client.volumes = [
        {"id": f"vol-{i}", "name": f"d{i}", "size": 10, "status": "available"}
        for i in range(150)
    ]
    result = await service.list_volumes(limit=5000)
    # clamp_limit caps at 100 even though the caller asked for 5000.
    assert result["count"] == 100
    assert result["total"] == 150

async def test_list_volumes_reports_total_beyond_page(fake_client, service):
    fake_client.volumes = [
        {"id": f"vol-{i}", "name": f"d{i}", "size": 10, "status": "available"}
        for i in range(100)
    ]
    result = await service.list_volumes(limit=10)
    assert result["count"] == 10
    assert result["total"] == 100
    assert result["truncated"] is True

async def test_list_security_groups(fake_client, service):
    result = await service.list_security_groups()
    assert result["total"] == 1
    assert result["items"][0]["id"] == "sg-1"

async def test_attach_volume_preview(fake_client, service):
    result = await service.attach_volume(server_id="srv-1", volume_id="vol-1", confirm=False)
    assert result["confirmation_required"] is True
    assert fake_client.calls == []

async def test_attach_volume_confirm(fake_client, service):
    result = await service.attach_volume(server_id="srv-1", volume_id="vol-1", confirm=True)
    assert result["attached"] is True
    assert len(fake_client.calls) == 1

async def test_attach_volume_missing_args(service):
    with pytest.raises(McpToolError):
        await service.attach_volume(server_id="", volume_id="vol-1", confirm=False)

async def test_detach_volume_preview(fake_client, service):
    result = await service.detach_volume(server_id="srv-1", volume_id="vol-1", confirm=False)
    assert result["confirmation_required"] is True

async def test_detach_volume_confirm(fake_client, service):
    result = await service.detach_volume(server_id="srv-1", volume_id="vol-1", confirm=True)
    assert result["detached"] is True

async def test_resize_volume_preview(fake_client, service):
    result = await service.resize_volume(volume_id="vol-1", new_size_gb=100, confirm=False)
    assert result["confirmation_required"] is True
    assert result["preview"]["new_size_gb"] == 100

async def test_resize_volume_confirm(fake_client, service):
    result = await service.resize_volume(volume_id="vol-1", new_size_gb=100, confirm=True)
    assert result["resized"] is True

async def test_attach_nic_preview(fake_client, service):
    result = await service.attach_nic(server_id="srv-1", subnet_id="sub-1", confirm=False)
    assert result["confirmation_required"] is True

async def test_attach_nic_confirm(fake_client, service):
    result = await service.attach_nic(server_id="srv-1", subnet_id="sub-1", confirm=True)
    assert result["attached"] is True

async def test_detach_nic_preview(fake_client, service):
    result = await service.detach_nic(server_id="srv-1", port_id="port-1", confirm=False)
    assert result["confirmation_required"] is True

async def test_detach_nic_confirm(fake_client, service):
    result = await service.detach_nic(server_id="srv-1", port_id="port-1", confirm=True)
    assert result["detached"] is True

async def test_associate_eip_preview(fake_client, service):
    result = await service.associate_eip(server_id="srv-1", publicip_id="eip-1", confirm=False)
    assert result["confirmation_required"] is True

async def test_associate_eip_confirm(fake_client, service):
    result = await service.associate_eip(server_id="srv-1", publicip_id="eip-1", confirm=True)
    assert result["associated"] is True

async def test_disassociate_eip_preview(fake_client, service):
    result = await service.disassociate_eip(server_id="srv-1", publicip_id="eip-1", confirm=False)
    assert result["confirmation_required"] is True

async def test_disassociate_eip_confirm(fake_client, service):
    result = await service.disassociate_eip(server_id="srv-1", publicip_id="eip-1", confirm=True)
    assert result["disassociated"] is True

async def test_change_security_groups_preview(fake_client, service):
    result = await service.change_security_groups(server_id="srv-1", security_group_ids=["sg-1"], confirm=False)
    assert result["confirmation_required"] is True

async def test_change_security_groups_confirm(fake_client, service):
    result = await service.change_security_groups(server_id="srv-1", security_group_ids=["sg-1"], confirm=True)
    assert result["changed"] is True

