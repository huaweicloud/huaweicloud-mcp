# mcp-huaweicloud-rds-pg (RDS for PostgreSQL instance operations)

> **Language:** English | [中文](./README.md)

## Version

Package: `mcp-huaweicloud-rds-pg`; current version: `1.0.0`; Python `3.10+`; MCP Python SDK `>=2.0`.

Compatible with `huaweicloud-mcp-core` `>=1.0,<2`; installing this package automatically installs the core dependency and the RDS, VPC, EIP, EPS and CES Huawei Cloud SDKs.

## Overview

This service wraps the Huawei Cloud RDS for PostgreSQL management API as scenario-based MCP tools for Claude Code, Cursor and other MCP clients. It supports stdio and Streamable HTTP; both modes share the same tools, guardrails and output protocol. The current project manages PostgreSQL-engine instances only; requests targeting MySQL, SQL Server or other engines are rejected.

> Milestones: M1 instance lifecycle skeleton + two-stage pipeline; M2 creation
> orchestration / connection / backup / database accounts; M3 changes /
> monitoring / logs / parameters / extensions; M4/M4b network and EIP channels.

## Quick Start

Prepare Python 3.10+, [uv](https://docs.astral.sh/uv/) and Huawei Cloud AK/SK credentials with RDS read permission (least-privilege guidance in "IAM Permission Recommendations" below - read-only is enough to start). The package is not yet on PyPI; start from source in read-only mode:

```bash
export HUAWEICLOUD_ACCESS_KEY=<YOUR_AK>
export HUAWEICLOUD_SECRET_KEY=<YOUR_SK>
export HUAWEICLOUD_REGION=cn-north-4

git clone https://github.com/huaweicloud/huaweicloud-mcp.git
cd huaweicloud-mcp/server/mcp_huaweicloud_rds_pg
uv sync --frozen
HUAWEICLOUD_MCP_READ_ONLY=true uv run mcp-huaweicloud-rds-pg   # stdio, read-only
```

Generic stdio client configuration (Claude Code / Cursor / Claude Desktop, copy-paste ready):

```json
{
    "mcpServers": {
        "huaweicloud-rds-pg": {
            "command": "uv",
            "args": [
                "run",
                "--directory",
                "/absolute/path/to/huaweicloud-mcp/server/mcp_huaweicloud_rds_pg",
                "mcp-huaweicloud-rds-pg"
            ],
            "env": {
                "HUAWEICLOUD_ACCESS_KEY": "<YOUR_AK>",
                "HUAWEICLOUD_SECRET_KEY": "<YOUR_SK>",
                "HUAWEICLOUD_REGION": "cn-north-4",
                "HUAWEICLOUD_MCP_READ_ONLY": "true"
            }
        }
    }
}
```

Call `list_pg_instances` or `plan_pg_instance_creation` first to verify the region, the credential permissions and the automatic Project discovery - a single call checks all three. Full installation, credential configuration and remote (streamable-http) deployment are in "Usage Guide" and "Configuration" below.

## Category

Database / RDS

## Features

Main capabilities:

- Discover live creation baselines; plan, create, query, stop/start/reboot, resize, extend/reduce storage and switch HA.
- Manage connections and security: port, security group, pg_hba, intranet DNS name, SSL certificate.
- Create and query backups, manage backup policies; manage databases, schemas, users and privileges.
- Query CES metrics and create alarm rules; analyze slow SQL; view error and audit logs.
- Query and update instance parameters (pre-write safety chain), manage parameter templates; install and uninstall PG extensions.
- Discover and create VPC/subnet/security-group/enterprise projects; create EIPs and bind/unbind them to instances.
- Every write tool runs the preview/confirm two-stage pipeline; passwords only pass through a local request-file indirection.

## Available Tools (75, grouped)

> Tools follow `verb_object` naming; risk is declared per tool via @guard:
> READ / WRITE / DANGEROUS (two-stage + second defense line). API docs per
> group are searchable in the
> [RDS API Explorer](https://support.huaweicloud.com/api-rds/rds_04_0001.html)
> by each tool's underlying OpenAPI name; see the VPC/EPS/CES service API docs
> for those groups.

### Instance lifecycle (RDS API)

| Tool | Scenario | Risk |
|---|---|---|
| `list_pg_instances` | List instances, paginated (engine-filtered) | READ |
| `show_pg_instance` | Show single-instance detail | READ |
| `show_pg_instance_job` | Poll async job (optional server-side wait) | READ |
| `reboot_pg_instance` | Reboot instance | DANGEROUS |
| `stop_pg_instance` | Stop instance (postPaid only) | DANGEROUS |
| `start_pg_instance` | Start instance | DANGEROUS |

### Creation orchestration (RDS API)

| Tool | Scenario | Risk |
|---|---|---|
| `list_pg_flavors` | List flavors for a version | READ |
| `list_pg_datastores` | List available PG versions | READ |
| `list_pg_storage_types` | List available disk types | READ |
| `show_pg_quotas` | Show instance/resource quotas | READ |
| `plan_pg_instance_creation` | Build creation plan: baseline + checklist + steps | READ |
| `write_pg_secret_request` | Store password in a local 0600 file, return ref | WRITE |
| `create_pg_instance` | Create instance (billed from creation) | DANGEROUS |
| `reset_pg_admin_password` | Reset root password | WRITE |

### Connection (RDS API)

| Tool | Scenario | Risk |
|---|---|---|
| `show_pg_connection_info` | Show connection parameters (IP/port/HA) | READ |
| `download_pg_ssl_cert` | Get SSL certificate download link | READ |
| `change_pg_instance_port` | Change port (restarts DB) | DANGEROUS |
| `change_pg_security_group` | Swap security group | DANGEROUS |
| `show_pg_dns_name` | Show intranet DNS name status | READ |
| `create_pg_dns_name` | Enable intranet DNS | WRITE |
| `update_pg_dns_name` | Set custom domain name | WRITE |
| `list_pg_hba_conf` | List pg_hba rules | READ |
| `change_pg_hba_conf` | Modify pg_hba | WRITE |

### Backups (RDS API)

| Tool | Scenario | Risk |
|---|---|---|
| `show_pg_backup_policy` | Show backup policy | READ |
| `set_pg_backup_policy` | Set backup policy | WRITE |
| `create_pg_manual_backup` | Create manual backup | WRITE |
| `list_pg_backups` | List backups | READ |
| `show_pg_backup_download_link` | Get backup download link | READ |
| `list_pg_restore_times` | List restore windows (informational) | READ |

### Databases/accounts (RDS API)

| Tool | Scenario | Risk |
|---|---|---|
| `list_pg_databases` | List databases | READ |
| `create_pg_database` | Create database | WRITE |
| `list_pg_schemas` | List schemas | READ |
| `create_pg_schema` | Create schema | WRITE |
| `list_pg_db_users` | List users | READ |
| `create_pg_db_user` | Create user (password via ref) | WRITE |
| `set_pg_db_user_password` | Change user password (password via ref) | WRITE |
| `update_pg_db_user_comment` | Update user comment | WRITE |
| `grant_pg_db_privilege` | Grant privileges (ro/rw) | WRITE |

### Changes (RDS API)

| Tool | Scenario | Risk |
|---|---|---|
| `resize_pg_flavor` | Change flavor | DANGEROUS |
| `extend_pg_volume` | Extend disk | DANGEROUS |
| `reduce_pg_volume` | Reduce disk (PG17+) | DANGEROUS |
| `set_pg_auto_enlarge_policy` | Set auto-enlarge policy | WRITE |
| `switch_pg_single_to_ha` | Switch Single to HA | DANGEROUS |
| `change_pg_ops_window` | Change ops window | WRITE |
| `list_pg_read_replicas` | List read replicas | READ |

### Monitoring ([CES API](https://support.huaweicloud.com/api-ces/ces_03_0001.html))

| Tool | Scenario | Risk |
|---|---|---|
| `show_pg_metric_data` | Query metrics | READ |
| `create_pg_alarm_rule` | Create alarm rule | WRITE |
| `list_pg_resource_metrics` | List available metric catalogue | READ |

### Logs (RDS API)

| Tool | Scenario | Risk |
|---|---|---|
| `list_pg_error_logs` | List error logs | READ |
| `list_pg_slow_logs` | List slow SQL | READ |
| `analyze_pg_slow_sql` | Slow-SQL aggregation (Top N statements) | READ |
| `download_pg_error_log` | Get error-log download links | READ |
| `download_pg_slow_log` | Get slow-log download links | READ |
| `set_pg_audit_log_policy` | Set audit policy | WRITE |
| `list_pg_audit_logs` | List audit events | READ |

### Parameters (RDS API)

| Tool | Scenario | Risk |
|---|---|---|
| `show_pg_parameters` | Show instance parameters (incl. readonly/range) | READ |
| `update_pg_parameter` | Update parameter (pre-write safety chain) | WRITE |
| `list_pg_configurations` | List parameter templates | READ |
| `apply_pg_configuration` | Apply template (batch <=100) | WRITE |
| `compare_pg_configurations` | Compare templates | READ |

### Extensions (RDS API)

| Tool | Scenario | Risk |
|---|---|---|
| `list_pg_extensions` | List extensions | READ |
| `install_pg_extension` | Install extension | WRITE |
| `uninstall_pg_extension` | Uninstall extension | WRITE |

### Network/EIP ([VPC API](https://support.huaweicloud.com/api-vpc/vpc_api_0001.html) / [EIP API](https://support.huaweicloud.com/api-eip/eip_api_0000.html) / [EPS API](https://support.huaweicloud.com/api-bpintro/bp_04_00_02.html))

| Tool | Scenario | Risk |
|---|---|---|
| `discover_pg_network` | Network discovery + placement + SG plan | READ |
| `list_pg_enterprise_projects` | List enterprise projects | READ |
| `list_pg_vpcs` | List VPCs | READ |
| `list_pg_subnets` | List subnets | READ |
| `list_pg_security_groups` | List security groups (with open_5432 flag) | READ |
| `create_pg_vpc` | Create VPC | WRITE |
| `create_pg_subnet` | Create subnet | WRITE |
| `create_pg_security_group` | Create security group | WRITE |
| `create_pg_enterprise_project` | Create enterprise project | WRITE |
| `create_pg_eip` | Create EIP (billing is user-only) | WRITE |
| `bind_pg_instance_eip` | Bind EIP (public exposure) | DANGEROUS |
| `unbind_pg_instance_eip` | Unbind EIP | DANGEROUS |

### Two-stage pipeline

Every write tool (WRITE/DANGEROUS) first returns a `plan_id` preview with `confirm=false`; resubmit with `confirm=true` after review. The `plan_id` has a 10-minute TTL, is single-use, and is invalidated on argument change.

**"Which tool first" routing:**

- New instance: plan_pg_instance_creation → write_pg_secret_request →
  create_pg_instance (confirm=false preview → confirm=true submit) →
  show_pg_instance_job → show_pg_instance
- Troubleshooting: list_pg_instances → show_pg_instance → show_pg_metric_data
  / analyze_pg_slow_sql
- Config change: show_pg_parameters → update_pg_parameter (two-stage)
- Public access: create_pg_eip → bind_pg_instance_eip (both two-stage)

**Non-default risk grading rationale** (deviations from the verb-table default
mapping, all in the stricter direction): restart-class operations
(reboot/stop/start) = every connection drops + stricter verb table;
create_pg_instance = billing starts at creation and is non-refundable;
change_pg_instance_port / change_pg_security_group / bind/unbind_pg_instance_eip
= they change the instance's access path (network exposure). Recoverable
operations stop/start keep DANGEROUS as a historical grading decision - the
instance is unavailable to business while stopped. The full mapping matches
tests/test_tools.py EXPECTED_TOOLS.

**Naming note:** the directory/package name `mcp_huaweicloud_rds_pg` is
intentional (user-specified); its deviation from the repo-level
`mcp_server_*` directory convention is recorded in the spec compliance review
(doc/rds-pg-spec-compliance-review.md P1-8). The dist/script name
`mcp-huaweicloud-rds-pg` follows the repo convention. No change for now.

## Usage Guide

### Prerequisites

Python 3.10+ and [uv](https://docs.astral.sh/uv/). Install uv:

**Linux/macOS:**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows:**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Installation

Install and run from source:

```bash
git clone https://github.com/huaweicloud/huaweicloud-mcp.git
cd huaweicloud-mcp/server/mcp_huaweicloud_rds_pg
uv sync --frozen
uv run mcp-huaweicloud-rds-pg          # stdio (default)
uv run mcp-huaweicloud-rds-pg -t streamable-http   # binds 127.0.0.1:8000 by default
```

Once published to PyPI, a one-liner will work: `uvx mcp-huaweicloud-rds-pg` (pending publication).

## Configuration

### Environment variables

| Variable | Required | Description | Default |
|---|---|---|---|
| `HUAWEICLOUD_ACCESS_KEY` | yes | Account AK | - |
| `HUAWEICLOUD_SECRET_KEY` | yes | Account SK | - |
| `HUAWEICLOUD_REGION` | yes | Region (e.g. `cn-north-4`) | - |
| `HUAWEICLOUD_PROJECT_ID` | no | Override project_id (auto-resolved via IAM by default) | auto |
| `HUAWEICLOUD_DOMAIN_ID` | no | Domain (account-level) id for global-credential scenarios; not needed for this service's project-scoped credentials | - |
| `HUAWEICLOUD_SECURITY_TOKEN` | no | STS temporary token | - |
| `HUAWEICLOUD_MCP_READ_ONLY` | no | `true` blocks all WRITE/DANGEROUS tools (global kill switch, recommended first run) | `false` |
| `HUAWEICLOUD_MCP_RDS_PG_ENABLE_WRITES` | no | Service write switch (new recommended name); `false` disables writes | `true` |
| `HUAWEICLOUD_MCP_RDS_PG_STATE_FILE` | no | Two-stage plan ledger path (new recommended name) | `~/.local/state/huaweicloud-rds-pg/plans.sqlite3` |
| `HUAWEICLOUD_MCP_RDS_PG_REQUESTS_DIR` | no | Password request-file dir (new recommended name) | `~/.local/state/huaweicloud-rds-pg/requests` |
| `HUAWEICLOUD_MCP_RDS_PG_MIN_INTERVAL_SECONDS` | no | Minimum cloud-call interval (IAM throttling protection, new name) | `0.2` |
| `RDS_PG_ENABLE_WRITES` | no | Same as above (**legacy name, deprecated**; new name wins) | `true` |
| `RDS_PG_STATE_FILE` | no | Same as above (**legacy, deprecated**) | same |
| `RDS_PG_REQUESTS_DIR` | no | Same as above (**legacy, deprecated**) | same |
| `RDS_PG_MIN_INTERVAL_SECONDS` | no | Same as above (**legacy, deprecated**) | `0.2` |
| `HUAWEICLOUD_MCP_PROTECTED_IDS` | no | Guardrail: protected resource IDs (comma-separated, block on hit) | empty |
| `HUAWEICLOUD_MCP_PROTECTED_NAMES` | no | Guardrail: protected resource names (comma-separated, block on hit) | empty |
| `HUAWEICLOUD_MCP_PROTECTED_TAGS` | no | Guardrail: protected tags (comma-separated `k` or `k=v`) | empty |
| `HUAWEICLOUD_MCP_GUARDRAILS_CONFIG` | no | Complex rules file `guardrails.yaml` path | empty |
| `HUAWEICLOUD_MCP_AUDIT_FILE` | no | Audit JSONL file path (audit always on, stderr by default) | empty |
| `MCP_SERVER_PORT` | no | streamable-http port | `8000` |
| `MCP_SERVER_HOST` | no | streamable-http bind address (this service narrows the default to `127.0.0.1`; set `0.0.0.0` explicitly for container deployments) | `127.0.0.1` |

### Local install (recommended)

After cloning the repo (see Quick Start), point the client at the local
path (no network dependency, warmest connection path). Local stdio configuration:

```json
{
    "mcpServers": {
        "huaweicloud-rds-pg": {
            "command": "uv",
            "args": ["run", "--directory", "/absolute/path/to/huaweicloud-mcp/server/mcp_huaweicloud_rds_pg", "mcp-huaweicloud-rds-pg"],
            "env": {
                "HUAWEICLOUD_ACCESS_KEY": "<YOUR_AK>",
                "HUAWEICLOUD_SECRET_KEY": "<YOUR_SK>",
                "HUAWEICLOUD_REGION": "cn-north-4"
            }
        }
    }
}
```

### Run with uvx (clone-free alternative)

Without cloning the source, pull directly from git via uvx (slower cold
starts). Clone-free configuration:

```json
{
    "mcpServers": {
        "huaweicloud-rds-pg": {
            "command": "uvx",
            "args": [
                "--from",
                "git+https://github.com/huaweicloud/huaweicloud-mcp#subdirectory=server/mcp_huaweicloud_rds_pg",
                "mcp-huaweicloud-rds-pg"
            ],
            "env": {
                "HUAWEICLOUD_ACCESS_KEY": "<YOUR_AK>",
                "HUAWEICLOUD_SECRET_KEY": "<YOUR_SK>",
                "HUAWEICLOUD_REGION": "cn-north-4"
            }
        }
    }
}
```

### PyPI version (once published)

After the package is published to PyPI, run directly without cloning
(**pending publication**):

```bash
uvx mcp-huaweicloud-rds-pg
```

```json
{
    "mcpServers": {
        "huaweicloud-rds-pg": {
            "command": "uvx",
            "args": ["mcp-huaweicloud-rds-pg"],
            "env": {
                "HUAWEICLOUD_ACCESS_KEY": "<YOUR_AK>",
                "HUAWEICLOUD_SECRET_KEY": "<YOUR_SK>",
                "HUAWEICLOUD_REGION": "cn-north-4"
            }
        }
    }
}
```

## Guardrails and the Protection List

Guardrails are auto-installed by `huaweicloud_mcp_core.build_server`; every
tool call passes through: read-only check → risk-declaration validation →
protection rules (parameter-level matching) → confirm → execution → output
masking (always on) → JSONL audit.

**Known blind spot of parameter-level matching (important):** the protection
rules' parameter-level matching only covers resource IDs, name-like
parameters and explicitly passed tags present in tool arguments. A resource
that is protected only by a cloud-side tag (or whose name differs from the
argument) may pass the first line of defense. The second line closes this:
every change-class tool runs `assert_not_protected` against the resource's
real cloud attributes (id/name/tags) before executing; the creation-class
tool (create_pg_instance) name-checks the intended instance name. A
domain-specific defense additionally rejects instance-level writes on
instances bound to AI applications (Supabase/GraphRAG/...).

**Writes are on by default - recommendation:** this service enables writes by
default (out-of-the-box usability). On first use against a production
account, prefer running read-only tools first (or temporarily set
`HUAWEICLOUD_MCP_READ_ONLY=true`), verify the inventory and the protection
list, then open up writes.

**Two ways to configure the protection list:**

Environment variables (simple cases, comma-separated):

```bash
export HUAWEICLOUD_MCP_PROTECTED_IDS="instance-id-1,instance-id-2"
export HUAWEICLOUD_MCP_PROTECTED_NAMES="prod-keeper,pg-main"
export HUAWEICLOUD_MCP_PROTECTED_TAGS="protected=true,env=prod"
```

`guardrails.yaml` (complex rules: per-tool/risk/prefix/regex with
block/confirm/warn actions; full sample at
[examples/guardrails.example.yaml](./examples/guardrails.example.yaml)):

```yaml
rules:
  - id: block-prod-reboot
    action: block
    message: "Production instances must not be rebooted via MCP"
    match:
      tools: ["reboot_*", "stop_*"]
      resources:
        name_patterns: ["^prod-"]
  - id: confirm-expensive
    action: confirm
    message: "Expensive operation - user confirmation required"
    match:
      resources:
        ids: ["inst-expensive-1"]
  - id: warn-prod-prefix
    action: warn
    message: "Instance name looks production-like"
    match:
      resources:
        name_patterns: ["^prod-"]
```

HTTP mode listens on `http://127.0.0.1:8000/mcp` by default (`/health` for liveness) and is local-only. Remote deployments should put HTTPS and client authentication on a fronting gateway.

## Client Compatibility

| Client | How to connect | Notes |
|---|---|---|
| Claude Code | stdio (`.mcp.json`) | `uv run --directory ... mcp-huaweicloud-rds-pg`; baseline config at [examples/client-claude-code.json](./examples/client-claude-code.json) |
| Cursor | stdio (`mcp.json`) | Same baseline; see [examples/client-cursor.json](./examples/client-cursor.json) |
| Claude Desktop | stdio | Fill into the Claude Desktop MCP config file; same command |
| Any MCP client | stdio or streamable-http | HTTP mode: `uv run mcp-huaweicloud-rds-pg -t streamable-http` (default `127.0.0.1:8000`, `/health` liveness, `/mcp` protocol endpoint) |

## Examples

Ready-made client configs and guardrail samples live in
[examples/](./examples/) (credentials are placeholders only - never commit
real ones):

- `client-claude-code.json` / `client-cursor.json` - stdio baseline configs
- `credentials.example.json` - credential-file placeholder template (0600)
- `guardrails.example.yaml` - block/confirm/warn three-rule sample

### Natural-language examples

Fill the JSON config into your MCP client with credentials, then use natural
language:

- "Plan a new PG instance for me" → `plan_pg_instance_creation` (baseline +
  decision checklist)
- "Create it" → `write_pg_secret_request` (password) → `create_pg_instance`
  (confirm=false preview → confirm=true submit)
- "What's the state of instance 123" → `show_pg_instance` /
  `show_pg_instance_job`
- "Pull the slow SQL and show the heaviest" → `analyze_pg_slow_sql`
  (Top N aggregation)
- "Reboot prod-db" → `reboot_pg_instance` (preview first, execute on confirm)

## IAM Permission Recommendations

- **Read-only start (recommended first run)**: system policies
  `RDS ReadOnlyAccess` + `CES ReadOnlyAccess` cover every READ tool.
- **Full operations**: `RDS Administrator` (or Action-level narrowing) +
  `CES alarm:put`; in production, narrow the Resource to the concrete
  instance list.
- 403 `DBS.280015` (missing permission): look up the tool's required
  Actions in the official IAM permission reference, grant the custom
  policy in the IAM console, then pause until the user confirms the
  grant is effective before retrying.
- 401 `APIGW.0301` is an account-level IAM rate-limit lock, not a bad
  credential: stop ALL cloud calls at once (reads included - every call
  renews the lock), stay silent for ~5 minutes, then probe once with a
  single read; no automated retries of any kind before recovery.

## Testing

Quality trio (coverage gate cov>=80):

```bash
uv run ruff check && uv run mypy && uv run pytest --cov
```

## License

MIT
