# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""The guard converts unexpected tool crashes into the structured error envelope."""

import unittest

from huaweicloud_mcp_core.security import ToolRisk, guard


class GuardEnvelopeTests(unittest.IsolatedAsyncioTestCase):
    async def test_unexpected_exception_returns_structured_envelope(self):
        # F-29 regression: a raw TypeError must surface as a structured
        # MCP_INTERNAL_ERROR envelope, never the SDK's bare error string.
        @guard(risk=ToolRisk.READ)
        async def boom():
            raise TypeError("boom-detail")

        result = await boom()
        self.assertEqual(result["error"]["code"], "MCP_INTERNAL_ERROR")
        self.assertIn("TypeError", result["error"]["message"])
        self.assertIn("boom-detail", result["error"]["message"])
        self.assertIn("hint", result["error"])

    async def test_mcp_tool_error_envelope_still_passthrough(self):
        from huaweicloud_mcp_core.errors import McpToolError

        @guard(risk=ToolRisk.READ)
        async def fail():
            raise McpToolError("MCP_INVALID_ARGS", "bad input")

        result = await fail()
        self.assertEqual(result["error"]["code"], "MCP_INVALID_ARGS")

    async def test_guard_does_not_swallow_return_values(self):
        @guard(risk=ToolRisk.READ)
        async def fine():
            return {"ok": True}

        self.assertEqual(await fine(), {"ok": True})
