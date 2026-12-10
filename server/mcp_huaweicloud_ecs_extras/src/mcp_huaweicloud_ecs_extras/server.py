# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""MCPServer instance construction for the ECS extras server (guardrails auto-installed)."""
from huaweicloud_mcp_core.server import build_server
mcp = build_server("ecs-extras")
from mcp_huaweicloud_ecs_extras.tools import extras  # noqa: E402,F401
