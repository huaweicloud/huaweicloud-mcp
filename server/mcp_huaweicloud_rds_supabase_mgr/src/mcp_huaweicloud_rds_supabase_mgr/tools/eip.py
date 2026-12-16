# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""EIP tools: purchasing public-entry EIPs and first-time binding."""

from huaweicloud_mcp_core.security import ToolRisk, guard

from mcp_huaweicloud_rds_supabase_mgr import visual
from mcp_huaweicloud_rds_supabase_mgr.server import mcp
from mcp_huaweicloud_rds_supabase_mgr.service.eip import EipService
from mcp_huaweicloud_rds_supabase_mgr.service.eip_bind import EipBindService
from mcp_huaweicloud_rds_supabase_mgr.service.ledger import ResourceLedger


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def create_supabase_eip(
    prefer_idle: bool = True,
    billing_method: str | None = None,
    bandwidth_size_mbps: int | None = None,
    name: str | None = None,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Purchase a public-entry EIP for a Supabase application, two-phase commit.

    Scenario: user opens public access for an application. Idle first: unbound
    EIPs are listed for reuse (no billing arguments needed); only when none is
    idle is a new one created. New EIPs are on-demand (fixed; package-period
    is not supported). The billing method is a user decision by scenario —
    bandwidth (bandwidth-billed: heavy or steady traffic) or traffic
    (traffic-billed: low or bursty traffic; bandwidth acts as peak cap with a
    300 Mbps per-EIP ceiling) — no default; a missing value is rejected.
    Bandwidth size is likewise a user decision (bandwidth 1-1000 / traffic
    1-300). The preview shows the pricing scheme (cost = bandwidth/traffic
    fee + IP retention fee; unit prices follow the official price page).
    The response includes a visual chart.

    Args:
        prefer_idle: reuse an unbound EIP when available (default true).
        billing_method: required when creating — "bandwidth" or "traffic".
        bandwidth_size_mbps: bandwidth size in Mbps (range depends on method).
        name: optional name for a newly created EIP.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    result = await EipService(ledger=ResourceLedger()).ensure_publicip(
        prefer_idle,
        billing_method,
        bandwidth_size_mbps,
        name,
        confirm,
        plan_id,
    )
    result["visual"] = visual.render_eip(result)
    return result


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def bind_supabase_eip(
    instance_id: str,
    public_ip_id: str,
    public_ip: str,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Bind an EIP to a Supabase application for the first time, two-phase commit.

    Scenario: user attaches a public IP to an application that never had one,
    via the application-level public-eip interface (same backend contract as
    change_supabase_eip). Triple validation: instance_id must be a real in32
    application ID of this environment (verified against the application
    detail API, with the verification source named on 404), public_ip_id must
    be a canonical UUID and public_ip a valid IPv4. Only a running application
    with no operation in progress can bind; already-bound applications must
    use change_supabase_eip instead.

    Args:
        instance_id: in32 application ID to bind the EIP to.
        public_ip_id: UUID of the EIP resource.
        public_ip: IPv4 address of the EIP.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    result = await EipBindService(ledger=ResourceLedger()).bind_public_ip(
        instance_id,
        public_ip_id,
        public_ip,
        confirm,
        plan_id,
    )
    result["visual"] = visual.block(
        "EIP 绑定",
        visual.table(
            ["实例 ID（in32）", "EIP 地址", "EIP ID", "状态"],
            _bind_rows(result, instance_id),
        ),
    )
    return result


def _bind_rows(result, instance_id):
    eip = result.get("eip") if isinstance(result.get("eip"), dict) else {}
    changes = result.get("changes") if isinstance(result.get("changes"), dict) else {}
    return [
        [
            result.get("instance_id") or instance_id,
            eip.get("public_ip") or changes.get("public_ip_address"),
            eip.get("public_ip_id") or changes.get("public_ip_id"),
            result.get("status"),
        ]
    ]
