# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT
"""MCPServer instance construction for the ECS attachments server (guardrails auto-installed)."""
from huaweicloud_mcp_core.server import build_server
mcp = build_server("ecs-attachments")
from mcp_huaweicloud_ecs_attachments.tools import attachments  # noqa: E402,F401

