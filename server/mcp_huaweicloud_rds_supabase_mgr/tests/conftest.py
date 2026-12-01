# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Shared fixtures: environment isolation for management-plane tests."""

import pytest

_ENV_KEYS = [
    "HUAWEICLOUD_ACCESS_KEY",
    "HUAWEICLOUD_SECRET_KEY",
    "HUAWEICLOUD_REGION",
    "HUAWEICLOUD_PROJECT_ID",
    "HUAWEICLOUD_SECURITY_TOKEN",
    "HUAWEICLOUD_ENDPOINT",
    "HUAWEICLOUD_MCP_READ_ONLY",
    "HUAWEICLOUD_MCP_PROTECTED_IDS",
    "HUAWEICLOUD_MCP_PROTECTED_NAMES",
    "HUAWEICLOUD_MCP_PROTECTED_TAGS",
    "HUAWEICLOUD_MCP_GUARDRAILS_CONFIG",
    "HUAWEICLOUD_MCP_AUDIT_FILE",
    "MCP_SERVER_PORT",
    "MCP_SERVER_HOST",
    "HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_ENDPOINT",
    "HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_STATE_FILE",
    "HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_REQUESTS_FILE",
    "HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_ORDER_SERVICE_TYPE",
]


@pytest.fixture(autouse=True)
def clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Isolate every test from the developer's real credentials and settings."""
    for key in _ENV_KEYS:
        monkeypatch.delenv(key, raising=False)
