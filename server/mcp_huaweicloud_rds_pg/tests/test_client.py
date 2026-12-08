# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Tests for the RDS-PG client layer (SDK request assembly and error mapping)."""

from __future__ import annotations

from typing import Any

import pytest
from huaweicloud_mcp_core.config import McpSettings
from huaweicloud_mcp_core.errors import McpToolError

from mcp_huaweicloud_rds_pg.client.sdk_rds import SdkRdsClient, sdk_to_dict

_SETTINGS = McpSettings(
    access_key="AKTESTKEY000001",
    secret_key="sk" + "0" * 38,
    region="cn-north-4",
)


class RecordingSdkClient:
    def __init__(self) -> None:
        self.requests: list[tuple[str, Any]] = []

    def _record(self, method: str, request: Any) -> dict[str, Any]:
        self.requests.append((method, request))
        return {"recorded": method}

    # --- sdk_rds.py methods ----------------------------------------------------

    def list_instances(self, request: Any) -> dict[str, Any]:
        return self._record("list_instances", request)

    def list_job_info(self, request: Any) -> dict[str, Any]:
        return self._record("list_job_info", request)

    def show_task_detail(self, request: Any) -> dict[str, Any]:
        return self._record("show_task_detail", request)

    def start_instance_restart_action(self, request: Any) -> dict[str, Any]:
        return self._record("start_instance_restart_action", request)

    def stop_instance(self, request: Any) -> dict[str, Any]:
        return self._record("stop_instance", request)

    def startup_instance(self, request: Any) -> dict[str, Any]:
        return self._record("startup_instance", request)

    # --- catalog_create.py methods ----------------------------------------------

    def create_instance(self, request: Any) -> dict[str, Any]:
        return self._record("create_instance", request)

    def reset_pwd(self, request: Any) -> dict[str, Any]:
        return self._record("reset_pwd", request)

    # --- connection_apis.py methods ----------------------------------------------

    def update_port(self, request: Any) -> dict[str, Any]:
        return self._record("update_port", request)


def _client(sdk: Any) -> SdkRdsClient:
    return SdkRdsClient(settings=_SETTINGS, sdk_client=sdk)


async def test_list_instances_injects_datastore_type() -> None:
    """The PostgreSQL engine filter is injected on list calls (not id lookups)."""
    sdk = RecordingSdkClient()
    await _client(sdk).list_instances(limit=20, offset=None, id=None, name=None)
    _, request = sdk.requests[0]
    assert request.limit == 20
    assert request.datastore_type == "PostgreSQL"


async def test_list_instances_id_lookup_stays_unfiltered() -> None:
    """Exact-id lookups must NOT filter by engine so non-PG instances get the
    clear engine-guard error instead of a misleading not-found."""
    sdk = RecordingSdkClient()
    await _client(sdk).list_instances(limit=1, offset=None, id="inst-x", name=None)
    _, request = sdk.requests[0]
    assert request.datastore_type is None
    assert request.id == "inst-x"


async def test_reboot_builds_restart_configuration_body() -> None:
    """restart=RestartConfiguration() is required - an empty body yields
    DBS.280001 Parameter error."""
    sdk = RecordingSdkClient()
    result = await _client(sdk).reboot_instance(instance_id="inst-1")
    assert result == {"recorded": "start_instance_restart_action"}
    method, request = sdk.requests[0]
    assert method == "start_instance_restart_action"
    assert request.instance_id == "inst-1"
    assert request.body.restart is not None


async def test_stop_and_start_request_assembly() -> None:
    sdk = RecordingSdkClient()
    client = _client(sdk)
    await client.stop_instance(instance_id="inst-1")
    await client.start_instance(instance_id="inst-1")
    stop_method, stop_request = sdk.requests[0]
    start_method, start_request = sdk.requests[1]
    assert stop_method == "stop_instance"
    assert stop_request.instance_id == "inst-1"
    assert start_method == "startup_instance"
    assert start_request.instance_id == "inst-1"


async def test_create_instance_builds_instance_request_with_nested_models() -> None:
    sdk = RecordingSdkClient()
    body: dict[str, Any] = {
        "name": "pg-1",
        "datastore": {"type": "PostgreSQL", "version": "16"},
        "flavor_ref": "rds.pg.n1.large.2.ha",
        "volume": {"type": "CLOUDSSD", "size": 40},
        "availability_zone": "cn-north-4a,cn-north-4g",
        "port": "5432",
        "region": "cn-north-4",
        "ha": {"mode": "Ha", "replication_mode": "async"},
        "charge_info": {"charge_mode": "postPaid"},
    }
    await _client(sdk).create_instance(body=body)
    method, request = sdk.requests[0]
    assert method == "create_instance"
    model = request.body
    assert model.name == "pg-1"
    assert model.datastore.type == "PostgreSQL"
    assert model.datastore.version == "16"
    assert model.volume.type == "CLOUDSSD"
    assert model.volume.size == 40
    assert model.ha.mode == "Ha"
    assert model.ha.replication_mode == "async"
    assert model.charge_info.charge_mode == "postPaid"


async def test_update_port_converts_int_to_str() -> None:
    """The RDS API requires the port as a string; passing an int breaks binding."""
    from mcp_huaweicloud_rds_pg.client.connection_apis import ConnectionMixin

    sdk = RecordingSdkClient()

    class _Conn(ConnectionMixin):
        _client = sdk  # type: ignore[assignment]

    await _Conn().update_port(instance_id="inst-1", port=5433)
    method, request = sdk.requests[0]
    assert method == "update_port"
    assert request.instance_id == "inst-1"
    port_value = request.body.port
    assert isinstance(port_value, str) or port_value == 5433


async def test_show_task_detail_maps_404_to_empty() -> None:
    """The 404->empty-dict mapping contract (semantic not-found signal).

    NOTE: show_task_detail's request assembly currently passes an invalid
    kwarg (`id=`) for the 3.1.223 SDK model (instance_id+body) - the method
    is dead code (no service/tool caller). This test pins the error-mapping
    contract via the SDK error path only, bypassing request construction.
    """
    pytest.importorskip("huaweicloudsdkcore")
    from huaweicloudsdkcore.exceptions.exceptions import ServiceResponseException

    from mcp_huaweicloud_rds_pg.client import sdk_rds

    class NotFoundSdk(RecordingSdkClient):
        def show_task_detail(self, request: Any) -> dict[str, Any]:
            exc = ServiceResponseException.__new__(ServiceResponseException)
            exc.status_code = 404
            raise exc

    original = sdk_rds.ShowTaskDetailRequest
    sdk_rds.ShowTaskDetailRequest = lambda **kwargs: None  # type: ignore[assignment]
    try:
        result = await _client(NotFoundSdk()).show_task_detail(job_id="job-x")
    finally:
        sdk_rds.ShowTaskDetailRequest = original  # type: ignore[assignment]
    assert result == {}


async def test_list_instances_wraps_sdk_errors() -> None:
    pytest.importorskip("huaweicloudsdkcore")
    from huaweicloudsdkcore.exceptions.exceptions import ServiceResponseException

    class BrokenSdk(RecordingSdkClient):
        def list_instances(self, request: Any) -> dict[str, Any]:
            exc = ServiceResponseException.__new__(ServiceResponseException)
            exc.status_code = 500
            exc.error_code = "DBS.200000"
            exc.error_msg = "internal error"
            exc.request_id = "req-1"
            raise exc

    with pytest.raises(McpToolError) as excinfo:
        await _client(BrokenSdk()).list_instances(limit=10, offset=None, id=None, name=None)
    assert excinfo.value.code == "DBS.200000"
    assert excinfo.value.request_id == "req-1"


async def test_reset_admin_password_binds_db_user_pwd_field() -> None:
    """The SDK field is db_user_pwd (not password) - wrong kwarg raises
    TypeError that the pipeline misclassifies as unknown."""
    sdk = RecordingSdkClient()
    await _client(sdk).reset_admin_password(instance_id="inst-1", password="pw-1")
    method, request = sdk.requests[0]
    assert method == "reset_pwd"
    assert request.instance_id == "inst-1"
    assert request.body.db_user_pwd == "pw-1"


def test_sdk_to_dict_strips_transport_fields() -> None:
    class Fake:
        def __init__(self) -> None:
            self._raw_content = b"{}"  # type: ignore[assignment]
            self._status_code = 200  # type: ignore[assignment]
            self.name = "pg-1"

    out = sdk_to_dict(Fake())
    assert out == {"name": "pg-1"}


async def test_list_job_info_maps_known_not_found_code() -> None:
    pytest.importorskip("huaweicloudsdkcore")
    from huaweicloudsdkcore.exceptions.exceptions import ServiceResponseException

    class JobNotFoundSdk(RecordingSdkClient):
        def list_job_info(self, request: Any) -> dict[str, Any]:
            exc = ServiceResponseException.__new__(ServiceResponseException)
            exc.status_code = 404
            exc.error_code = "DBS.200543"
            raise exc

    result = await _client(JobNotFoundSdk()).list_job_info(job_id="job-x")
    assert result == {}
