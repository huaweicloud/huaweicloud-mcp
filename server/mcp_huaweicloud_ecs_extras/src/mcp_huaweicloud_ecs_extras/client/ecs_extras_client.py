# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""Thin SDK wrapper for ECS metadata and tag management."""
from __future__ import annotations
from typing import Any
from huaweicloud_mcp_core.config import McpSettings
from huaweicloud_mcp_core.credentials import CredentialScope, build_credentials
from huaweicloud_mcp_ecs_common import call_sdk, sdk_to_dict


class EcsExtrasClient:
    def __init__(self, settings: McpSettings | None = None) -> None:
        self._settings = settings or McpSettings.from_env()
        self._client: Any = None

    def _ensure_client(self) -> Any:
        if self._client is not None:
            return self._client
        from huaweicloudsdkcore.region.region import Region
        from huaweicloudsdkecs.v2 import EcsClient
        region_id = self._settings.region
        endpoint = self._settings.endpoint
        if endpoint:
            if not endpoint.startswith(("http://", "https://")):
                endpoint = f"https://{endpoint}"
            sdk_region = Region(region_id, endpoint)
        else:
            from huaweicloudsdkecs.v2.region.ecs_region import EcsRegion
            try:
                sdk_region = EcsRegion.value_of(region_id)
            except KeyError:
                sdk_region = Region(region_id, f"https://ecs.{region_id}.myhuaweicloud.com")
        creds = build_credentials(CredentialScope.PROJECT, self._settings)
        self._client = (
            EcsClient.new_builder()
            .with_credentials(creds)
            .with_region(sdk_region)
            .build()
        )
        return self._client

    async def set_server_metadata(self, server_id: str, key: str, value: str) -> dict[str, Any]:
        def _call() -> dict[str, Any]:
            from huaweicloudsdkecs.v2 import UpdateServerMetadataRequest, UpdateServerMetadataRequestBody
            body = UpdateServerMetadataRequestBody(metadata={key: value})
            req = UpdateServerMetadataRequest(server_id=server_id, body=body)
            resp = self._ensure_client().update_server_metadata(req)
            return sdk_to_dict(resp) or {}
        return await call_sdk(_call)

    async def delete_server_metadata(self, server_id: str, key: str) -> dict[str, Any]:
        def _call() -> dict[str, Any]:
            from huaweicloudsdkecs.v2.model.delete_server_metadata_request import DeleteServerMetadataRequest
            req = DeleteServerMetadataRequest(server_id=server_id, key=key)
            resp = self._ensure_client().delete_server_metadata(req)
            return sdk_to_dict(resp) or {}
        return await call_sdk(_call)

    async def add_server_tags(self, server_id: str, tags: dict[str, str]) -> dict[str, Any]:
        def _call() -> dict[str, Any]:
            from huaweicloudsdkecs.v2 import BatchCreateServerTagsRequest, BatchCreateServerTagsRequestBody
            tag_list = [{"key": k, "value": v} for k, v in tags.items()]
            body = BatchCreateServerTagsRequestBody(action="create", tags=tag_list)
            req = BatchCreateServerTagsRequest(server_id=server_id, body=body)
            resp = self._ensure_client().batch_create_server_tags(req)
            return sdk_to_dict(resp) or {}
        return await call_sdk(_call)

    async def remove_server_tags(self, server_id: str, tags: dict[str, str]) -> dict[str, Any]:
        def _call() -> dict[str, Any]:
            from huaweicloudsdkecs.v2 import BatchDeleteServerTagsRequest, BatchDeleteServerTagsRequestBody
            tag_list = [{"key": k, "value": v} for k, v in tags.items()]
            body = BatchDeleteServerTagsRequestBody(action="delete", tags=tag_list)
            req = BatchDeleteServerTagsRequest(server_id=server_id, body=body)
            resp = self._ensure_client().batch_delete_server_tags(req)
            return sdk_to_dict(resp) or {}
        return await call_sdk(_call)
