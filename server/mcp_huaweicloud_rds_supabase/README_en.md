# RDS Supabase Data MCP Server

> **Language:** English | [中文](./README.md)

## Version

Current version: 0.1.0; Python 3.10+; MCP Python SDK 2.x; transports: stdio and
Streamable HTTP; license: MIT (see repository NOTICE for the upstream
derivation chain of the upstream TypeScript project).

## Overview

Huawei Cloud RDS Supabase is a fully-managed Supabase service running on Huawei Cloud RDS PostgreSQL: the data API (PostgREST), authentication (GoTrue), storage, realtime and vector search (pgvector) are available out of the box — applications ship without a backend of their own.

This MCP server is the data-plane management entry point for that service. Once connected to an instance, an AI assistant handles day-to-day operations in natural language: inspecting database structure, deploying init.sql migrations, managing auth users, configuring storage buckets, and running security and performance checks. Every operation goes through the Kong gateway as a hardened RPC — no direct database connection — with READ / WRITE risk lanes, a read-only mode, guardrail rules, audit logging and output masking built in.

## Category

Database / Huawei Cloud RDS Supabase fully-managed service / operations automation.

## Features

- **35 tools across six capability domains**: structure inspection (tables, columns, indexes, constraints, foreign keys, RLS policies, triggers, functions), SQL execution (single-transaction init.sql migrations), auth-user management (GoTrue admin API), storage configuration, platform health (advisors, connections, statistics snapshots), and deep inspection (function/trigger definitions, index and vector statistics, cron history, slow-query execution plans).
- **Hardened SQL channel**: the `execute_sql` RPC runs with the service-role key under an in-database `read_only` statement whitelist; the function ships ready-made with the RDS Supabase deployment.
- **Safety guardrails**: READ / WRITE risk lanes, read-only mode, guardrail rules (block / confirm / warn), protected lists, JSONL audit logging, output masking, plus an optional tool whitelist (`{"enabledTools": [...]}`).
- **Dual transport**: stdio and Streamable HTTP — works with any MCP client.


## Available Tools

| Tool | Scenario | Risk | Notes |
|---|---|---|---|
| `list_tables` | List accessible tables grouped by schema | READ | Grouped by schema |
| `list_extensions` | List installed PostgreSQL extensions | READ | — |
| `execute_sql` | Run arbitrary SQL via the hardened RPC (service-role key); deploys init.sql migration batches and their companion cleanup scripts (deletion scenarios, on user request) | WRITE | Requires the service-role key; runs through the in-database hardened function (read_only statement whitelist) |
| `get_database_connections` | Active client backends from pg_stat_activity | READ | — |
| `get_database_stats` | pg_stat_database + bgwriter stats snapshot | READ | On PostgreSQL >= 17 the checkpoint columns come from pg_stat_checkpointer under their historical names; `buffers_backend`/`buffers_backend_fsync` are reported only on <= 16; the payload includes `server_version_num` |
| `get_project_url` | Return the configured Supabase project URL | READ | — |
| `rebuild_hooks` | Restart the pg_net worker | WRITE | Requires the pg_net extension |
| `list_auth_users` | List users via the auth admin API | READ | — |
| `get_auth_user` | Fetch one auth user by ID (auth admin API) | READ | — |
| `delete_auth_user` | Delete an auth user by ID (auth admin API) | WRITE | Requires the service-role key; irreversible — notify downstream first |
| `create_auth_user` | Create an auth user (auth admin API; GoTrue handles hashing) | WRITE | — |
| `update_auth_user` | Update auth user fields (auth admin API) | WRITE | Requires the service-role key; password fields in trusted environments only |
| `list_storage_buckets` | List storage buckets (direct-DB channel; unavailable in this deployment form) | READ | — |
| `list_storage_objects` | List objects in a bucket by prefix | READ | Filterable by prefix |
| `list_realtime_publications` | List publications (direct-DB channel; unavailable in this deployment form) | READ | — |
| `list_cron_jobs` | List pg_cron jobs (empty when not installed) | READ | Returns empty when pg_cron is not installed |
| `list_vector_indexes` | List ivfflat / hnsw indexes | READ | Returns an empty array when pgvector is not installed |
| `get_advisors` | Security / performance advisor checks | READ | Detects missing RLS among other findings |
| `get_storage_config` | Storage bucket configuration | READ | — |
| `update_storage_config` | Update bucket limits / MIME / visibility | WRITE | — |
| `list_table_columns` | Table column metadata | READ | — |
| `list_indexes` | Index definitions and sizes | READ | Filterable by schema / table |
| `list_constraints` | PK / FK / UNIQUE / CHECK / EXCLUDE | READ | Filterable by schema / table / type |
| `list_foreign_keys` | Foreign-key relations | READ | Filterable by schema / table |
| `list_rls_policies` | Row-level security policies | READ | Filterable by schema / table |
| `list_triggers` | Table triggers | READ | Filterable by schema / table |
| `list_database_functions` | User-defined database functions | READ | Flags SECURITY DEFINER functions |
| `get_function_definition` | Full database function source | READ | Overloaded functions require argument_types |
| `get_trigger_definition` | Full trigger definition | READ | — |
| `get_rls_status` | Per-table RLS enablement | READ | Filterable by schema / table |
| `list_available_extensions` | Installable extensions | READ | — |
| `get_cron_job_history` | pg_cron run history | READ | Returns empty when pg_cron is not installed |
| `get_index_stats` | Per-index usage statistics | READ | — |
| `get_vector_index_stats` | Vector index usage statistics | READ | — |
| `explain_query` | EXPLAIN a query with optional ANALYZE | READ | ANALYZE actually executes the statement (writes included) |

### execute_sql channel and the hardened function

`execute_sql` calls the `public.execute_sql(query, read_only)` RPC with the
service-role key — the only supported SQL channel. The hardened function
(service_role-only access, in-database `read_only` statement whitelist,
first-keyword dispatch, grants restricted to service_role) ships ready-made
with the RDS Supabase deployment — nothing to deploy or check on your side.


## Usage Guide

### Prerequisites

- Python 3.10+ and [uv](https://docs.astral.sh/uv/)
- A running RDS Supabase instance
- An anon key plus a service-role key (SQL channel + auth admin API);
  direct database connections are not supported


**Linux/macOS:**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows:**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```


## Configuration

| Variable | Required | Description |
|---|---|---|
| `HUAWEICLOUD_MCP_RDS_SUPABASE_URL` | Yes | Kong gateway address: `http(s)://<rds_supabase_eip>:<rds_supabase_port>` — parameters explained in the filled example under Examples |
| `HUAWEICLOUD_MCP_RDS_SUPABASE_ANON_KEY` | Yes | Anonymous key |
| `HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY` | No | Service-role key; enables the RPC SQL channel |
| `RDS_HUAWEICLOUD_MCP_RDS_SUPABASE_WORKSPACE_PATH` | No | Workspace root for file outputs (default: cwd) |
| `RDS_HUAWEICLOUD_MCP_RDS_SUPABASE_TOOLS_CONFIG` | No | Path to `{"enabledTools": [...]}` JSON whitelist |
| `HUAWEICLOUD_MCP_READ_ONLY` | No | `true` blocks every WRITE tool |
| `HUAWEICLOUD_MCP_GUARDRAILS_CONFIG` | No | YAML guardrail rules (block / confirm / warn) |
| `HUAWEICLOUD_MCP_PROTECTED_IDS` | No | Comma-separated protected resource IDs |
| `HUAWEICLOUD_MCP_PROTECTED_NAMES` | No | Comma-separated protected names |
| `HUAWEICLOUD_MCP_PROTECTED_TAGS` | No | Comma-separated protected tags |
| `HUAWEICLOUD_MCP_AUDIT_FILE` | No | JSONL audit file (audit always emits to stderr) |
| `MCP_SERVER_HOST` / `MCP_SERVER_PORT` | No | Streamable HTTP listen address (0.0.0.0:8000) |

Notes:

- Without `HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY`, SQL tools return a configuration
  error. Storage/publication listing tools report that direct connections
  are unsupported (RPC rework pending). Auth user tools use the auth admin
  API (service-role key only).
- The guardrail middleware masks secret-like keys and values in tool output
  (a shared-core security property that cannot be disabled).
- A `confirm` rule example: requests confirmation before every `execute_sql`
  execution while leaving all tool signatures unchanged.

```yaml
rules:
  - id: confirm-execute-sql
    action: confirm
    message: "Review the SQL statement before executing it."
    match:
      tools: ["execute_sql"]
```

### Credential Security

Keys are passed in only through environment variables; never paste them into
issues, logs, or documentation. See the repository SECURITY.md for leak
handling.

Configuration levels and credential placement:

- Binding information (the gateway URL and which application it targets)
  follows the MCP registration level: project-level registration lives in the
  project-root `opencode.json`, user-level in the user configuration
  directory; project-level overrides user-level.
- Never place the keys themselves in a project-level configuration file:
  project-root configs usually sit inside a git repository, and inlined
  plaintext keys spread with every commit — if you must inline them, add the
  file to `.gitignore`. Keep key files in a user-level directory (for example
  `~/.rds-supabase-keys/`, directory `0700`, files `0600`) and inject them at
  runtime.
- Cloud keys are account-level assets (they outlive projects and
  reinstalls): keep delivered key files decoupled from the configuration
  and do not copy them into project directories.

### Running

#### Method 1: run with the stdio protocol (recommended for local use)

The Agent spawns the local process directly; the published package runs via uvx.

**Portable format** (Claude Desktop / Claude Code / Cursor / Windsurf / Cline /
Trae / Gemini CLI / VS Code Copilot and most mainstream clients: top-level
`mcpServers` with `command` string + `args` array + `env` object):

```json
{
  "mcpServers": {
    "rds-supabase": {
      "type": "stdio",
      "command": "uvx",
      "args": ["mcp-huaweicloud-rds-supabase@latest"],
      "env": {
        "HUAWEICLOUD_MCP_RDS_SUPABASE_URL": "http(s)://<rds_supabase_eip>:<rds_supabase_port>",
        "HUAWEICLOUD_MCP_RDS_SUPABASE_ANON_KEY": "<anon-key>",
        "HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY": "<service-role-key>"
      }
    }
  }
}
```

Replace the variables with real values; pin an exact version instead of `@latest`
in production. Before the package is published, or for local debugging, run from
a source checkout:

```json
{
  "mcpServers": {
    "rds-supabase": {
      "type": "stdio",
      "command": "uv",
      "args": ["--directory", "<repository path>/server/mcp_huaweicloud_rds_supabase",
               "run", "mcp-huaweicloud-rds-supabase"],
      "env": {
        "HUAWEICLOUD_MCP_RDS_SUPABASE_URL": "http(s)://<rds_supabase_eip>:<rds_supabase_port>",
        "HUAWEICLOUD_MCP_RDS_SUPABASE_ANON_KEY": "<anon-key>",
        "HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY": "<service-role-key>"
      }
    }
  }
}
```

`<repository path>` is the absolute path of the source checkout (it must contain
`server/mcp_huaweicloud_rds_supabase/`).

**opencode variant** (`opencode.json`: top-level `mcp.servers`, `command` is an
**array**, and the environment field is named `environment`):

```json
{
  "mcp": {
    "servers": {
      "rds-supabase": {
        "type": "local",
        "command": ["uv", "--directory", "<repository path>/server/mcp_huaweicloud_rds_supabase",
                    "run", "mcp-huaweicloud-rds-supabase"],
        "environment": {
          "HUAWEICLOUD_MCP_RDS_SUPABASE_URL": "http(s)://<rds_supabase_eip>:<rds_supabase_port>",
          "HUAWEICLOUD_MCP_RDS_SUPABASE_ANON_KEY": "<anon-key>",
          "HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY": "<service-role-key>"
        }
      }
    }
  }
}
```

Optional pinned install: `uv tool install mcp-huaweicloud-rds-supabase` for the
published package, or `uv tool install ./server/mcp_huaweicloud_rds_supabase` for
a local checkout. Re-run with `--reinstall` to update.

#### Method 2: run as a Streamable HTTP service

For remote deployments or multiple clients sharing one server.

1. Get the code and start the service

```bash
git clone <repository URL>
cd <repository>/server/mcp_huaweicloud_rds_supabase
uv sync
HUAWEICLOUD_MCP_RDS_SUPABASE_URL=<gateway-address> \
HUAWEICLOUD_MCP_RDS_SUPABASE_ANON_KEY=<anon-key> \
HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY=<service-role-key> \
MCP_SERVER_HOST=0.0.0.0 MCP_SERVER_PORT=8000 \
uv run mcp-huaweicloud-rds-supabase -t streamable-http
```

The endpoint is `/mcp` (bound to `0.0.0.0:8000` by default). The upstream
TypeScript HTTP authentication middleware (JWT bearer, role permissions,
CORS, rate limiting) is out of scope for this port — stdio is the primary
transport; protect the HTTP mode at the network layer and front it with HTTPS
and client authentication in production.

2. Configure the Agent (remote form; portable `type: "http"` + `url`, opencode
   variant `type: "remote"`)

```json
{
  "mcpServers": {
    "rds-supabase": {
      "type": "http",
      "url": "http://127.0.0.1:8000/mcp"
    }
  }
}
```

Notes
- Agent configuration fields differ across hosts; follow each Agent's official documentation.
- The service-role key bypasses RLS: install it only in trusted environments, never in repositories or conversations.
- Prefer stdio for local development; use Streamable HTTP for remote access with network-layer hardening.

## Examples

### Cursor / Claude Desktop / Trae

Fill the JSON configuration into the MCP client, add credentials, then use natural language:

- "Show me the tables in the database" → `list_tables`
- "Deploy this init.sql migration for me" → `execute_sql` (migration batches)
- "Check whether row-level security is enabled" → `get_rls_status` + `get_advisors` (security lint)
- "Create a test user" → `create_auth_user`
- "Why is this SQL slow? Show the execution plan" → `explain_query`


### Filled configuration example (SSL disabled, EIP 127.0.0.1)

`HUAWEICLOUD_MCP_RDS_SUPABASE_URL` is the Kong gateway address:
`http(s)://<rds_supabase_eip>:<rds_supabase_port>`.

- `<rds_supabase_eip>` — the elastic public IP bound to the RDS Supabase
  application (the `public_ip` shown in the application detail; without a
  bound EIP the instance is reachable only from inside the VPC)
- `<rds_supabase_port>` — the Kong gateway entry port, fixed at **8443**
- `http(s)` — protocol follows the application SSL switch: `https` when
  enabled, `http` when not
- `<anon-key>` (`HUAWEICLOUD_MCP_RDS_SUPABASE_ANON_KEY`) — the anonymous API
  key: an anon-role JWT starting with `eyJ`
- `<service-role-key>` (`HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY`) — the
  service_role API key (JWT starting with `eyJ`); required for `execute_sql`
  and auth-user management; it bypasses RLS — trusted environments only

```json
{
  "mcpServers": {
    "rds-supabase": {
      "type": "stdio",
      "command": "uv",
      "args": ["--directory", "<repository path>/server/mcp_huaweicloud_rds_supabase",
               "run", "mcp-huaweicloud-rds-supabase"],
      "env": {
        "HUAWEICLOUD_MCP_RDS_SUPABASE_URL": "http://127.0.0.1:8443",
        "HUAWEICLOUD_MCP_RDS_SUPABASE_ANON_KEY": "<anon-key>",
        "HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY": "<service-role-key>"
      }
    }
  }
}
```

### Workflow: survey the schema, then verify RLS


Inspect schema, then verify RLS posture:

1. `list_tables` → discover `public.students`
2. `get_rls_status` → check whether RLS is enabled
3. `get_advisors` with `type="security"` → review advisory issues
4. `execute_sql` with `read_only=true` for further SELECT investigation


## Client compatibility

| Client | Transport | Notes |
|---|---|---|
| Any MCP client (Claude Code, opencode, AgentArts, ...) | stdio | Primary mode |
| HTTP clients | Streamable HTTP | Endpoint `/mcp`; add network auth |

## Permissions

- Read-only operations: anon key + service-role key for the RPC channel.
- Write operations (7 WRITE tools): service-role key, the only privileged
  channel; consider `HUAWEICLOUD_MCP_READ_ONLY=true` for inspection-only agents.
- Only the service-role key is required (RPC + auth admin API channels).

## Development, testing, and release

```bash
uv sync --frozen --all-packages --all-groups
uv run --package mcp-huaweicloud-rds-supabase ruff check server/mcp_huaweicloud_rds_supabase/src server/mcp_huaweicloud_rds_supabase/tests
(cd server/mcp_huaweicloud_rds_supabase && uv run --package mcp-huaweicloud-rds-supabase mypy src)
uv run --package mcp-huaweicloud-rds-supabase pytest server/mcp_huaweicloud_rds_supabase/tests
uv build --package huaweicloud-mcp-core && uv build --package mcp-huaweicloud-rds-supabase
```

## Contributing and support

See the repository root CONTRIBUTING.md. Report security issues privately via
SECURITY.md; never paste keys into issues.

## License

MIT. The Python implementation derives from the MIT-licensed upstream
`rds-supabase-mcp` (HenkDz and contributors); see NOTICE.
