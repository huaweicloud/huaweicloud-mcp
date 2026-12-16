# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""Shared fixtures for the ecs-operations server tests."""
from __future__ import annotations
from typing import Any
import pytest
from huaweicloud_mcp_ecs_common.testsupport import _ENV_KEYS, register_server  # noqa: F401

@pytest.fixture(autouse=True)
def clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in _ENV_KEYS:
        monkeypatch.delenv(key, raising=False)

class FakeOperationsClient:
    """In-memory fake of the EcsOperationsClient interface."""
    def __init__(self) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []

    async def start_servers(self, server_ids: list[str]) -> dict[str, Any]:
        self.calls.append(("start_servers", {"server_ids": server_ids}))
        return {"job_id": "job-start-1"}

    async def stop_servers(self, server_ids: list[str], *, type: str = "SOFT") -> dict[str, Any]:
        self.calls.append(("stop_servers", {"server_ids": server_ids, "type": type}))
        return {"job_id": "job-stop-1"}

    async def reboot_servers(self, server_ids: list[str], *, type: str = "SOFT") -> dict[str, Any]:
        self.calls.append(("reboot_servers", {"server_ids": server_ids, "type": type}))
        return {"job_id": "job-reboot-1"}

    async def resize_server(self, server_id: str, flavor_ref: str) -> dict[str, Any]:
        self.calls.append(("resize_server", {"server_id": server_id, "flavor_ref": flavor_ref}))
        return {"job_id": "job-resize-1"}

    async def change_os(self, server_id: str, image_ref: str, *, key_name: str | None = None, admin_pass: str | None = None) -> dict[str, Any]:
        self.calls.append(("change_os", {"server_id": server_id, "image_ref": image_ref, "key_name": key_name, "admin_pass": admin_pass}))
        return {"job_id": "job-changeos-1"}

    async def reset_password(self, server_ids: list[str], new_password: str) -> dict[str, Any]:
        self.calls.append(("reset_password", {"server_ids": server_ids, "new_password": new_password}))
        return {}

@pytest.fixture
def fake_client() -> FakeOperationsClient:
    return FakeOperationsClient()

@pytest.fixture
def service(fake_client: FakeOperationsClient):
    from mcp_huaweicloud_ecs_operations.service.operations_service import EcsOperationsService
    return EcsOperationsService(client=fake_client)

