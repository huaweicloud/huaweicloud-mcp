# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Billing tools: prepaid order query, guarded payment and cancellation."""

from typing import Any

from huaweicloud_mcp_core import ToolRisk, guard

from mcp_huaweicloud_rds_supabase_mgr.server import mcp
from mcp_huaweicloud_rds_supabase_mgr.service.billing import BillingOperations

# Module-level service keeps the original registration-time singleton semantics.
_service = BillingOperations()


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def get_supabase_order(
    order_id: str, limit: int = 20, marker: str | None = None
) -> dict[str, Any]:
    """Query a prepaid RDS Supabase order.

    Scenario: user wants the order status, amounts, currency and paginated
    line items. An unpaid order does not mean the application or instance has
    been provisioned; during the public beta applications are free and prepaid
    charges only involve the managed instance.

    Args:
        order_id: order identifier to query.
        limit: line items per page.
        marker: pagination marker from a previous call.

    Returns:
        Order details with status, amounts and paginated line items.
    """
    return await _service.get_order(order_id=order_id, limit=limit, marker=marker)


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def pay_supabase_order(
    order_id: str,
    expected_amount: str,
    currency: str,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict[str, Any]:
    """Pay one pending prepaid order, two-phase commit.

    Scenario: user settles a pending package-period order. expected_amount
    must equal both official_amount and amount_after_discount — any discount
    causes rejection. Single submission; ambiguous results are not retried
    automatically.

    Args:
        order_id: order to pay.
        expected_amount: amount the caller expects to be charged.
        currency: expected currency of the order.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.

    Returns:
        Payment acceptance result.
    """
    return await _service.pay_order(
        order_id=order_id,
        expected_amount=expected_amount,
        currency=currency,
        confirm=confirm,
        plan_id=plan_id,
    )


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def cancel_supabase_order(
    order_id: str, confirm: bool = False, plan_id: str | None = None
) -> dict[str, Any]:
    """Cancel a prepaid order to abandon the pending payment, two-phase commit.

    Scenario: user abandons an unpaid order. Only unpaid orders can be
    cancelled and the operation is irreversible; already-paid resources must
    go through the separate refund flow. Repeated cancellation is idempotent.

    Args:
        order_id: order to cancel.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.

    Returns:
        Cancellation result.
    """
    return await _service.cancel_order(order_id=order_id, confirm=confirm, plan_id=plan_id)
