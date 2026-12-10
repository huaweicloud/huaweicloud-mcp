# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""Tests for the ECS operations client layer."""
from __future__ import annotations
import pytest
from mcp_huaweicloud_ecs_operations.client.ecs_operations_client import EcsOperationsClient

def test_client_init_does_not_require_credentials(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HUAWEICLOUD_ACCESS_KEY", "AK")
    monkeypatch.setenv("HUAWEICLOUD_SECRET_KEY", "SK")
    monkeypatch.setenv("HUAWEICLOUD_REGION", "cn-test-1")
    monkeypatch.setenv("HUAWEICLOUD_PROJECT_ID", "p")
    client = EcsOperationsClient()
    assert client is not None
    assert client._client is None

def test_client_ensure_client_builds_once(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HUAWEICLOUD_ACCESS_KEY", "AK")
    monkeypatch.setenv("HUAWEICLOUD_SECRET_KEY", "SK")
    monkeypatch.setenv("HUAWEICLOUD_REGION", "cn-test-1")
    monkeypatch.setenv("HUAWEICLOUD_PROJECT_ID", "p")
    client = EcsOperationsClient()
    c1 = client._ensure_client()
    c2 = client._ensure_client()
    assert c1 is c2

