# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""Shared fixtures for the ecs-extras server tests."""
from __future__ import annotations
from typing import Any
import pytest
from huaweicloud_mcp_ecs_common.testsupport import _ENV_KEYS

@pytest.fixture(autouse=True)
def clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in _ENV_KEYS:
        monkeypatch.delenv(key, raising=False)

class FakeExtrasClient:
    def __init__(self) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []
    async def set_server_metadata(self, server_id, key, value): self.calls.append(("set_server_metadata", {"server_id": server_id, "key": key, "value": value})); return {}
    async def delete_server_metadata(self, server_id, key): self.calls.append(("delete_server_metadata", {"server_id": server_id, "key": key})); return {}
    async def add_server_tags(self, server_id, tags): self.calls.append(("add_server_tags", {"server_id": server_id, "tags": tags})); return {}
    async def remove_server_tags(self, server_id, tags): self.calls.append(("remove_server_tags", {"server_id": server_id, "tags": tags})); return {}

@pytest.fixture
def fake_client() -> FakeExtrasClient:
    return FakeExtrasClient()

@pytest.fixture
def service(fake_client):
    from mcp_huaweicloud_ecs_extras.service.extras_service import EcsExtrasService
    return EcsExtrasService(client=fake_client)

