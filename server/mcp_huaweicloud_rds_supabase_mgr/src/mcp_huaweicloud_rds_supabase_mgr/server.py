# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Management-plane MCP server and tool registration for RDS Supabase."""

import os

from huaweicloud_mcp_core.server import build_server

try:
    from importlib.metadata import version as _dist_version

    _version = _dist_version("mcp-huaweicloud-rds-supabase-mgr")
except Exception:
    _version = "0.0.0"

mcp = build_server("mcp_huaweicloud_rds_supabase_mgr", version=_version)

# Product input validation runs BEFORE the shared guardrail pipeline: unknown
# argument names and values must never reach the guardrails audit log (they
# are not safe to echo or persist). This only ADDS an earlier rejection path —
# the GuardrailsMiddleware installed by build_server keeps its position and
# full pipeline; blocked calls stay blocked. Documented as a deliberate,
# security-motivated extension for upstream review.
from mcp_huaweicloud_rds_supabase_mgr.input_contract import (  # noqa: E402  # isort: skip
    InputContractMiddleware,
)

mcp.middleware.insert(0, InputContractMiddleware(mcp, os.getenv("HUAWEICLOUD_MCP_AUDIT_FILE")))

# import 即注册：tools 包内每个模块都会向该实例注册工具。
# 注意：必须在 mcp 赋值之后再 import，避免循环导入。
from mcp_huaweicloud_rds_supabase_mgr.tools import (  # noqa: E402,F401  # isort: skip
    planning,
    operations,
    network,
    billing,
    eip,
    obs,
    creation_flow,
    ssl_cert,
    cleanup,
)
