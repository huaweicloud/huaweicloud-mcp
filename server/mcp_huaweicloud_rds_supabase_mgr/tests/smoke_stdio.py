# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Offline protocol integration; run after installing the project."""

import asyncio
import json
import os
import sys
import tempfile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    temp = tempfile.TemporaryDirectory()
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_huaweicloud_rds_supabase_mgr.main"],
        env={
            **os.environ,
            "HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_STATE_FILE": os.path.join(temp.name, "state.db"),
        },
    )
    async with stdio_client(params) as (read, write), ClientSession(read, write) as session:
        await session.initialize()
        result = await session.list_tools()
        names = {t.name for t in result.tools}
        required = {
            "get_supabase_capabilities",
            "plan_supabase_creation_arrangement",
            "plan_supabase_ssl",
        }
        if not names >= required:
            raise RuntimeError(f"missing expected tools: {sorted(required - names)}")
        for name, args in [
            ("get_supabase_capabilities", {}),
            ("plan_supabase_ssl", {"enable_ssl": True}),
            ("change_supabase_ssl", {"application_id": "fixture-app", "enable_ssl": False}),
            ("change_supabase_eip", {"application_id": "fixture-app", "is_bind": False}),
        ]:
            response = await session.call_tool(name, args)
            if response.is_error:
                raise RuntimeError(f"tool call failed: {response}")
            print(name, "OK")
        # The arrangement integrates live discovery, so the offline smoke only checks
        # registration plus argument validation (an invalid page stops it before any call).
        response = await session.call_tool(
            "plan_supabase_creation_arrangement", {"manage_type": "newly_instance", "page": 0}
        )
        if response.is_error:
            raise RuntimeError(f"tool call failed: {response}")
        payload = json.loads(response.content[0].text)
        if payload.get("error", {}).get("code") != "MCP_INVALID_ARGS":
            raise RuntimeError(f"unexpected payload: {payload}")
        print("plan_supabase_creation_arrangement", "OK")


asyncio.run(main())
