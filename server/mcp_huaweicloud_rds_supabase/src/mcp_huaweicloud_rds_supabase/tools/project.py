# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Project configuration and pg_net hook tools."""

from typing import Any

from huaweicloud_mcp_core import ToolRisk, guard

from ..server import mcp
from ..service.project_service import ProjectService


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def get_project_url() -> dict[str, Any]:
    """Returns the configured Supabase project URL for this server.

    Scenario: resolve the REST endpoint base URL before building raw HTTP
    requests against the gateway.

    Args:
        (none)

    Returns:
        The configured project URL.
    """
    return await ProjectService().get_project_url()


@mcp.tool()
@guard(risk=ToolRisk.WRITE)
async def rebuild_hooks() -> dict[str, Any]:
    """Attempts to restart the pg_net worker. Requires the pg_net extension to be installed and available.

    Scenario: reload pg_net after enabling the extension or when database
    hooks stop delivering their HTTP requests.

    Args:
        (none)

    Returns:
        Success flag and a message describing the pg_net worker restart
        attempt.
    """
    return await ProjectService().rebuild_hooks()


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def verify_jwt_secret() -> dict[str, Any]:
    """Checks if the Supabase JWT secret is configured for this server.

    Scenario: confirm JWT secret availability before debugging auth token
    verification failures.

    Args:
        (none)

    Returns:
        The JWT secret configuration status (found or not_configured), never
        the secret itself.
    """
    return await ProjectService().verify_jwt_secret()
