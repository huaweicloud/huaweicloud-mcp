# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""RDS Supabase MCP server and tool registration."""

from huaweicloud_mcp_core import build_server

try:
    from importlib.metadata import PackageNotFoundError
    from importlib.metadata import version as _dist_version

    _version = _dist_version("mcp-huaweicloud-rds-supabase")
except PackageNotFoundError:
    _version = "0.0.0"

mcp = build_server("mcp_huaweicloud_rds_supabase", version=_version)

# Bottom-up registration. The import order below is the upstream TypeScript
# tool registration order (database, project, auth_users, storage, platform,
# inspection) and must not be sorted alphabetically.
from .tools import (  # noqa: E402,F401  # isort: skip
    database,
    project,
    auth_users,
    storage,
    platform,
    inspection,
)
