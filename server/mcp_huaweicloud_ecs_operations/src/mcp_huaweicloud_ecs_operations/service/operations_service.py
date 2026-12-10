# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Service layer for ECS runtime operations. Confirm protocol + guardrails."""

from __future__ import annotations

from typing import Any

from huaweicloud_mcp_core.errors import McpToolError
from huaweicloud_mcp_core.guardrails import assert_not_protected

from mcp_huaweicloud_ecs_operations.client.ecs_operations_client import EcsOperationsClient

_CONFIRM_SUFFIX = "Call again with confirm=true to proceed."


class EcsOperationsService:
    """Orchestrates ECS runtime operations with two-phase confirm."""

    def __init__(self, client: EcsOperationsClient | None = None) -> None:
        self._client = client or EcsOperationsClient()

    async def start_server(
        self, server_ids: list[str], confirm: bool = False,
    ) -> dict[str, Any]:
        if not server_ids:
            raise McpToolError("MCP_INVALID_ARGS", "server_ids must not be empty.")
        if not confirm:
            return {
                "confirmation_required": True,
                "preview": {"operation": "start_server", "server_ids": server_ids},
                "message": f"Starting {len(server_ids)} server(s). {_CONFIRM_SUFFIX}",
            }
        for sid in server_ids:
            assert_not_protected({"id": sid}, [], tool_name="start_server")
        job = await self._client.start_servers(server_ids)
        return {"job_id": job.get("job_id"), "server_ids": server_ids,
                "hints": ["Call show_job on the lifecycle MCP to track progress."]}

    async def stop_server(
        self, server_ids: list[str], *, type: str = "SOFT", confirm: bool = False,
    ) -> dict[str, Any]:
        if not server_ids:
            raise McpToolError("MCP_INVALID_ARGS", "server_ids must not be empty.")
        if not confirm:
            return {
                "confirmation_required": True,
                "preview": {"operation": "stop_server", "server_ids": server_ids, "type": type},
                "message": f"Stopping {len(server_ids)} server(s) ({type} shutdown). {_CONFIRM_SUFFIX}",
            }
        for sid in server_ids:
            assert_not_protected({"id": sid}, [], tool_name="stop_server")
        job = await self._client.stop_servers(server_ids, type=type)
        return {"job_id": job.get("job_id"), "server_ids": server_ids,
                "hints": ["Call show_job on the lifecycle MCP to track progress."]}

    async def reboot_server(
        self, server_ids: list[str], *, type: str = "SOFT", confirm: bool = False,
    ) -> dict[str, Any]:
        if not server_ids:
            raise McpToolError("MCP_INVALID_ARGS", "server_ids must not be empty.")
        if not confirm:
            return {
                "confirmation_required": True,
                "preview": {"operation": "reboot_server", "server_ids": server_ids, "type": type},
                "message": f"Rebooting {len(server_ids)} server(s) ({type} reboot). {_CONFIRM_SUFFIX}",
            }
        for sid in server_ids:
            assert_not_protected({"id": sid}, [], tool_name="reboot_server")
        job = await self._client.reboot_servers(server_ids, type=type)
        return {"job_id": job.get("job_id"), "server_ids": server_ids,
                "hints": ["Call show_job on the lifecycle MCP to track progress."]}

    async def resize_server(
        self, server_id: str, flavor_ref: str, confirm: bool = False,
    ) -> dict[str, Any]:
        if not server_id or not flavor_ref:
            raise McpToolError("MCP_INVALID_ARGS", "server_id and flavor_ref are required.")
        if not confirm:
            return {
                "confirmation_required": True,
                "preview": {"operation": "resize_server", "server_id": server_id, "flavor_ref": flavor_ref},
                "message": f"Resizing server {server_id} to {flavor_ref}. Server must be stopped first. {_CONFIRM_SUFFIX}",
            }
        assert_not_protected({"id": server_id}, [], tool_name="resize_server")
        job = await self._client.resize_server(server_id, flavor_ref)
        return {"job_id": job.get("job_id"), "server_id": server_id, "flavor_ref": flavor_ref,
                "hints": ["Server must be stopped before resize. Call show_job on the lifecycle MCP."]}

    async def change_os(
        self, server_id: str, image_ref: str, *, key_name: str | None = None,
        admin_pass: str | None = None, confirm: bool = False,
    ) -> dict[str, Any]:
        if not server_id or not image_ref:
            raise McpToolError("MCP_INVALID_ARGS", "server_id and image_ref are required.")
        if not key_name and not admin_pass:
            raise McpToolError("MCP_INVALID_ARGS",
                "Either key_name or admin_pass must be provided as the login credential.")
        if not confirm:
            auth = f"key_name={key_name}" if key_name else "admin_pass=***"
            return {
                "confirmation_required": True,
                "preview": {"operation": "change_os", "server_id": server_id,
                            "image_ref": image_ref, "auth": auth},
                "message": f"Reinstalling OS on server {server_id} with image {image_ref}. "
                           f"This will ERASE the system disk data. {_CONFIRM_SUFFIX}",
            }
        assert_not_protected({"id": server_id}, [], tool_name="change_os")
        job = await self._client.change_os(server_id, image_ref, key_name=key_name, admin_pass=admin_pass)
        return {"job_id": job.get("job_id"), "server_id": server_id, "image_ref": image_ref,
                "hints": ["OS reinstall erases system disk. Call show_job on the lifecycle MCP."]}

    async def reset_password(
        self, server_ids: list[str], new_password: str, confirm: bool = False,
    ) -> dict[str, Any]:
        if not server_ids:
            raise McpToolError("MCP_INVALID_ARGS", "server_ids must not be empty.")
        if not new_password:
            raise McpToolError("MCP_INVALID_ARGS", "new_password is required.")
        if not confirm:
            return {
                "confirmation_required": True,
                "preview": {"operation": "reset_password", "server_ids": server_ids},
                "message": f"Resetting password for {len(server_ids)} server(s). "
                           f"Servers must be stopped first. {_CONFIRM_SUFFIX}",
            }
        for sid in server_ids:
            assert_not_protected({"id": sid}, [], tool_name="reset_password")
        await self._client.reset_password(server_ids, new_password)
        return {"server_ids": server_ids, "reset": True,
                "hints": ["Servers must be stopped before password reset."]}

