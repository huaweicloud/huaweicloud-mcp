# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Tests for the storage tool group (RPC SQL channel since 0.4.0)."""

from typing import Any

import pytest
from huaweicloud_mcp_core import McpToolError

from mcp_huaweicloud_rds_supabase.service.storage_service import StorageService
from mcp_huaweicloud_rds_supabase.tools import storage as storage_tools
from tests.conftest import make_settings

BUCKETS: list[dict[str, Any]] = [
    {
        "id": "photos",
        "name": "photos",
        "public": False,
        "file_size_limit": 5242880,
        "allowed_mime_types": ["image/png"],
        "avif_autodetection": None,
        "owner": "00000000-0000-0000-0000-000000000000",
        "created_at": "2026-01-01 00:00:00+00",
        "updated_at": "2026-01-02 00:00:00+00",
    }
]

OBJECTS: list[dict[str, Any]] = [
    {
        "id": "obj-1",
        "name": "p/file-a.png",
        "bucket_id": "photos",
        "owner": "00000000-0000-0000-0000-000000000000",
        "version": "1",
        "mimetype": "image/png",
        "size": "1024",
        "metadata": {"size": 1024, "mimetype": "image/png"},
        "created_at": "2026-01-01 00:00:00+00",
        "updated_at": "2026-01-02 00:00:00+00",
    }
]

SQL_ERROR = {"error": {"message": "permission denied for table storage.objects", "code": "42501"}}


class _SequencedClient:
    """Fake client returning one queued outcome per execute_sql call."""

    def __init__(self, outcomes: list[Any]) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []
        self._outcomes = list(outcomes)

    async def execute_sql(self, **kwargs: Any) -> Any:
        self.calls.append(("execute_sql", kwargs))
        outcome = self._outcomes.pop(0) if self._outcomes else []
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def _service(outcomes: list[Any]) -> StorageService:
    return StorageService(client=_SequencedClient(outcomes), settings=make_settings())


async def test_list_storage_buckets_returns_rows_via_rpc() -> None:
    service = _service([[{"exists": True}], list(BUCKETS)])
    assert await service.list_storage_buckets() == BUCKETS
    assert [c[0] for c in service._client.calls] == ["execute_sql", "execute_sql"]
    assert "FROM storage.buckets" in service._client.calls[1][1]["query"]
    assert "ORDER BY name" in service._client.calls[1][1]["query"]
    assert service._client.calls[1][1]["read_only"] is True


async def test_list_storage_buckets_empty_when_schema_missing() -> None:
    service = _service([[{"exists": False}]])
    assert await service.list_storage_buckets() == []
    assert len(service._client.calls) == 1


async def test_list_storage_buckets_raises_upstream_error_from_catalog_query() -> None:
    service = _service([[{"exists": True}], SQL_ERROR])
    with pytest.raises(McpToolError) as exc_info:
        await service.list_storage_buckets()
    assert "permission denied for table storage.objects" in exc_info.value.message


async def test_list_storage_objects_builds_filtered_query() -> None:
    service = _service([list(OBJECTS)])
    result = await service.list_storage_objects(
        bucket_id="photos", limit=5, offset=10, prefix="p/"
    )
    assert result == OBJECTS
    query = service._client.calls[0][1]["query"]
    assert "FROM storage.objects" in query
    assert "bucket_id = 'photos'" in query
    assert "name LIKE 'p/%'" in query
    assert "ORDER BY name LIMIT 5 OFFSET 10" in query
    assert "metadata->>'mimetype' AS mimetype" in query
    assert service._client.calls[0][1]["read_only"] is True


async def test_list_storage_objects_without_prefix_omits_like() -> None:
    service = _service([list(OBJECTS)])
    await service.list_storage_objects(bucket_id="photos", limit=10, offset=0, prefix=None)
    query = service._client.calls[0][1]["query"]
    assert "LIKE" not in query
    assert "ORDER BY name LIMIT 10 OFFSET 0" in query


async def test_list_storage_objects_escapes_quotes_in_literals() -> None:
    service = _service([[]])
    await service.list_storage_objects(bucket_id="we'ird", limit=10, offset=0, prefix="a'b/")
    query = service._client.calls[0][1]["query"]
    assert "bucket_id = 'we''ird'" in query
    assert "name LIKE 'a''b/%'" in query


async def test_list_storage_objects_rejects_bad_arguments() -> None:
    service = _service([])
    for kwargs in (
        {"bucket_id": "", "limit": 10, "offset": 0},
        {"bucket_id": "photos", "limit": 0, "offset": 0},
        {"bucket_id": "photos", "limit": 1001, "offset": 0},
        {"bucket_id": "photos", "limit": 10, "offset": -1},
        {"bucket_id": "photos", "limit": 10, "offset": 0, "prefix": 123},
    ):
        with pytest.raises(McpToolError) as exc_info:
            await service.list_storage_objects(**kwargs)
        assert exc_info.value.code == "MCP_INVALID_ARGS"
    assert service._client.calls == []


async def test_tool_functions_delegate_to_the_service(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class StubService:
        async def list_storage_buckets(self) -> list[dict]:
            return [{"id": "bucket-1", "name": "public"}]

        async def list_storage_objects(
            self,
            *,
            bucket_id: str,
            limit: int = 100,
            offset: int = 0,
            prefix: str | None = None,
        ) -> list[dict]:
            return [
                {
                    "bucket_id": bucket_id,
                    "limit": limit,
                    "offset": offset,
                    "prefix": prefix,
                }
            ]

    monkeypatch.setattr(storage_tools, "StorageService", StubService)
    import json

    assert json.loads(await storage_tools.list_storage_buckets()) == [
        {"id": "bucket-1", "name": "public"}
    ]
    assert json.loads(await storage_tools.list_storage_objects("bucket-1", 5, 5, prefix="p/")) == [
        {"bucket_id": "bucket-1", "limit": 5, "offset": 5, "prefix": "p/"}
    ]
