# Copyright (c) 2026 Huawei Technologies Co., Ltd.
# SPDX-License-Identifier: MIT

"""Native VPC v3 security-group operations via KooCLI; ledger and response contracts unchanged."""

import contextlib
import ipaddress
import re
import uuid

from huaweicloud_mcp_core.errors import McpToolError
from huaweicloud_mcp_core.guardrails import assert_not_protected

from mcp_huaweicloud_rds_supabase_mgr.client.koocli import KoocliClient
from mcp_huaweicloud_rds_supabase_mgr.failures import RecoveryError
from mcp_huaweicloud_rds_supabase_mgr.service.operations import safe
from mcp_huaweicloud_rds_supabase_mgr.service.plans import PlanStore, fingerprint

ROOT = "/v3/{project}/vpc/"
DIRECTIONS = ("ingress", "egress")
PROTOCOLS = ("tcp", "udp")
DEDICATED_TAGS = {("AUTO_CREATE", "true"), ("USE_FOR", "Supabase")}


def _carries_dedicated_tags(group):
    tags = group.get("tags")
    if not isinstance(tags, list):
        return False
    present = {
        (tag.get("key"), tag.get("value")) for tag in tags if isinstance(tag, dict)
    }
    return present >= DEDICATED_TAGS


def _rule_matches(rule, direction, protocol, port, source):
    if not isinstance(rule, dict):
        return False
    if rule.get("direction") != direction or rule.get("protocol") != protocol:
        return False
    ranged = rule.get("port_range_min") == port and rule.get("port_range_max") == port
    if str(rule.get("multiport") or "") != str(port) and not ranged:
        return False
    if rule.get("remote_ip_prefix") != str(source):
        return False
    return rule.get("ethertype") == ("IPv4" if source.version == 4 else "IPv6")


def identifier(value):
    try:
        if not isinstance(value, str) or str(uuid.UUID(value)) != value:
            raise ValueError()
    except (ValueError, AttributeError):
        raise McpToolError(
            "MCP_INVALID_ARGS", "A canonical VPC resource UUID is required"
        ) from None
    return value


class Network:
    """Security-group requests run through KooCLI (hcloud); the RDS origin does not serve the VPC API."""

    def __init__(self, koocli=None, plans=None, ledger=None):
        self.koocli = koocli or KoocliClient()
        self.plans = plans or PlanStore()
        self.ledger = ledger  # None disables resource-ledger recording (tests / embedded use)

    def intent_digest(self, method, path, body):
        return fingerprint(
            {
                "endpoint": "hcloud:" + self.koocli.region,
                "credential": self.koocli.token,
                "method": method,
                "path": path,
                "body": body,
            }
        )

    async def list_groups(self, limit=10, marker=None):
        if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 100:
            raise McpToolError("MCP_INVALID_ARGS", "Use limit 1-100")
        params = {"limit": limit}
        if marker is not None:
            params["marker"] = identifier(marker)
        data = await self.koocli.call("VPC", "ListSecurityGroups/v3", params)
        return {
            "data": safe(data),
            "note": "One bounded page; follow the service pagination marker.",
        }

    async def show_group(self, group_id):
        group = await self._read_group(group_id)
        return {"data": safe(group)}

    async def create_group(self, name, description=None, confirm=False, plan_id=None):
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", name):
            raise McpToolError(
                "MCP_INVALID_ARGS",
                "Use a 1-64 character ASCII group name with letters, digits, underscore, dot or hyphen",
            )
        if description is not None and (
            not isinstance(description, str)
            or len(description) > 255
            or "<" in description
            or ">" in description
        ):
            raise McpToolError(
                "MCP_INVALID_ARGS",
                "Use a description of at most 255 characters without angle brackets",
            )
        body = {
            "security_group": {
                "name": name,
                "tags": [
                    {"key": "AUTO_CREATE", "value": "true"},
                    {"key": "USE_FOR", "value": "Supabase"},
                ],
            }
        }
        if description is not None:
            body["security_group"]["description"] = description
        return await self._change(
            "POST",
            "security-groups",
            "CreateSecurityGroup/v3",
            body,
            body,
            confirm,
            plan_id,
            "security_group",
        )

    async def add_rule(
        self,
        group_id,
        source_cidr,
        port=8443,
        direction="ingress",
        protocol="tcp",
        confirm=False,
        plan_id=None,
    ):
        if direction not in DIRECTIONS or protocol not in PROTOCOLS:
            raise McpToolError(
                "MCP_INVALID_ARGS",
                "direction must be ingress or egress; protocol must be tcp or udp",
            )
        identifier(group_id)
        try:
            source = ipaddress.ip_network(source_cidr, strict=True)
            if (
                source.prefixlen == 0
                or not isinstance(port, int)
                or isinstance(port, bool)
                or not 1 <= port <= 65535
            ):
                raise ValueError()
        except (ValueError, TypeError):
            raise McpToolError(
                "MCP_INVALID_ARGS",
                "Specify a bounded canonical CIDR and port 1-65535; world-wide rules are unsupported",
            ) from None
        rule = {
            "security_group_id": group_id,
            "direction": direction,
            "ethertype": "IPv4" if source.version == 4 else "IPv6",
            "protocol": protocol,
            "multiport": str(port),
            "remote_ip_prefix": str(source),
            "action": "allow",
            "priority": 1,
        }
        params = {"security_group_rule": rule}
        return await self._change(
            "POST",
            "security-group-rules",
            "CreateSecurityGroupRule/v3",
            {"security_group_rule": rule},
            params,
            confirm,
            plan_id,
            "security_group_rule",
            group_id,
        )

    async def delete_rule(self, group_id, rule_id, confirm=False, plan_id=None):
        identifier(group_id)
        identifier(rule_id)
        params = {"security_group_rule_id": rule_id}
        return await self._change(
            "DELETE",
            "security-group-rules/" + rule_id,
            "DeleteSecurityGroupRule/v3",
            None,
            params,
            confirm,
            plan_id,
            None,
            group_id,
            rule_id,
        )

    async def delete_group(self, group_id, confirm=False, plan_id=None):
        identifier(group_id)
        params = {"security_group_id": group_id}
        return await self._change(
            "DELETE",
            "security-groups/" + group_id,
            "DeleteSecurityGroup/v3",
            None,
            params,
            confirm,
            plan_id,
            None,
            group_id,
            None,
            [
                "Deleting removes every rule in the group at once; the backend rejects groups still referenced by instances or NICs - verify nothing uses it first.",
                "Only groups created by this flow (AUTO_CREATE=true, USE_FOR=Supabase tags) can be deleted here; the tag check blocks every other group.",
            ],
            require_managed_tags=True,
        )

    def _tag_pairs(self, group):
        tags = group.get("tags")
        if isinstance(tags, dict):
            return {str(k): str(v) for k, v in tags.items()}
        pairs = {}
        if isinstance(tags, list):
            for item in tags:
                if isinstance(item, dict) and "key" in item:
                    pairs[str(item["key"])] = str(item.get("value"))
        return pairs

    def _assert_flow_created(self, group):
        pairs = self._tag_pairs(group)
        if pairs.get("AUTO_CREATE") != "true" or pairs.get("USE_FOR") != "Supabase":
            raise McpToolError(
                "MCP_GUARDRAIL_BLOCKED",
                "Security group is not marked as auto-created for Supabase",
                hint="This tool only deletes groups created by this flow (AUTO_CREATE=true, USE_FOR=Supabase tags). "
                "Delete other groups from the console after manual review.",
            )

    async def _read_group(self, group_id):
        identifier(group_id)
        data = await self.koocli.call(
            "VPC", "ShowSecurityGroup/v3", {"security_group_id": group_id}
        )
        group = data.get("security_group") if isinstance(data, dict) else None
        if (
            isinstance(group, dict)
            and isinstance(data.get("security_group_rules"), list)
            and "security_group_rules" not in group
        ):
            group = {**group, "security_group_rules": data["security_group_rules"]}
        if not isinstance(group, dict) or group.get("id") != group_id:
            raise McpToolError("MCP_SDK_ERROR", "Security group identity not verified")
        return group

    async def _change(
        self,
        method,
        suffix,
        operation,
        body,
        params,
        confirm,
        plan_id,
        result_key,
        group_id=None,
        rule_id=None,
        extra_warnings=None,
        require_managed_tags=False,
    ):
        path = ROOT + suffix
        # Bind the selected parent even for DELETE whose command only carries the rule ID.
        digest = self.intent_digest(method, path, {"request": body, "group_id": group_id})
        warnings = [
            "Shared security-group changes affect every associated resource; verify the association inventory before confirming.",
            "Creating a group does not attach it to an application or open port 8443.",
        ]
        if extra_warnings:
            warnings.extend(extra_warnings)
        notices = {"warnings": warnings, "completion_verified": False}
        if not confirm:
            return {
                "status": "confirmation_required",
                "execution": "not_executed",
                "changes": body,
                "group_id": group_id,
                "resource_path": path,
                **notices,
                **self.plans.issue(digest),
            }
        if group_id:
            await self._verify_change_target(group_id, rule_id, method, body, require_managed_tags)
        return await self._submit_change(
            method, operation, params, result_key, group_id, rule_id, plan_id, digest, notices
        )

    async def _verify_change_target(self, group_id, rule_id, method, body, require_managed_tags):
        group = await self._read_group(group_id)
        if require_managed_tags:
            self._assert_flow_created(group)
        assert_not_protected(group)
        rules = group.get("security_group_rules")
        if rule_id and (
            not isinstance(rules, list)
            or not any(
                isinstance(r, dict)
                and r.get("id") == rule_id
                and r.get("security_group_id") == group_id
                for r in rules
            )
        ):
            raise McpToolError("MCP_GUARDRAIL_BLOCKED", "Rule ownership not verified")
        if method == "POST":
            requested = body["security_group_rule"]
            if not isinstance(rules, list):
                raise McpToolError(
                    "MCP_GUARDRAIL_BLOCKED", "Existing rules must be read before adding rules"
                )
            if any(
                isinstance(r, dict)
                and all(r.get(k) == v for k, v in requested.items() if k != "security_group_id")
                for r in rules
            ):
                raise McpToolError("MCP_GUARDRAIL_BLOCKED", "An identical rule already exists")

    async def _submit_change(
        self, method, operation, params, result_key, group_id, rule_id, plan_id, digest, notices
    ):
        self.plans.claim(plan_id, digest)
        try:
            data = await self.koocli.call("VPC", operation, params)
            resource_id = rule_id or group_id
            if method == "DELETE":
                if group_id and self.ledger is not None:
                    with contextlib.suppress(Exception):
                        self.ledger.cleaned("security_group", group_id)
            else:
                record = data.get(result_key) if isinstance(data, dict) else None
                if not isinstance(record, dict):
                    raise ValueError()
                resource_id = identifier(record.get("id"))
                if group_id and record.get("security_group_id") != group_id:
                    raise ValueError()
            self.plans.finish(plan_id, "accepted")
            return {
                "status": "applied",
                "resource_id": resource_id,
                "plan_id": plan_id,
                **notices,
                "follow_up": "Read the resource and verify application connectivity. No RDS job is created. This ledger record remains non-replayable.",
            }
        except BaseException:
            self.plans.finish(plan_id, "unknown")
            raise RecoveryError(
                "MCP_SDK_ERROR",
                "VPC write result unknown",
                "submission_unknown",
                "Inspect the plan and VPC resource; never blindly repeat a write.",
                plan_id,
            ) from None

    async def verify_group_deletable(self, group_id):
        """Guard-only check for the batch cleanup: the group exists, carries the
        managed tags and is not on the protection list."""
        group = await self._read_group(group_id)
        self._assert_flow_created(group)
        assert_not_protected(group)
        return {"group_id": group_id}

    async def delete_group_now(self, group_id):
        """Direct tagged-group deletion for the one-click batch cleanup: the same
        gates as delete_group without the plan ledger (the batch owns one plan for
        all its items); marks the resource ledger when injected."""
        await self.verify_group_deletable(group_id)
        await self.koocli.call("VPC", "DeleteSecurityGroup/v3", {"security_group_id": group_id})
        if self.ledger is not None:
            with contextlib.suppress(Exception):
                self.ledger.cleaned("security_group", group_id)
        return {"group_id": group_id, "deleted": True}

    async def create_group_now(self, name, description):
        """Create a tagged dedicated group directly (no preview/gates) for orchestrated flows."""
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", name):
            raise McpToolError(
                "MCP_INVALID_ARGS",
                "Use a 1-64 character ASCII group name with letters, digits, underscore, dot or hyphen",
            )
        if description is not None and (
            not isinstance(description, str)
            or len(description) > 255
            or "<" in description
            or ">" in description
        ):
            raise McpToolError(
                "MCP_INVALID_ARGS",
                "Use a description of at most 255 characters without angle brackets",
            )
        body = {
            "security_group": {
                "name": name,
                "tags": [
                    {"key": "AUTO_CREATE", "value": "true"},
                    {"key": "USE_FOR", "value": "Supabase"},
                ],
            }
        }
        if description is not None:
            body["security_group"]["description"] = description
        data = await self.koocli.call("VPC", "CreateSecurityGroup/v3", body)
        group = data.get("security_group") if isinstance(data, dict) else None
        if not isinstance(group, dict):
            raise McpToolError("MCP_SDK_ERROR", "CreateSecurityGroup/v3 returned no security_group")
        return group

    async def ensure_dedicated_group(self, name, description):
        """Reuse a matching dedicated group (exact name + both flow tags) when one
        exists, else create it — a creation retry after a failed attempt must not
        leak a second tagged orphan next to the one the failed attempt left."""
        existing = await self._find_dedicated_group(name)
        if existing is not None:
            return existing
        return await self.create_group_now(name, description)

    async def _find_dedicated_group(self, name):
        # Bounded inventory scan (10 pages x 100): VPC group names are not unique,
        # so the AUTO_CREATE/USE_FOR tag pair is the discriminator for this flow.
        marker = None
        for _ in range(10):
            params = {"limit": 100}
            if marker is not None:
                params["marker"] = marker
            data = await self.koocli.call("VPC", "ListSecurityGroups/v3", params)
            groups = data.get("security_groups") if isinstance(data, dict) else None
            if not isinstance(groups, list):
                return None
            for group in groups:
                if (
                    isinstance(group, dict)
                    and group.get("name") == name
                    and _carries_dedicated_tags(group)
                ):
                    return group
            page = data.get("page_info") if isinstance(data, dict) else None
            marker = page.get("next_marker") if isinstance(page, dict) else None
            if not marker:
                return None
        return None

    async def rule_exists(self, group_id, source_cidr, port, direction="ingress", protocol="tcp"):
        """Idempotency probe for orchestrated rule adds; best-effort False on read failure."""
        try:
            source = ipaddress.ip_network(source_cidr, strict=True)
            group = await self._read_group(group_id)
        except (ValueError, TypeError, McpToolError):
            return False
        rules = group.get("security_group_rules")
        if not isinstance(rules, list):
            return False
        return any(_rule_matches(rule, direction, protocol, port, source) for rule in rules)

    async def add_rule_now(self, group_id, source_cidr, port, direction="ingress", protocol="tcp"):
        """Add one bounded rule directly (no preview/gates); rejects /0 like add_rule."""
        if direction not in DIRECTIONS or protocol not in PROTOCOLS:
            raise McpToolError(
                "MCP_INVALID_ARGS",
                "direction must be ingress or egress; protocol must be tcp or udp",
            )
        identifier(group_id)
        try:
            source = ipaddress.ip_network(source_cidr, strict=True)
            if (
                source.prefixlen == 0
                or not isinstance(port, int)
                or isinstance(port, bool)
                or not 1 <= port <= 65535
            ):
                raise ValueError()
        except (ValueError, TypeError):
            raise McpToolError(
                "MCP_INVALID_ARGS",
                "Specify a bounded canonical CIDR and port 1-65535; world-wide rules are unsupported",
            ) from None
        if await self.rule_exists(group_id, source_cidr, port, direction, protocol):
            # Idempotent retries: a reused group may already carry the rule from a
            # failed earlier attempt — acknowledge instead of duplicating it.
            return {
                "direction": direction,
                "protocol": protocol,
                "multiport": str(port),
                "remote_ip_prefix": str(source),
                "created": False,
                "note": "规则已存在，跳过重复添加（重试幂等）",
            }
        rule = {
            "security_group_id": group_id,
            "direction": direction,
            "ethertype": "IPv4" if source.version == 4 else "IPv6",
            "protocol": protocol,
            "multiport": str(port),
            "remote_ip_prefix": str(source),
            "action": "allow",
            "priority": 1,
        }
        data = await self.koocli.call(
            "VPC", "CreateSecurityGroupRule/v3", {"security_group_rule": rule}
        )
        record = data.get("security_group_rule") if isinstance(data, dict) else None
        return record if isinstance(record, dict) else {}
