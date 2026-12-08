# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Huawei Cloud RDS for PostgreSQL MCP Server entrypoint."""

import os

from huaweicloud_mcp_core.server import run_standard

from mcp_huaweicloud_rds_pg.server import mcp


def main() -> None:
    # The shared core defaults the streamable-http bind to 0.0.0.0 (fine for
    # container deployments, unsafe on a laptop: an unauthenticated MCP port
    # open on every interface). This service overrides the DEFAULT to the
    # loopback interface; an explicit MCP_SERVER_HOST still wins.
    os.environ.setdefault("MCP_SERVER_HOST", "127.0.0.1")
    run_standard(mcp, service_name="rds-pg")


if __name__ == "__main__":
    main()
