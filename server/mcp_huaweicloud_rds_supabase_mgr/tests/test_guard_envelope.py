# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Guard passthrough contracts: tool errors surface as-is; return values pass through."""

import unittest

from huaweicloud_mcp_core.security import ToolRisk, guard


class GuardEnvelopeTests(unittest.IsolatedAsyncioTestCase):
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
