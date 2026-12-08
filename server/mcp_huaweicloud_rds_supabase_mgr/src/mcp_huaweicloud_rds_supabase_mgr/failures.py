# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Product recovery metadata; never infer write safety from an HTTP error."""

from huaweicloud_mcp_core.errors import McpToolError


class RecoveryError(McpToolError):
    def __init__(self, code, message, category, next_action, plan_id=None):
        super().__init__(code, message, hint=next_action)
        self.recovery = {"category": category, "next_action": next_action, "automatic_retry": False}
        if plan_id is not None:
            self.recovery["plan_id"] = plan_id

    def to_dict(self):
        result = super().to_dict()
        result["error"]["recovery"] = dict(self.recovery)
        return result


def http_failure(status, detail=None):
    code, category, action = {
        400: (
            "MCP_INVALID_ARGS",
            "invalid_request",
            "Check the parameter values and the target resource against the"
            " backend error code and request_id, then adjust the request.",
        ),
        401: (
            "MCP_PERMISSION_DENIED",
            "authentication",
            "Have the operator verify the configured identity; do not ask for credentials in chat.",
        ),
        403: (
            "MCP_PERMISSION_DENIED",
            "permission",
            "Ask the administrator to check target permissions; do not switch identities automatically.",
        ),
        404: (
            "MCP_NOT_FOUND",
            "not_found",
            "Recheck the target and endpoint; absence alone does not prove deletion succeeded.",
        ),
        409: (
            "MCP_GUARDRAIL_BLOCKED",
            "state_conflict",
            "Refresh resource state before proposing another operation.",
        ),
        429: (
            "MCP_SDK_ERROR",
            "rate_limited",
            "Back off and retry under a bounded policy; if the failed call had"
            " submitted a write, reconcile it before retrying it.",
        ),
    }.get(
        status,
        (
            "MCP_SDK_ERROR",
            "service_unavailable" if status >= 500 else "unexpected_http",
            "Check service availability and the API contract; if the failed call"
            " had submitted a write, reconcile it before retrying it.",
        ),
    )
    message = f"API returned HTTP {status}"
    if detail:
        parts = [
            f"{k}={str(detail[k])[:300]}"
            for k in ("error_code", "code", "error_msg", "message", "request_id")
            if detail.get(k) is not None
        ]
        if parts:
            message += f" (backend: {', '.join(parts)})"
    return RecoveryError(code, message, category, action)
