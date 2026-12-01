# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Huawei Cloud RDS Supabase management-plane MCP server entrypoint."""

from huaweicloud_mcp_core.server import run_standard

from mcp_huaweicloud_rds_supabase_mgr.server import mcp


def main() -> None:
    run_standard(mcp, service_name="mcp_huaweicloud_rds_supabase_mgr")


if __name__ == "__main__":
    main()
