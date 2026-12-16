# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Thin SDK wrapper for ECS runtime operations. No business logic here."""

from __future__ import annotations

import os
from typing import Any

from huaweicloud_mcp_core.config import McpSettings
from huaweicloud_mcp_core.credentials import CredentialScope, build_credentials

from huaweicloud_mcp_ecs_common import call_sdk, sdk_to_dict


class EcsOperationsClient:
    """Async wrapper around the synchronous huaweicloudsdkecs client for runtime ops."""

    def __init__(self, settings: McpSettings | None = None) -> None:
        self._settings = settings or McpSettings.from_env()
        self._client: Any = None

    def _ensure_client(self) -> Any:
        if self._client is not None:
            return self._client
        from huaweicloudsdkcore.region.region import Region
        from huaweicloudsdkecs.v2 import EcsClient as _SdkEcsClient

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
        credentials = build_credentials(CredentialScope.PROJECT, self._settings)
        self._client = (
            _SdkEcsClient.new_builder()
            .with_credentials(credentials)
            .with_region(sdk_region)
            .build()
        )
        return self._client

    async def start_servers(self, server_ids: list[str]) -> dict[str, Any]:
        def _call() -> dict[str, Any]:
            from huaweicloudsdkecs.v2 import BatchStartServersRequest, BatchStartServersOption
            req = BatchStartServersRequest(
                body=BatchStartServersOption(servers=[{"id": sid} for sid in server_ids], os_start={})
            )
            resp = self._ensure_client().batch_start_servers(req)
            return sdk_to_dict(resp) or {"job_id": "job-start"}
        return await call_sdk(_call)

    async def stop_servers(self, server_ids: list[str], *, type: str = "SOFT") -> dict[str, Any]:
        def _call() -> dict[str, Any]:
            from huaweicloudsdkecs.v2 import BatchStopServersRequest, BatchStopServersOption
            req = BatchStopServersRequest(
                body=BatchStopServersOption(servers=[{"id": sid} for sid in server_ids], os_stop={"type": type})
            )
            resp = self._ensure_client().batch_stop_servers(req)
            return sdk_to_dict(resp) or {"job_id": "job-stop"}
        return await call_sdk(_call)

    async def reboot_servers(self, server_ids: list[str], *, type: str = "SOFT") -> dict[str, Any]:
        def _call() -> dict[str, Any]:
            from huaweicloudsdkecs.v2 import BatchRebootServersRequest, BatchRebootSeversOption
            req = BatchRebootServersRequest(
                body=BatchRebootSeversOption(servers=[{"id": sid} for sid in server_ids], reboot={"type": type})
            )
            resp = self._ensure_client().batch_reboot_servers(req)
            return sdk_to_dict(resp) or {"job_id": "job-reboot"}
        return await call_sdk(_call)

    async def resize_server(self, server_id: str, flavor_ref: str) -> dict[str, Any]:
        def _call() -> dict[str, Any]:
            from huaweicloudsdkecs.v2 import (
                BatchResizeServersRequest, BatchResizeServersOption, ResizeServerBody,
            )
            body = BatchResizeServersOption(
                resize=ResizeServerBody(flavor_ref=flavor_ref),
                servers=[{"id": server_id}],
            )
            req = BatchResizeServersRequest(body=body)
            resp = self._ensure_client().batch_resize_servers(req)
            return sdk_to_dict(resp) or {"job_id": "job-resize"}
        return await call_sdk(_call)

    async def change_os(self, server_id: str, image_ref: str, *, key_name: str | None = None, admin_pass: str | None = None) -> dict[str, Any]:
        def _call() -> dict[str, Any]:
            from huaweicloudsdkecs.v2 import (
                ReinstallServerWithCloudInitRequest, ReinstallServerWithCloudInitOption,
            )
            os_params = {"image_id": image_ref}
            if key_name:
                os_params["key_name"] = key_name
            if admin_pass:
                os_params["admin_pass"] = admin_pass
            body = ReinstallServerWithCloudInitOption(os_reinstall=os_params)
            req = ReinstallServerWithCloudInitRequest(server_id=server_id, body=body)
            resp = self._ensure_client().reinstall_server_with_cloud_init(req)
            return sdk_to_dict(resp) or {"job_id": "job-changeos"}
        return await call_sdk(_call)

    async def reset_password(self, server_ids: list[str], new_password: str) -> dict[str, Any]:
        def _call() -> dict[str, Any]:
            from huaweicloudsdkecs.v2 import (
                BatchResetServersPasswordRequest, BatchResetServersPasswordRequestBody,
            )
            body = BatchResetServersPasswordRequestBody(
                new_password=new_password,
                servers=[{"id": sid} for sid in server_ids],
            )
            req = BatchResetServersPasswordRequest(body=body)
            resp = self._ensure_client().batch_reset_servers_password(req)
            return sdk_to_dict(resp) or {}
        return await call_sdk(_call)

