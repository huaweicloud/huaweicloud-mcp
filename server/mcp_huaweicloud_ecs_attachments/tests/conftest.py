# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""Shared fixtures for the ecs-attachments server tests."""
from __future__ import annotations
from typing import Any
import pytest
from huaweicloud_mcp_ecs_common.testsupport import _ENV_KEYS

@pytest.fixture(autouse=True)
def clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in _ENV_KEYS:
        monkeypatch.delenv(key, raising=False)

class FakeAttachmentsClient:
    def __init__(self) -> None:
        self.volumes = [{"id": "vol-1", "name": "data-disk", "size": 50, "status": "in-use"}]
        self.security_groups = [{"id": "sg-1", "name": "default"}]
        self.calls: list[tuple[str, dict[str, Any]]] = []
    async def list_volumes(self, server_id=None, limit=20): self.calls.append(("list_volumes", {"server_id": server_id, "limit": limit})); return list(self.volumes), len(self.volumes)
    async def list_security_groups(self): self.calls.append(("list_security_groups", {})); return list(self.security_groups)
    async def attach_volume(self, server_id, volume_id, device=None): self.calls.append(("attach_volume", {"server_id": server_id, "volume_id": volume_id, "device": device})); return {"server_id": server_id, "volume_id": volume_id}
    async def detach_volume(self, server_id, volume_id): self.calls.append(("detach_volume", {"server_id": server_id, "volume_id": volume_id})); return {}
    async def resize_volume(self, volume_id, new_size_gb): self.calls.append(("resize_volume", {"volume_id": volume_id, "new_size_gb": new_size_gb})); return {}
    async def attach_nic(self, server_id, subnet_id): self.calls.append(("attach_nic", {"server_id": server_id, "subnet_id": subnet_id})); return {"port_id": "port-1"}
    async def detach_nic(self, server_id, port_id): self.calls.append(("detach_nic", {"server_id": server_id, "port_id": port_id})); return {}
    async def associate_eip(self, server_id, publicip_id): self.calls.append(("associate_eip", {"server_id": server_id, "publicip_id": publicip_id})); return {}
    async def disassociate_eip(self, server_id, publicip_id): self.calls.append(("disassociate_eip", {"server_id": server_id, "publicip_id": publicip_id})); return {}
    async def change_security_groups(self, server_id, security_group_ids): self.calls.append(("change_security_groups", {"server_id": server_id, "security_group_ids": security_group_ids})); return {}

@pytest.fixture
def fake_client() -> FakeAttachmentsClient:
    return FakeAttachmentsClient()

@pytest.fixture
def service(fake_client):
    from mcp_huaweicloud_ecs_attachments.service.attachments_service import EcsAttachmentsService
    return EcsAttachmentsService(client=fake_client)

