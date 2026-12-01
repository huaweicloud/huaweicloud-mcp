# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""SDK Core signed transport for confirmed contracts, not generated Supabase models."""

import asyncio
import hashlib
import json
import logging
import os
from typing import ClassVar
from urllib.parse import urlsplit

from huaweicloud_mcp_core.errors import McpToolError
from huaweicloudsdkcore.auth.credentials import BasicCredentials
from huaweicloudsdkcore.client import Client, ClientBuilder
from huaweicloudsdkcore.exceptions.exceptions import ServiceResponseException
from huaweicloudsdkcore.http.http_config import HttpConfig
from huaweicloudsdkcore.sdk_response import SdkResponse

from mcp_huaweicloud_rds_supabase_mgr.client.endpoints import (
    error_detail,
    resolve_endpoint,
    resolve_project,
    segment,
)
from mcp_huaweicloud_rds_supabase_mgr.failures import RecoveryError, http_failure


class QuietSdkClient(Client):
    @classmethod
    def _init_logger(cls):
        # Isolated logger: SDK transport exceptions can contain resource URLs.
        # Tool-level sanitized recovery and shared audit remain available.
        logger = logging.Logger("supabase-sdk-transport")
        logger.addHandler(logging.NullHandler())
        logger.propagate = False
        return logger


class WireResponse(SdkResponse):
    openapi_types: ClassVar[dict] = {}
    attribute_map: ClassVar[dict] = {}


class SdkCoreClient:
    def __init__(
        self,
        endpoint=None,
        project=None,
        ak=None,
        sk=None,
        security_token=None,
        allow_loopback=False,
    ):
        self.endpoint = resolve_endpoint(endpoint)
        self.project = resolve_project(project)
        self._ak = ak if ak is not None else os.getenv("HUAWEICLOUD_ACCESS_KEY", "")
        self._sk = sk if sk is not None else os.getenv("HUAWEICLOUD_SECRET_KEY", "")
        self._security_token = (
            security_token
            if security_token is not None
            else os.getenv("HUAWEICLOUD_SECURITY_TOKEN", "")
        )
        self.allow_loopback = allow_loopback
        # Existing plan interface binds this opaque identity snapshot, never the raw secrets.
        self.token = hashlib.sha256(
            json.dumps(["sdk_core", self._ak, self._sk, self._security_token]).encode()
        ).hexdigest()

    async def request(self, method, path, body=None, query=None, headers=None):
        return await asyncio.to_thread(self._request, method, path, body, query, headers)

    def _request(self, method, path, body, query, headers):
        sdk = None
        try:
            self._ensure_project()
            self._require_verified_origin()
            self._require_valid_credentials()
            route, project_id = self._resolve_route(path)
            sdk = self._build_sdk(project_id)
            request_headers = {"Content-Type": "application/json"}
            if headers:
                request_headers.update(headers)
            response = sdk.do_http_request(
                method,
                route,
                query_params=list((query or {}).items()),
                header_params=request_headers,
                body=body,
                response_type=WireResponse,
            )
            return self._decode_response(response)
        except McpToolError:
            raise
        except ServiceResponseException as exc:
            # SDK-raised service errors carry error_code/error_msg/request_id;
            # pass them through for diagnosis instead of a bare status code.
            detail = {
                k: str(v)[:300]
                for k, v in (
                    ("error_code", exc.error_code),
                    ("error_msg", exc.error_msg),
                    ("request_id", exc.request_id),
                )
                if v
            }
            raise http_failure(exc.status_code, detail) from None
        except Exception as exc:
            raise RecoveryError(
                "MCP_SDK_ERROR",
                f"SDK request failed: {type(exc).__name__}: {str(exc)[:200]}",
                "network_or_response",
                "Check network reachability and TLS trust (a proxy intercepting"
                " Huawei Cloud domains needs NO_PROXY or REQUESTS_CA_BUNDLE),"
                " then verify SDK configuration and response contract.",
            ) from None
        finally:
            if sdk is not None:
                sdk.close()

    def _ensure_project(self):
        if not self.project:
            # First use: discover via IAM when neither env var carried a project.
            from mcp_huaweicloud_rds_supabase_mgr.client.endpoints import ensure_project

            self.project = ensure_project(self.project)

    def _require_verified_origin(self):
        url = urlsplit(self.endpoint)
        local = self.allow_loopback and url.hostname in ("127.0.0.1", "localhost")
        if (
            not url.hostname
            or url.username
            or url.password
            or url.query
            or url.fragment
            or url.path not in ("", "/")
            or not (url.scheme == "https" or (local and url.scheme == "http"))
        ):
            raise McpToolError(
                "MCP_INVALID_ARGS",
                "Configure a verified HTTPS service origin",
                hint="Set HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_ENDPOINT explicitly, or set HUAWEICLOUD_REGION so the standard RDS origin can be derived.",
            )

    def _require_valid_credentials(self):
        if (
            not self._ak
            or not self._sk
            or any(c in v for v in (self._ak, self._sk, self._security_token) for c in ("\r", "\n"))
        ):
            raise McpToolError("MCP_PERMISSION_DENIED", "Missing or invalid SDK credentials")

    def _resolve_route(self, path):
        # Project-scoped signing only for service paths carrying the placeholder;
        # placeholder-free paths (e.g. IAM global queries) sign at domain scope.
        route = path.replace("{project}", segment(self.project)) if "{project}" in path else path
        project_id = segment(self.project) if "{project}" in path else (self.project or None)
        return route, project_id

    def _build_sdk(self, project_id):
        credentials = BasicCredentials(self._ak, self._sk, project_id)
        if self._security_token:
            credentials.with_security_token(self._security_token)
        config = HttpConfig(timeout=(10, 30), retry_times=0, allow_redirects=False)
        return (
            ClientBuilder(QuietSdkClient)
            .with_credentials(credentials)
            .with_endpoint(self.endpoint)
            .with_http_config(config)
            .build()
        )

    def _decode_response(self, response):
        if not 200 <= response.status_code < 300:
            # Surface the backend error body instead of dropping it: the agent
            # needs error_code/error_msg to repair the request.
            raise http_failure(response.status_code, error_detail(response.raw_content))
        raw = response.raw_content or b"{}"
        if len(raw) > 1048576:
            raise ValueError("response size")
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("response shape")
        return response.status_code, data


def configured_client():
    """The SDK Core signed transport is the one and only backend channel."""
    return SdkCoreClient()
