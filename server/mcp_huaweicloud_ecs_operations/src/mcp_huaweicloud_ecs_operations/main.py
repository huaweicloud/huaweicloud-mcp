# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Entry point for the ECS operations MCP Server."""

from huaweicloud_mcp_core.server import run_standard
from mcp_huaweicloud_ecs_operations.server import mcp


def main() -> None:
    run_standard(mcp, service_name="ecs-operations")

