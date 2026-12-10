# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""MCPServer instance construction for the ECS operations server (guardrails auto-installed)."""

from huaweicloud_mcp_core.server import build_server

mcp = build_server("ecs-operations")

from mcp_huaweicloud_ecs_operations.tools import operations  # noqa: E402,F401

