# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""Thin SDK wrapper for ECS external device management. No business logic here."""
from __future__ import annotations
from typing import Any
from huaweicloud_mcp_core.config import McpSettings
from huaweicloud_mcp_core.credentials import CredentialScope, build_credentials
from huaweicloud_mcp_ecs_common import call_sdk, paginate, sdk_to_dict


class EcsAttachmentsClient:
    """Async wrapper around ECS/EVS/VPC SDK clients for external device operations."""

    def __init__(self, settings: McpSettings | None = None) -> None:
        self._settings = settings or McpSettings.from_env()
        self._ecs: Any = None
        self._evs: Any = None
        self._vpc: Any = None

    def _build_region(self, service: str) -> Any:
        from huaweicloudsdkcore.region.region import Region
        region_id = self._settings.region
        endpoint = self._settings.endpoint
        if endpoint:
            if not endpoint.startswith(("http://", "https://")):
                endpoint = f"https://{endpoint}"
            return Region(region_id, endpoint)
        return Region(region_id, f"https://{service}.{region_id}.myhuaweicloud.com")

    def _ensure_ecs(self) -> Any:
        if self._ecs is not None:
            return self._ecs
        from huaweicloudsdkecs.v2 import EcsClient
        creds = build_credentials(CredentialScope.PROJECT, self._settings)
        self._ecs = EcsClient.new_builder().with_credentials(creds).with_region(self._build_region("ecs")).build()
        return self._ecs

    def _ensure_evs(self) -> Any:
        if self._evs is not None:
            return self._evs
        from huaweicloudsdkevs.v2 import EvsClient
        creds = build_credentials(CredentialScope.PROJECT, self._settings)
        self._evs = EvsClient.new_builder().with_credentials(creds).with_region(self._build_region("evs")).build()
        return self._evs

    def _ensure_vpc(self) -> Any:
        if self._vpc is not None:
            return self._vpc
        from huaweicloudsdkvpc.v2 import VpcClient
        creds = build_credentials(CredentialScope.PROJECT, self._settings)
        self._vpc = VpcClient.new_builder().with_credentials(creds).with_region(self._build_region("vpc")).build()
        return self._vpc

    MAX_PAGE_SIZE = 100
    _MAX_SG_PAGES = 10

    async def list_volumes(
        self, server_id: str | None = None, limit: int = 20
    ) -> tuple[list[dict[str, Any]], int]:
        """Return one page of volumes plus the region-wide total.

        EVS reports the matching total in ``count`` (already narrowed by the
        ``server_id`` filter), so a single call is enough — paging through all
        100+ pages just to count would burn the whole tool-call budget.
        """

        def _call() -> tuple[list[dict[str, Any]], int]:
            from huaweicloudsdkevs.v2.model.list_volumes_request import ListVolumesRequest
            kwargs: dict[str, Any] = {
                "limit": self.MAX_PAGE_SIZE,
                "sort_key": "created_at",
                "sort_dir": "desc",
            }
            if server_id:
                kwargs["server_id"] = server_id
            req = ListVolumesRequest(**kwargs)
            resp = self._ensure_evs().list_volumes(req)
            raw = sdk_to_dict(resp) or {}
            volumes = raw.get("volumes") or []
            total = raw.get("count")
            return volumes, int(total) if total is not None else len(volumes)

        return await call_sdk(_call)

    async def list_security_groups(self) -> list[dict[str, Any]]:
        """Fetch every security group by paging on the last id (no total field)."""

        def _call() -> list[dict[str, Any]]:
            from huaweicloudsdkvpc.v2 import ListSecurityGroupsRequest

            marker: str | None = None

            def fetch() -> Any:
                nonlocal marker
                request = ListSecurityGroupsRequest(limit=self.MAX_PAGE_SIZE)
                if marker:
                    request.marker = marker
                return self._ensure_vpc().list_security_groups(request)

            def advance(batch: list[dict[str, Any]], _page: dict[str, Any]) -> str | None:
                nonlocal marker
                marker = str(batch[-1].get("id") or "")
                return marker or None

            return paginate(
                fetch,
                result_key="security_groups",
                page_size=self.MAX_PAGE_SIZE,
                max_pages=self._MAX_SG_PAGES,
                advance=advance,
            )

        return await call_sdk(_call)

    async def attach_volume(self, server_id: str, volume_id: str, device: str | None = None) -> dict[str, Any]:
        def _call() -> dict[str, Any]:
            from huaweicloudsdkecs.v2.model.attach_server_volume_request import AttachServerVolumeRequest, AttachServerVolumeRequestBody
            from huaweicloudsdkecs.v2.model.attach_server_volume_option import AttachServerVolumeOption
            vol = AttachServerVolumeOption(volume_id=volume_id)
            if device:
                vol.device = device
            req = AttachServerVolumeRequest(server_id=server_id, body=AttachServerVolumeRequestBody(volume_attachment=vol))
            resp = self._ensure_ecs().attach_server_volume(req)
            return sdk_to_dict(resp) or {}
        return await call_sdk(_call)

    async def detach_volume(self, server_id: str, volume_id: str) -> dict[str, Any]:
        def _call() -> dict[str, Any]:
            from huaweicloudsdkecs.v2.model.detach_server_volume_request import DetachServerVolumeRequest
            req = DetachServerVolumeRequest(server_id=server_id, volume_id=volume_id)
            resp = self._ensure_ecs().detach_server_volume(req)
            return sdk_to_dict(resp) or {}
        return await call_sdk(_call)

    async def resize_volume(self, volume_id: str, new_size_gb: int) -> dict[str, Any]:
        def _call() -> dict[str, Any]:
            from huaweicloudsdkevs.v2.model.resize_volume_request import ResizeVolumeRequest, ResizeVolumeAction
            from huaweicloudsdkevs.v2.model.os_extend import OsExtend
            body = ResizeVolumeAction(os_extend=OsExtend(new_size=new_size_gb))
            req = ResizeVolumeRequest(volume_id=volume_id, body=body)
            resp = self._ensure_evs().resize_volume(req)
            return sdk_to_dict(resp) or {}
        return await call_sdk(_call)

    async def attach_nic(self, server_id: str, subnet_id: str) -> dict[str, Any]:
        def _call() -> dict[str, Any]:
            from huaweicloudsdkecs.v2.model.nova_attach_interface_request import NovaAttachInterfaceRequest, NovaAttachInterfaceOption
            iface = NovaAttachInterfaceOption(net_id=subnet_id)
            req = NovaAttachInterfaceRequest(server_id=server_id, body=iface)
            resp = self._ensure_ecs().nova_attach_interface(req)
            return sdk_to_dict(resp) or {}
        return await call_sdk(_call)

    async def detach_nic(self, server_id: str, port_id: str) -> dict[str, Any]:
        def _call() -> dict[str, Any]:
            from huaweicloudsdkecs.v2.model.nova_detach_interface_request import NovaDetachInterfaceRequest
            req = NovaDetachInterfaceRequest(server_id=server_id, port_id=port_id)
            resp = self._ensure_ecs().nova_detach_interface(req)
            return sdk_to_dict(resp) or {}
        return await call_sdk(_call)

    async def associate_eip(self, server_id: str, publicip_id: str) -> dict[str, Any]:
        def _call() -> dict[str, Any]:
            from huaweicloudsdkvpc.v2.model.nova_associate_floatingip_request import NovaAssociateFloatingipRequest, NovaAssociateFloatingipOption
            body = NovaAssociateFloatingipOption(floatingip_id=publicip_id)
            req = NovaAssociateFloatingipRequest(server_id=server_id, body=body)
            resp = self._ensure_vpc().nova_associate_floatingip(req)
            return sdk_to_dict(resp) or {}
        return await call_sdk(_call)

    async def disassociate_eip(self, server_id: str, publicip_id: str) -> dict[str, Any]:
        def _call() -> dict[str, Any]:
            from huaweicloudsdkvpc.v2.model.nova_disassociate_floatingip_request import NovaDisassociateFloatingipRequest
            req = NovaDisassociateFloatingipRequest(publicip_id=publicip_id, server_id=server_id)
            resp = self._ensure_vpc().nova_disassociate_floatingip(req)
            return sdk_to_dict(resp) or {}
        return await call_sdk(_call)

    async def change_security_groups(self, server_id: str, security_group_ids: list[str]) -> dict[str, Any]:
        def _call() -> dict[str, Any]:
            from huaweicloudsdkecs.v2.model.nova_associate_security_group_request import NovaAssociateSecurityGroupRequest, NovaAssociateSecurityGroupOption
            for sg_id in security_group_ids:
                body = NovaAssociateSecurityGroupOption(security_group=sg_id)
                req = NovaAssociateSecurityGroupRequest(server_id=server_id, body=body)
                self._ensure_ecs().nova_associate_security_group(req)
            return {"server_id": server_id, "security_groups": security_group_ids}
        return await call_sdk(_call)
