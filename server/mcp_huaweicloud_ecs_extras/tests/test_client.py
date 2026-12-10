# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""Tests for the ECS extras client layer."""
from __future__ import annotations
import pytest
from mcp_huaweicloud_ecs_extras.client.ecs_extras_client import EcsExtrasClient

def test_client_init(monkeypatch):
    monkeypatch.setenv("HUAWEICLOUD_ACCESS_KEY", "AK")
    monkeypatch.setenv("HUAWEICLOUD_SECRET_KEY", "SK")
    monkeypatch.setenv("HUAWEICLOUD_REGION", "cn-test-1")
    monkeypatch.setenv("HUAWEICLOUD_PROJECT_ID", "p")
    client = EcsExtrasClient()
    assert client._client is None

