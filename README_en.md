<h1 align="center">HuaweiCloud MCP</h1>

<p align="center">
  Huawei Cloud MCP Server repository<br/>
  provides MCP tools for each Huawei Cloud service, supporting both local (stdio) and remote (streamable-http) deployment.。
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT" />
  <img src="https://badge.mcpx.dev?type=server" alt="MCP Server" title="MCP Server" />
  <img src="https://img.shields.io/badge/Python-%3E%3D3.10-3776AB?logo=python&logoColor=white" alt="Python >= 3.10" />
</p>

<p align="center">
  <strong>English</strong> ·
  <a href="./README.md">简体中文</a> ·
  <a href="./CONTRIBUTING.md">Contributing</a> ·
  <a href="https://github.com/huaweicloud/huaweicloud-mcp/issues">Issues</a>
</p>

---

## MCP Server List

### Management & Governance

- **[RFS MCP](server/mcp_huaweicloud_rfs/README_en.md)**: Resource Formation Service — one-click HCL template deployment as stacks, dry-run preview for execution plans, root-cause diagnosis for failed deployments, secure decommissioning.
- **[RC MCP](server/mcp_huaweicloud_rc/README_en.md)**: Resource Center — global resource search and group management, resource relationship queries, advanced ResourceQL queries.

### Compute

- **[ECS Readonly MCP](server/mcp_huaweicloud_ecs_readonly)**: Elastic Cloud Server readonly — read-only inventory of instance count / power status / flavor usage / running vCPUs & memory / public & private IPs, for periodic resource auditing scenarios.
- **[ECS Lifecycle MCP](server/mcp_huaweicloud_ecs_lifecycle)**: Elastic Cloud Server lifecycle — creation (prepaid/postpaid, smart defaults + user_data/EIP slots), modification, deletion, details / listing / async job queries, image / flavor / keypair discovery queries. All mutation tools enforce two-phase confirmation (preview first, `confirm=true` to execute), then re-check protection rules before execution — agents never act on their own.

### Database

- **[GaussDB MCP](server/mcp_huaweicloud_gaussdb/README_en.md)**: Main capabilities include instance management, backups, parameter management, slow SQL analysis, and monitoring.
- **[RDS PG MCP](server/mcp_huaweicloud_rds_pg/README_en.md)**: RDS for PostgreSQL full-lifecycle operations — instances (create/reboot/stop/resize/extend), backups, databases/users/grants, network, security groups and EIP, monitoring alarms, logs, parameters, and extensions. All write tools enforce two-phase commit (preview → `confirm=true` + plan_id), plan replay protection, and a production-instance protection list.

## Developer Documentation

The complete development guide is available at [docs/development/](docs/development/README.md), split into 10 feature-focused documents: core package modular API, tool scenario methodology, service/client layers, guardrails, output & errors, three-tier testing, hands-on service creation from scratch, engineering & release. Reference implementation: `server/mcp_huaweicloud_rfs/`; scaffold: `docs/development/template/`.

## Core Capabilities (Shared Across All Services)

- Simplified authentication: `HUAWEICLOUD_ACCESS_KEY / SECRET_KEY / REGION`, project_id auto-resolved via IAM
- Security guardrails: risk classification (READ/WRITE/DANGEROUS), double confirmation for DANGEROUS operations, resource protection allowlist, output desensitization, structured auditing (enabled by default)
- Output governance: structured JSON + token budget (default 20 items, field allowlist, truncation for oversized content)
- Read-only mode: `HUAWEICLOUD_MCP_READ_ONLY=true` one-click interception of all write operations

## Quick Start

```bash
cd server/mcp_huaweicloud_rfs
uv sync
export HUAWEICLOUD_ACCESS_KEY=... HUAWEICLOUD_SECRET_KEY=... HUAWEICLOUD_REGION=cn-north-4
uv run mcp-huaweicloud-rfs
```

## New Service Onboarding

See [docs/08-new-service-walkthrough.md](docs/development/08-new-service-walkthrough.md): open issue → copy scaffold template → three-tier development → self-test → bilingual README → PR review.

## License

MIT
