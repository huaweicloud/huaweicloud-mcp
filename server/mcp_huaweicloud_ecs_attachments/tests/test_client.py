# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""Tests for the ECS attachments client layer."""
from __future__ import annotations
import pytest
from huaweicloud_mcp_core.config import McpSettings

from mcp_huaweicloud_ecs_attachments.client.ecs_attachments_client import EcsAttachmentsClient

_SETTINGS = McpSettings(
    access_key="AKTESTKEY000001",
    secret_key="sk" + "0" * 38,
    region="cn-north-4",
    project_id="00000000000000000000000000000000",
)


def test_client_init(monkeypatch):
    monkeypatch.setenv("HUAWEICLOUD_ACCESS_KEY", "AK")
    monkeypatch.setenv("HUAWEICLOUD_SECRET_KEY", "SK")
    monkeypatch.setenv("HUAWEICLOUD_REGION", "cn-test-1")
    monkeypatch.setenv("HUAWEICLOUD_PROJECT_ID", "p")
    client = EcsAttachmentsClient()
    assert client._ecs is None
    assert client._evs is None
    assert client._vpc is None


class _VolumesSdk:
    """EVS fake: one page plus a region-wide count larger than the page."""

    def __init__(self) -> None:
        self.requests = []

    def list_volumes(self, request):
        self.requests.append(request)
        return {
            "volumes": [{"id": "vol-1", "name": "data", "size": 50, "status": "in-use"}],
            "count": 1783,
        }


async def test_list_volumes_returns_page_and_region_total():
    sdk = _VolumesSdk()
    client = EcsAttachmentsClient(settings=_SETTINGS)
    client._evs = sdk
    volumes, total = await client.list_volumes(server_id="srv-1")
    assert [v["id"] for v in volumes] == ["vol-1"]
    # EVS `count` is the region-wide total, not the page length.
    assert total == 1783
    assert sdk.requests[0].server_id == "srv-1"
    assert sdk.requests[0].limit == 100


class _SecurityGroupPagingSdk:
    """VPC fake: two pages, the second short, ids used as markers."""

    def __init__(self) -> None:
        self.requests = []

    def list_security_groups(self, request):
        self.requests.append(request)
        if request.marker is None:
            batch = [{"id": f"sg-{i}", "name": f"n{i}"} for i in range(100)]
        else:
            batch = [{"id": f"sg-{i}", "name": f"n{i}"} for i in range(100, 126)]
        return {"security_groups": batch}


async def test_list_security_groups_pages_until_short_page():
    sdk = _SecurityGroupPagingSdk()
    client = EcsAttachmentsClient(settings=_SETTINGS)
    client._vpc = sdk
    groups = await client.list_security_groups()
    assert len(groups) == 126
    assert len(sdk.requests) == 2
    assert sdk.requests[0].marker is None
    assert sdk.requests[1].marker == "sg-99"

