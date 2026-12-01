# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""SSL certificate tools: listing account certificates and purchasing new ones."""

from huaweicloud_mcp_core.errors import McpToolError
from huaweicloud_mcp_core.security import ToolRisk, guard

from mcp_huaweicloud_rds_supabase_mgr import visual
from mcp_huaweicloud_rds_supabase_mgr.server import mcp
from mcp_huaweicloud_rds_supabase_mgr.service.ssl_cert import SslCertService


@mcp.tool()
@guard(risk=ToolRisk.READ)
async def list_ssl_certificates(limit: int = 50) -> dict:
    """List SCM SSL certificates under the account.

    Scenario: user picks a certificate before enabling SSL. Certificates are
    account-level resources; SCM is a global service with region fixed to
    cn-north-4. The returned cert_id is the input of change_supabase_ssl.
    The response includes a visual chart.

    Args:
        limit: page size, between 10 and 50 (SCM backend constraint).

    Returns:
        Certificate list with status and domain dimensions plus a visual chart.
    """
    if not isinstance(limit, int) or isinstance(limit, bool) or not 10 <= limit <= 50:
        raise McpToolError(
            "MCP_INVALID_ARGS",
            "limit must be an integer between 10 and 50 (SCM backend page constraint)",
        )
    result = await SslCertService().list_certificates(limit)
    result["visual"] = visual.render_ssl_certificates(result)
    return result


@mcp.tool()
@guard(risk=ToolRisk.DANGEROUS)
async def purchase_supabase_ssl_cert(
    cert_brand: str,
    cert_type: str,
    domain_type: str,
    effective_time: int,
    order_number: int = 1,
    domain_numbers: int = 1,
    is_auto_pay: bool = False,
    apply_domain: str | None = None,
    domain_method: str | None = None,
    applicant_name: str | None = None,
    applicant_email: str | None = None,
    applicant_phone: str | None = None,
    confirm: bool = False,
    plan_id: str | None = None,
) -> dict:
    """Purchase one SCM SSL certificate, two-phase commit.

    Scenario: user needs a certificate for HTTPS. The certificate application
    may be submitted within the same request. The free tier DV_SSL_CERT_BASIC
    is recommended; certificates for a pure public EIP address only support
    file validation. The response includes order and application status plus a
    visual chart.

    Args:
        cert_brand: certificate brand.
        cert_type: certificate type.
        domain_type: domain type of the certificate.
        effective_time: validity period in months.
        order_number: number of certificates to purchase.
        domain_numbers: number of domains covered.
        is_auto_pay: pay automatically after the order is created.
        apply_domain: domain the certificate applies to.
        domain_method: domain validation method (file/dns).
        applicant_name: applicant contact name.
        applicant_email: applicant contact email.
        applicant_phone: applicant contact phone.
        confirm: must be explicitly true to execute.
        plan_id: plan token from the preview phase.
    """
    result = await SslCertService().purchase_cert(
        cert_brand,
        cert_type,
        domain_type,
        effective_time,
        order_number,
        domain_numbers,
        is_auto_pay,
        apply_domain,
        domain_method,
        applicant_name,
        applicant_email,
        applicant_phone,
        confirm,
        plan_id,
    )
    result["visual"] = visual.render_ssl_purchase(result)
    return result
