# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""KooCLI (hcloud) subprocess channel for native VPC operations the RDS origin does not serve.

Invocation contract follows Huawei Cloud's own huaweicloud-devkit runner: global
flags position-free, credentials injected per command from this server's
canonical environment, project resolution left to KooCLI (region default
project; a sub-project deployment must configure the hcloud profile because
KooCLI does not take cli-project-id per command).
"""

import asyncio
import hashlib
import json
import os
import re
import shutil

from huaweicloud_mcp_core.errors import McpToolError

from mcp_huaweicloud_rds_supabase_mgr.client.endpoints import error_detail

PRIVACY_SIGNATURES = ("同意并继续使用", "[USE_ERROR]您输入的是无效字符")

# The embedded obsutil exit code is not authoritative (verified live): `mb`
# prints a success line with a request id yet exits 6, and `stat` surfaces API
# errors with exit 0. OBS verdicts therefore come from output text first.
_OBS_ERROR_LINE = re.compile(r"^\s*Error\b", re.MULTILINE)
_OBS_HINT = (
    "Verify the OBS bucket name, credentials and region; see `hcloud OBS <cmd> --help`. "
    "The embedded obsutil exit code is not authoritative — verdicts come from output text."
)


def locate_binary():
    override = os.getenv("HCLOUD_BIN", "")
    if override:
        return override if os.path.isfile(override) and os.access(override, os.X_OK) else None
    home = os.path.expanduser("~")
    for candidate in (
        os.path.join(home, ".local", "bin", "hcloud"),
        "/usr/local/bin/hcloud",
        os.path.join(home, "hcloud", "hcloud.exe"),
    ):
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate
    return shutil.which("hcloud")


def region_from_env():
    region = os.getenv("HUAWEICLOUD_REGION", "")
    if region:
        return region
    match = re.search(
        r"([a-z]{2,4}-[a-z]+-\d+)", os.getenv("HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_ENDPOINT", "")
    )
    return match.group(1) if match else ""


def flatten_params(params):
    flags = []

    def walk(prefix, value):
        if isinstance(value, dict):
            for sub, item in value.items():
                walk(f"{prefix}.{sub}" if prefix else sub, item)
        elif isinstance(value, (list, tuple)):
            for index, item in enumerate(value, start=1):
                walk(f"{prefix}.{index}", item)
        else:
            flags.append(f"--{prefix}={value}")

    walk("", params or {})
    return flags


def parse_payload(text):
    text = text.strip()
    if not text:
        return {}
    start = text.find("{")
    if start < 0:
        # KooCLI reports unsupported operations as exit code 0 with a
        # [USE_ERROR] line on stdout - surface that text instead of a
        # generic "no JSON" message.
        if "[USE_ERROR]" in text:
            # Keep the full block, not just the first line: KooCLI prints
            # follow-up lines such as the supported-region list or the usable
            # operation list, and cutting them hides exactly the information
            # needed to self-diagnose.
            lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
            message = " ".join(lines)[:600]
            hint = "Check the parameter values and region support against the message above; run `hcloud <Service> --help` for parameter constraints."
            raise McpToolError("MCP_CLI_ERROR", message, hint=hint)
        raise McpToolError("MCP_CLI_ERROR", "KooCLI returned no JSON payload")
    for candidate in (text[start:], text[start : text.rfind("}") + 1]):
        try:
            data = json.loads(candidate)
        except ValueError:
            continue
        if isinstance(data, dict):
            return data
    raise McpToolError("MCP_CLI_ERROR", "KooCLI returned an unparseable payload")


class KoocliClient:
    def __init__(self, binary=None, region=None, ak=None, sk=None, security_token=None, timeout=60):
        self.binary = binary if binary is not None else locate_binary()
        self.region = region if region is not None else region_from_env()
        self._ak = ak if ak is not None else os.getenv("HUAWEICLOUD_ACCESS_KEY", "")
        self._sk = sk if sk is not None else os.getenv("HUAWEICLOUD_SECRET_KEY", "")
        self._security_token = (
            security_token
            if security_token is not None
            else os.getenv("HUAWEICLOUD_SECURITY_TOKEN", "")
        )
        self.timeout = timeout
        self.token = hashlib.sha256(
            json.dumps(["koocli", self._ak, self._sk, self._security_token, self.region]).encode()
        ).hexdigest()

    def argv(self, service, operation, params=None):
        if not self.binary:
            raise McpToolError(
                "MCP_CLI_MISSING",
                "KooCLI (hcloud) is not available",
                hint="Install KooCLI per the skill INSTALL.md section 4, or point HCLOUD_BIN at the binary.",
            )
        argv = [self.binary, service, operation, *flatten_params(params)]
        if self.region:
            argv.append(f"--cli-region={self.region}")
        if self._ak and self._sk:
            argv.append(f"--cli-access-key={self._ak}")
            argv.append(f"--cli-secret-key={self._sk}")
            if self._security_token:
                argv.append(f"--cli-security-token={self._security_token}")
        return argv

    async def call(self, service, operation, params=None):
        argv = self.argv(service, operation, params)
        try:
            process = await asyncio.create_subprocess_exec(
                *argv,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                stdin=asyncio.subprocess.DEVNULL,
            )
        except (FileNotFoundError, PermissionError):
            raise McpToolError(
                "MCP_CLI_MISSING",
                "KooCLI (hcloud) is not executable",
                hint="Install KooCLI per the skill INSTALL.md section 4, or point HCLOUD_BIN at the binary.",
            ) from None
        try:
            stdout, stderr = await asyncio.wait_for(process.communicate(), self.timeout)
        except asyncio.TimeoutError:
            process.kill()
            await process.wait()
            raise McpToolError(
                "MCP_CLI_TIMEOUT",
                f"KooCLI {operation} timed out after {self.timeout}s",
                hint="A timed-out call may still have been applied; reconcile the resource state before retrying.",
            ) from None
        if process.returncode != 0:
            self._raise_failure(
                operation,
                process.returncode,
                (stdout or b"").decode("utf-8", "replace")
                + (stderr or b"").decode("utf-8", "replace"),
            )
        return parse_payload((stdout or b"").decode("utf-8", "replace"))

    async def obs(self, operation, args=None, flags=None, region=None):
        """obsutil-style commands (hcloud OBS <cmd>): positional cloud_url args, -x=y
        flags and plain-text output - unlike the JSON-API services. The optional region
        overrides the endpoint for bucket-local probes (buckets in other regions)."""
        if not self.binary:
            raise McpToolError(
                "MCP_CLI_MISSING",
                "KooCLI (hcloud) is not available",
                hint="Install KooCLI per the skill INSTALL.md section 4, or point HCLOUD_BIN at the binary.",
            )
        # The embedded obsutil accepts only its own credential flags (-i/-k/-t) and an
        # explicit endpoint (-e); the JSON-API --cli-* flags are rejected here (exit 3
        # with the command usage, verified live).
        argv = [self.binary, "OBS", operation, *(args or []), *(flags or [])]
        if self._ak and self._sk:
            argv.append(f"-i={self._ak}")
            argv.append(f"-k={self._sk}")
            if self._security_token:
                argv.append(f"-t={self._security_token}")
        endpoint_region = region or self.region
        if endpoint_region:
            argv.append(f"-e=obs.{endpoint_region}.myhuaweicloud.com")
        try:
            process = await asyncio.create_subprocess_exec(
                *argv,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                stdin=asyncio.subprocess.DEVNULL,
            )
        except (FileNotFoundError, PermissionError):
            raise McpToolError(
                "MCP_CLI_MISSING",
                "KooCLI (hcloud) is not executable",
                hint="Install KooCLI per the skill INSTALL.md section 4, or point HCLOUD_BIN at the binary.",
            ) from None
        try:
            stdout, stderr = await asyncio.wait_for(process.communicate(), self.timeout)
        except asyncio.TimeoutError:
            process.kill()
            await process.wait()
            raise McpToolError(
                "MCP_CLI_TIMEOUT",
                f"KooCLI {operation} timed out after {self.timeout}s",
                hint="A timed-out call may still have been applied; reconcile the resource state before retrying.",
            ) from None
        text = (stdout or b"").decode("utf-8", "replace") + (stderr or b"").decode(
            "utf-8", "replace"
        )
        if _OBS_ERROR_LINE.search(text):
            self._raise_failure(operation, process.returncode, text, hint=_OBS_HINT)
        if process.returncode != 0 and "successfully" not in text:
            self._raise_failure(operation, process.returncode, text, hint=_OBS_HINT)
        return (stdout or b"").decode("utf-8", "replace").strip()

    def _raise_failure(self, operation, returncode, text, hint=None):
        if any(signature in text for signature in PRIVACY_SIGNATURES):
            raise McpToolError(
                "MCP_CLI_BLOCKED",
                "KooCLI first-run privacy agreement has not been accepted",
                hint="Run `hcloud version` in a terminal and accept the agreement once (y), then retry.",
            )
        detail = error_detail(text[text.find("{") :]) if "{" in text else None
        message = f"KooCLI {operation} failed with exit code {returncode}"
        if detail:
            message += " (backend: " + ", ".join(f"{k}={v}" for k, v in detail.items()) + ")"
        else:
            snippet = " ".join(text.split())[:200]
            if snippet:
                message += f": {snippet}"
        raise McpToolError(
            "MCP_CLI_ERROR",
            message,
            hint=hint
            or "Verify the parameters with `hcloud VPC <Operation> --help`, check credentials and region, then retry.",
        )
