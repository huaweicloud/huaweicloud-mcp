# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Workstation checks and explicitly opted-in read-only MCP integration.

Never accepts credentials on the command line or exposes cloud response values.
"""

import argparse
import asyncio
import json
import os
import re
import sys
import tempfile
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from urllib.parse import urlsplit


def _endpoint_valid(raw):
    # Optional: an unset endpoint is derived from HUAWEICLOUD_REGION at runtime.
    if not raw:
        return True
    try:
        url = urlsplit(raw)
    except ValueError:
        return False
    return bool(
        url.scheme == "https"
        and url.hostname
        and not url.username
        and not url.password
        and not url.query
        and not url.fragment
        and url.path in ("", "/")
        and (url.port is None or 1 <= url.port <= 65535)
    )


def _project_valid(raw):
    # Optional: an unset project is discovered via IAM at runtime.
    return not raw or bool(re.fullmatch(r"[A-Za-z0-9_-]{1,128}", raw))


def configuration_report():
    checks = {"python_supported": sys.version_info >= (3, 10)}
    packages = {}
    for package in ("mcp", "huaweicloud-mcp-core", "huaweicloudsdkcore"):
        try:
            packages[package] = version(package)
        except PackageNotFoundError:
            packages[package] = None
    # Canonical name first; installs predating the rename carry the older name.
    self_version = None
    for dist_name in (
        "mcp-huaweicloud-rds-supabase-mgr",
        "mcp-server-huaweicloud-rds-supabase-mgr",
    ):
        try:
            self_version = version(dist_name)
            break
        except PackageNotFoundError:
            continue
    packages["mcp-huaweicloud-rds-supabase-mgr"] = self_version
    checks["dependencies_present"] = all(packages.values())
    checks["endpoint_valid"] = _endpoint_valid(
        os.getenv("HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_ENDPOINT", "")
    )
    checks["project_valid"] = _project_valid(os.getenv("HUAWEICLOUD_PROJECT_ID", ""))
    ak, sk, sts = (
        os.getenv(key, "")
        for key in (
            "HUAWEICLOUD_ACCESS_KEY",
            "HUAWEICLOUD_SECRET_KEY",
            "HUAWEICLOUD_SECURITY_TOKEN",
        )
    )
    checks["sdk_credentials_present_and_valid"] = bool(
        ak and sk and all("\r" not in value and "\n" not in value for value in (ak, sk, sts))
    )
    return {
        "mode": "check",
        "checks": checks,
        "packages": packages,
        "cloud_ready": all(checks.values()),
        "network_attempted": False,
        "note": "Configuration syntax only; network, permissions and server identity are not verified.",
    }


def _discovery_checks():
    """Credential gate for discover: the RDS endpoint and project may stay unresolved."""
    ak, sk, sts = (
        os.getenv(key, "")
        for key in (
            "HUAWEICLOUD_ACCESS_KEY",
            "HUAWEICLOUD_SECRET_KEY",
            "HUAWEICLOUD_SECURITY_TOKEN",
        )
    )
    return {
        "sdk_credentials_present_and_valid": bool(
            ak and sk and all("\r" not in value and "\n" not in value for value in (ak, sk, sts))
        )
    }


def payload(result):
    if result.structured_content is not None:
        return result.structured_content
    return json.loads(result.content[0].text)


async def protocol_report(mode, application_id=None, job_id=None):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    offline = mode == "offline"
    checks = []
    with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryFile(mode="w+") as errors:
        env = dict(os.environ)
        if offline:
            env = {k: v for k, v in env.items() if not k.startswith(("HUAWEICLOUD_", "SUPABASE_"))}
        env.update(
            {
                "HUAWEICLOUD_MCP_READ_ONLY": "false" if offline else "true",
                "HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_STATE_FILE": str(Path(directory) / "plans.db"),
            }
        )
        params = StdioServerParameters(
            command=sys.executable, args=["-m", "mcp_huaweicloud_rds_supabase_mgr.main"], env=env
        )
        async with (
            stdio_client(params, errlog=errors) as (read, write),
            ClientSession(read, write) as session,
        ):
            await session.initialize()
            tools = await session.list_tools()
            names = {tool.name for tool in tools.tools}
            checks.append(
                {
                    "check": "tool_discovery",
                    "passed": {
                        "get_supabase_capabilities",
                        "plan_supabase_creation_arrangement",
                        "list_supabase_api_keys",
                        "wait_operation_job_complete",
                        "show_operation_job_status",
                    }
                    <= names,
                }
            )

            async def call(name, args, predicate=None):
                result = await session.call_tool(name, args)
                data = payload(result)
                passed = not result.is_error and isinstance(data, dict) and "error" not in data
                if passed and predicate is not None:
                    passed = bool(predicate(data))
                checks.append({"check": name, "passed": passed})
                return data if passed else {}

            await call(
                "get_supabase_capabilities",
                {},
                lambda d: (
                    len(d.get("scenarios") or {}) == 6
                    and isinstance(d.get("implemented_operations"), list)
                ),
            )
            if offline:
                # The arrangement integrates live discovery; offline validation stops it
                # before any cloud call via an invalid page and checks the error envelope.
                arrangement = await session.call_tool(
                    "plan_supabase_creation_arrangement",
                    {"manage_type": "newly_instance", "page": 0},
                )
                arrangement_data = payload(arrangement)
                checks.append(
                    {
                        "check": "plan_supabase_creation_arrangement",
                        "passed": not arrangement.is_error
                        and isinstance(arrangement_data, dict)
                        and arrangement_data.get("error", {}).get("code") == "MCP_INVALID_ARGS",
                    }
                )
                await call(
                    "plan_supabase_ssl",
                    {"enable_ssl": True},
                    lambda d: d.get("execution") == "not_executed",
                )
                await call(
                    "change_supabase_ssl",
                    {"application_id": "offline-fixture", "enable_ssl": False},
                    lambda d: d.get("status") == "confirmation_required" and bool(d.get("plan_id")),
                )
            else:
                await call("list_supabase_applications", {"limit": 1})
                if application_id:
                    await call("show_supabase_application", {"application_id": application_id})
                    await call(
                        "list_supabase_api_keys", {"application_id": application_id, "limit": 1}
                    )
                if job_id:
                    await call("show_operation_job_status", {"job_id": job_id})
    return {
        "mode": mode,
        "passed": all(check["passed"] for check in checks),
        "checks": checks,
        "network_attempted": not offline,
        "cloud_writes_enabled": False,
        "completion_verified": False,
        "note": "Response values are omitted. Read success is not task completion or production acceptance.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "offline", "readonly", "discover"))
    parser.add_argument("--allow-cloud-read", action="store_true")
    parser.add_argument("--probe", action="store_true")
    parser.add_argument("--application-id")
    parser.add_argument("--job-id")
    args = parser.parse_args()
    report = {"mode": args.mode, "passed": False, "network_attempted": False}
    try:
        if args.mode == "check":
            report = configuration_report()
            code = 0 if report["cloud_ready"] else 2
        elif args.mode == "discover":
            checks = _discovery_checks()
            if not all(checks.values()):
                report = {
                    "mode": "discover",
                    "passed": False,
                    "checks": checks,
                    "network_attempted": False,
                    "error": "Credentials missing; configure HUAWEICLOUD_ACCESS_KEY and "
                    "HUAWEICLOUD_SECRET_KEY first.",
                }
                code = 2
            else:
                from mcp_huaweicloud_rds_supabase_mgr.service.discovery import discover

                report = asyncio.run(discover(probe=args.probe))
                code = 0 if report.get("passed") else 1
        elif args.mode == "readonly" and not args.allow_cloud_read:
            report["error"] = (
                "Cloud reads require --allow-cloud-read and an authorized test identity."
            )
            code = 2
        elif args.mode == "readonly" and not configuration_report()["cloud_ready"]:
            report["error"] = "Configuration incomplete; run check first."
            code = 2
        else:
            # Conservative on connection failures: a cloud read may already have run.
            report["network_attempted"] = args.mode == "readonly"
            report = asyncio.run(protocol_report(args.mode, args.application_id, args.job_id))
            code = 0 if report["passed"] else 1
    except Exception:
        report["error"] = (
            "Diagnostic failed; inspect the local installation and service configuration."
        )
        code = 1
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
