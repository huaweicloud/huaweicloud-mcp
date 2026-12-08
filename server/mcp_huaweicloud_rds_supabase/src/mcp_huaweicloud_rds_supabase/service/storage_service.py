# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Storage bucket and object catalog services."""

from typing import Any

from huaweicloud_mcp_core import McpToolError

from ..client.rds_supabase_client import RdsSupabaseClient
from ..settings import RdsSupabaseSettings
from .platform_service import _CHECK_STORAGE_SCHEMA_SQL, _LIST_BUCKETS_SQL, _first_row_truthy
from .support import rows_or_raise


def _sql_literal(value: str) -> str:
    """Escape single quotes for literal interpolation into RPC SQL text."""
    return value.replace("'", "''")


class StorageService:
    """Implementations of the storage tool group.

    The bucket and object catalogs live in the storage schema and are read
    through the hardened execute_sql RPC channel — the same channel
    get_storage_config already uses; no direct database connection is needed.
    Note that this catalog is the Supabase Storage API's own bookkeeping:
    buckets wired from external OBS storage stay managed by the
    management-plane MCP.
    """

    def __init__(
        self,
        client: RdsSupabaseClient | None = None,
        settings: RdsSupabaseSettings | None = None,
    ) -> None:
        self._client = client or RdsSupabaseClient.shared()
        self._settings = settings or self._client.settings

    async def list_storage_buckets(self) -> list[dict[str, Any]]:
        """List storage buckets from the storage.buckets catalog."""
        schema_check = await self._client.execute_sql(
            query=_CHECK_STORAGE_SCHEMA_SQL, read_only=True
        )
        if not _first_row_truthy(schema_check):
            return []
        result = await self._client.execute_sql(
            query=_LIST_BUCKETS_SQL + " ORDER BY name",
            read_only=True,
        )
        return rows_or_raise(result)

    async def list_storage_objects(
        self,
        *,
        bucket_id: str,
        limit: int = 100,
        offset: int = 0,
        prefix: str | None = None,
    ) -> list[dict[str, Any]]:
        """List the objects of one bucket with an optional name prefix filter.

        mimetype and size are extracted from the metadata jsonb because the
        current storage.objects schema no longer carries them as columns.
        """
        if (
            not isinstance(bucket_id, str)
            or not bucket_id.strip()
            or not isinstance(limit, int)
            or isinstance(limit, bool)
            or not 1 <= limit <= 1000
            or not isinstance(offset, int)
            or isinstance(offset, bool)
            or offset < 0
            or (prefix is not None and not isinstance(prefix, str))
        ):
            raise McpToolError(
                "MCP_INVALID_ARGS",
                "Use a non-empty bucket_id, limit 1-1000, a non-negative offset "
                "and a string prefix (or None).",
            )
        clauses = ["bucket_id = '" + _sql_literal(bucket_id) + "'"]
        if prefix:
            clauses.append("name LIKE '" + _sql_literal(prefix) + "%'")
        query = (
            "SELECT id, name, bucket_id, owner::text AS owner, version, "
            "metadata->>'mimetype' AS mimetype, metadata->>'size' AS size, "
            "metadata, created_at::text AS created_at, "
            "updated_at::text AS updated_at "
            "FROM storage.objects WHERE "
            + " AND ".join(clauses)
            + " ORDER BY name LIMIT "
            + str(limit)
            + " OFFSET "
            + str(offset)
        )
        result = await self._client.execute_sql(query=query, read_only=True)
        return rows_or_raise(result)
