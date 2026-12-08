# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Console entry point."""

import asyncio
import sys

from huaweicloud_mcp_core import McpToolError, run_standard

from .server import mcp
from .settings import RdsSupabaseSettings
from .tools_config import apply_tools_config


async def _startup(settings: RdsSupabaseSettings) -> None:
    """Apply the tools whitelist (the execute_sql RPC ships with the deployment)."""
    await apply_tools_config(settings.tools_config_path, mcp)


def main() -> None:
    """Validate settings, probe the gateway, then run the MCP server."""
    try:
        settings = RdsSupabaseSettings.from_env()
    except McpToolError as exc:
        print(exc.message, file=sys.stderr)
        raise SystemExit(1) from None
    try:
        asyncio.run(_startup(settings))
    except Exception as exc:
        print(f"Error during client initialization: {exc}", file=sys.stderr)
    run_standard(mcp, service_name="mcp_huaweicloud_rds_supabase")


if __name__ == "__main__":
    main()
