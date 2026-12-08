# mcp-huaweicloud-rds-pg（RDS for PostgreSQL 实例运维）

> **语言切换：** [English](./README_en.md) | 中文

## 版本

包名：`mcp-huaweicloud-rds-pg`；当前版本：`1.0.0`；Python `3.10+`；MCP Python SDK `>=2.0`。

兼容 `huaweicloud-mcp-core` `>=1.0,<2`，安装时会自动安装 core 依赖及 RDS、VPC、EIP、EPS、CES 各服务的华为云 SDK。

## 概述

该服务把华为云 RDS for PostgreSQL 管理 API 封装为场景化 MCP 工具，供 Claude Code、Cursor 等其他 MCP 客户端调用。支持 stdio 和 Streamable HTTP，两种模式使用同一套工具、安全护栏和输出协议。当前工程仅支持 PostgreSQL 引擎实例；对 MySQL、SQL Server 等其他引擎实例的请求会被直接拒绝。

> 里程碑：M1 实例生命周期骨架 + 两段式管线；M2 创建编排/连接/备份/库账号；M3 变更/监控/日志/参数/扩展；M4/M4b 网络与 EIP 通道。

## 快速开始

准备 Python 3.10+、[uv](https://docs.astral.sh/uv/) 和具有 RDS 查询权限的华为云 AK/SK 凭证（最小权限见文末「IAM 权限建议」，起步只读即可）。当前未发布 PyPI，先从源码以只读模式启动：

```bash
export HUAWEICLOUD_ACCESS_KEY=<你的AK>
export HUAWEICLOUD_SECRET_KEY=<你的SK>
export HUAWEICLOUD_REGION=cn-north-4

git clone https://github.com/huaweicloud/huaweicloud-mcp.git
cd huaweicloud-mcp/server/mcp_huaweicloud_rds_pg
uv sync --frozen
HUAWEICLOUD_MCP_READ_ONLY=true uv run mcp-huaweicloud-rds-pg   # stdio 只读模式
```

通用 stdio 客户端配置（Claude Code / Cursor / Claude Desktop，可整段复制）：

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
                "HUAWEICLOUD_ACCESS_KEY": "<你的AK>",
                "HUAWEICLOUD_SECRET_KEY": "<你的SK>",
                "HUAWEICLOUD_REGION": "cn-north-4",
                "HUAWEICLOUD_MCP_READ_ONLY": "true"
            }
        }
    }
}
```

先调用 `list_pg_instances` 或 `plan_pg_instance_creation` 验证区域、凭证权限和 Project 自动发现，一次调用即可全部就绪。完整安装、凭证配置和远程（streamable-http）部署见「使用指引」与「配置」。

## 分类

数据库 / RDS

## 功能

主要能力包含：

- 实时发现创建基线，规划、创建、查询、停止/启动/重启、变更规格、扩缩磁盘及切换 HA。
- 管理连接与安全：端口、安全组、pg_hba、内网域名、SSL 证书。
- 创建和查询备份，管理备份策略；管理数据库、schema、用户及授权。
- 查询 CES 监控指标，创建告警规则；分析慢 SQL，查看错误与审计日志。
- 查询和修改实例参数（写前安全校验），管理参数模板；安装和卸载 PG 扩展。
- 发现和创建 VPC/子网/安全组/企业项目，创建 EIP 并绑定/解绑实例。
- 全部写工具走预览/确认两段式，密码只经本地请求文件间接传递。

## 工具清单（75 个，按功能组）

> 工具均为「动词_对象」命名，风险级别由 @guard 声明：READ 只读 / WRITE 写 /
> DANGEROUS 高危（两段式 + 二次防线）。每组 API 文档可从
> [RDS API Explorer](https://support.huaweicloud.com/api-rds/rds_04_0001.html)
> 按工具对应的 OpenAPI 名称检索；VPC/EPS/CES 组见各服务 API 文档。

### 实例生命周期（RDS API）

| 工具 | 场景 | 风险 |
|---|---|---|
| `list_pg_instances` | 分页查询实例（可按引擎过滤） | READ |
| `show_pg_instance` | 查询单实例详情 | READ |
| `show_pg_instance_job` | 异步任务回查（可选服务端等待终态） | READ |
| `reboot_pg_instance` | 重启实例 | DANGEROUS |
| `stop_pg_instance` | 停机（仅 postPaid） | DANGEROUS |
| `start_pg_instance` | 启动实例 | DANGEROUS |

### 创建编排（RDS API）

| 工具 | 场景 | 风险 |
|---|---|---|
| `list_pg_flavors` | 查询版本对应规格 | READ |
| `list_pg_datastores` | 查询可用 PG 版本 | READ |
| `list_pg_storage_types` | 查询可用磁盘类型 | READ |
| `show_pg_quotas` | 查询实例/资源配额 | READ |
| `plan_pg_instance_creation` | 生成创建计划：基线+决策清单+步骤 | READ |
| `write_pg_secret_request` | 密码落地本地 0600 文件，返回 ref | WRITE |
| `create_pg_instance` | 创建实例（创建即计费） | DANGEROUS |
| `reset_pg_admin_password` | 重置 root 密码 | WRITE |

### 连接（RDS API）

| 工具 | 场景 | 风险 |
|---|---|---|
| `show_pg_connection_info` | 查询连接参数（IP/端口/HA） | READ |
| `download_pg_ssl_cert` | 获取 SSL 证书下载链接 | READ |
| `change_pg_instance_port` | 修改端口（会重启数据库） | DANGEROUS |
| `change_pg_security_group` | 更换安全组 | DANGEROUS |
| `show_pg_dns_name` | 查询内网域名状态 | READ |
| `create_pg_dns_name` | 开启内网域名 | WRITE |
| `update_pg_dns_name` | 设置自定义域名 | WRITE |
| `list_pg_hba_conf` | 查询 pg_hba 规则 | READ |
| `change_pg_hba_conf` | 修改 pg_hba | WRITE |

### 备份（RDS API）

| 工具 | 场景 | 风险 |
|---|---|---|
| `show_pg_backup_policy` | 查询备份策略 | READ |
| `set_pg_backup_policy` | 设置备份策略 | WRITE |
| `create_pg_manual_backup` | 创建手动备份 | WRITE |
| `list_pg_backups` | 查询备份清单 | READ |
| `show_pg_backup_download_link` | 获取备份下载链接 | READ |
| `list_pg_restore_times` | 查询可恢复时间窗（信息性） | READ |

### 数据库/账号（RDS API）

| 工具 | 场景 | 风险 |
|---|---|---|
| `list_pg_databases` | 查询数据库清单 | READ |
| `create_pg_database` | 创建数据库 | WRITE |
| `list_pg_schemas` | 查询 schema 清单 | READ |
| `create_pg_schema` | 创建 schema | WRITE |
| `list_pg_db_users` | 查询用户清单 | READ |
| `create_pg_db_user` | 创建用户（密码经 ref） | WRITE |
| `set_pg_db_user_password` | 修改用户密码（密码经 ref） | WRITE |
| `update_pg_db_user_comment` | 修改用户备注 | WRITE |
| `grant_pg_db_privilege` | 授权（只读/读写） | WRITE |

### 变更（RDS API）

| 工具 | 场景 | 风险 |
|---|---|---|
| `resize_pg_flavor` | 变更规格 | DANGEROUS |
| `extend_pg_volume` | 扩容磁盘 | DANGEROUS |
| `reduce_pg_volume` | 缩容磁盘（PG17+） | DANGEROUS |
| `set_pg_auto_enlarge_policy` | 设置自动扩容策略 | WRITE |
| `switch_pg_single_to_ha` | Single 切换为 Ha | DANGEROUS |
| `change_pg_ops_window` | 修改运维窗口 | WRITE |
| `list_pg_read_replicas` | 查询只读副本清单 | READ |

### 监控（[CES API](https://support.huaweicloud.com/api-ces/ces_03_0001.html)）

| 工具 | 场景 | 风险 |
|---|---|---|
| `show_pg_metric_data` | 查询监控指标 | READ |
| `create_pg_alarm_rule` | 创建告警规则 | WRITE |
| `list_pg_resource_metrics` | 查询可用指标目录 | READ |

### 日志（RDS API）

| 工具 | 场景 | 风险 |
|---|---|---|
| `list_pg_error_logs` | 查询错误日志 | READ |
| `list_pg_slow_logs` | 查询慢 SQL | READ |
| `analyze_pg_slow_sql` | 慢 SQL 聚合分析（Top N 重语句） | READ |
| `download_pg_error_log` | 获取错误日志下载链接 | READ |
| `download_pg_slow_log` | 获取慢日志下载链接 | READ |
| `set_pg_audit_log_policy` | 设置审计策略 | WRITE |
| `list_pg_audit_logs` | 查询审计事件 | READ |

### 参数（RDS API）

| 工具 | 场景 | 风险 |
|---|---|---|
| `show_pg_parameters` | 查询实例参数（含 readonly/区间） | READ |
| `update_pg_parameter` | 修改参数（写前安全校验链） | WRITE |
| `list_pg_configurations` | 查询参数模板清单 | READ |
| `apply_pg_configuration` | 应用模板（批量≤100） | WRITE |
| `compare_pg_configurations` | 模板差异对比 | READ |

### 扩展（RDS API）

| 工具 | 场景 | 风险 |
|---|---|---|
| `list_pg_extensions` | 查询扩展清单 | READ |
| `install_pg_extension` | 安装扩展 | WRITE |
| `uninstall_pg_extension` | 卸载扩展 | WRITE |

### 网络/EIP（[VPC API](https://support.huaweicloud.com/api-vpc/vpc_api_0001.html) / [EIP API](https://support.huaweicloud.com/api-eip/eip_api_0000.html) / [EPS API](https://support.huaweicloud.com/api-bpintro/bp_04_00_02.html)）

| 工具 | 场景 | 风险 |
|---|---|---|
| `discover_pg_network` | 网络发现+放置建议+SG 方案 | READ |
| `list_pg_enterprise_projects` | 查询企业项目清单 | READ |
| `list_pg_vpcs` | 查询 VPC 清单 | READ |
| `list_pg_subnets` | 查询子网清单 | READ |
| `list_pg_security_groups` | 查询安全组清单（含 open_5432 标记） | READ |
| `create_pg_vpc` | 创建 VPC | WRITE |
| `create_pg_subnet` | 创建子网 | WRITE |
| `create_pg_security_group` | 创建安全组 | WRITE |
| `create_pg_enterprise_project` | 创建企业项目 | WRITE |
| `create_pg_eip` | 创建 EIP（计费 user-only） | WRITE |
| `bind_pg_instance_eip` | 绑定 EIP（公网暴露） | DANGEROUS |
| `unbind_pg_instance_eip` | 解绑 EIP | DANGEROUS |

### 两段式说明

全部写工具（WRITE/DANGEROUS）先以 `confirm=false` 预览返回 `plan_id`，复核后以 `confirm=true` 提交。`plan_id` 有效期 10 分钟、单次有效，参数变更即失效。

**「先用哪个」指引**：

- 新建实例：plan_pg_instance_creation → write_pg_secret_request → create_pg_instance
  （confirm=false 预览 → confirm=true 提交）→ show_pg_instance_job → show_pg_instance
- 排查问题：list_pg_instances → show_pg_instance → show_pg_metric_data /
  analyze_pg_slow_sql
- 改配置：show_pg_parameters → update_pg_parameter（两段式）
- 公网访问：create_pg_eip → bind_pg_instance_eip（均两段式）

**非默认风险定级理由**（与动词表默认映射的偏离，加严方向）：restart 类
（reboot/stop/start）= 连接全断 + 规范动词表加严；create_pg_instance = 计费不可
撤销；change_pg_instance_port/change_pg_security_group/bind/unbind_pg_instance_eip =
变更实例访问路径（网络暴露面）。可恢复操作 stop/start 保留 DANGEROUS 属历史定级，
理由 = 实例不可用影响业务。完整口径与 tests/test_tools.py 的 EXPECTED_TOOLS 一致。

**命名说明**：目录/包名 `mcp_huaweicloud_rds_pg` 为有意命名（用户指定），与仓级
`mcp_server_*` 目录惯例的偏离已记录在规范审核报告中（doc/rds-pg-spec-compliance-review.md
P1-8）；dist/script 名 `mcp-huaweicloud-rds-pg` 遵循仓级惯例。暂不改动。

## 使用指引

### 前置条件

需要 Python 3.10+ 和 [uv](https://docs.astral.sh/uv/)。安装 uv：

**Linux/macOS:**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows:**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 安装

从源码安装并运行：

```bash
git clone https://github.com/huaweicloud/huaweicloud-mcp.git
cd huaweicloud-mcp/server/mcp_huaweicloud_rds_pg
uv sync --frozen
uv run mcp-huaweicloud-rds-pg          # stdio（默认）
uv run mcp-huaweicloud-rds-pg -t streamable-http   # 默认绑定 127.0.0.1:8000
```

包发布到 PyPI 后可一行启动：`uvx mcp-huaweicloud-rds-pg`（待发布）。

## 配置

### 环境变量

| 变量 | 必填 | 说明 | 默认值 |
|---|---|---|---|
| `HUAWEICLOUD_ACCESS_KEY` | 是 | 账号 AK | - |
| `HUAWEICLOUD_SECRET_KEY` | 是 | 账号 SK | - |
| `HUAWEICLOUD_REGION` | 是 | 资源所在区域（如 `cn-north-4`） | - |
| `HUAWEICLOUD_PROJECT_ID` | 否 | 手动覆盖 project_id（默认经 IAM 自动解析） | 自动解析 |
| `HUAWEICLOUD_DOMAIN_ID` | 否 | 账号级（全局）资源场景使用的域 ID；本服务用不到时无需设置（project 级凭证自动解析） | - |
| `HUAWEICLOUD_SECURITY_TOKEN` | 否 | STS 临时凭证 token | - |
| `HUAWEICLOUD_MCP_READ_ONLY` | 否 | `true` 拦截所有 WRITE/DANGEROUS 工具（全局只读熔断，推荐首跑） | `false` |
| `HUAWEICLOUD_MCP_RDS_PG_ENABLE_WRITES` | 否 | 本服务写开关（推荐新名）；`false` 禁写 | `true` |
| `HUAWEICLOUD_MCP_RDS_PG_STATE_FILE` | 否 | 两段式 plan 账本路径（推荐新名） | `~/.local/state/huaweicloud-rds-pg/plans.sqlite3` |
| `HUAWEICLOUD_MCP_RDS_PG_REQUESTS_DIR` | 否 | 密码 request 文件目录（推荐新名） | `~/.local/state/huaweicloud-rds-pg/requests` |
| `HUAWEICLOUD_MCP_RDS_PG_MIN_INTERVAL_SECONDS` | 否 | 云调用最小间隔（IAM 限流保护，推荐新名） | `0.2` |
| `RDS_PG_ENABLE_WRITES` | 否 | 同上（**旧名，已弃用**，新名优先） | `true` |
| `RDS_PG_STATE_FILE` | 否 | 同上（**旧名，已弃用**） | 同上 |
| `RDS_PG_REQUESTS_DIR` | 否 | 同上（**旧名，已弃用**） | 同上 |
| `RDS_PG_MIN_INTERVAL_SECONDS` | 否 | 同上（**旧名，已弃用**） | `0.2` |
| `HUAWEICLOUD_MCP_PROTECTED_IDS` | 否 | 护栏：受保护资源 ID（逗号分隔，命中即 block） | 空 |
| `HUAWEICLOUD_MCP_PROTECTED_NAMES` | 否 | 护栏：受保护资源名称（逗号分隔，命中即 block） | 空 |
| `HUAWEICLOUD_MCP_PROTECTED_TAGS` | 否 | 护栏：受保护标签（逗号分隔 `k` 或 `k=v`） | 空 |
| `HUAWEICLOUD_MCP_GUARDRAILS_CONFIG` | 否 | 复杂规则文件 `guardrails.yaml` 路径 | 空 |
| `HUAWEICLOUD_MCP_AUDIT_FILE` | 否 | 审计 JSONL 文件路径（审计始终开启，默认写 stderr） | 空 |
| `MCP_SERVER_PORT` | 否 | streamable-http 端口 | `8000` |
| `MCP_SERVER_HOST` | 否 | streamable-http 绑定地址（本服务默认收窄为 `127.0.0.1`，容器部署时显式设 `0.0.0.0`） | `127.0.0.1` |

### 本地安装运行（推荐）

按「快速开始」克隆仓库后，客户端直接指向本地路径（无网络依赖、连接池热路径最优）。本地 stdio 配置：

```json
{
    "mcpServers": {
        "huaweicloud-rds-pg": {
            "command": "uv",
            "args": ["run", "--directory", "/absolute/path/to/huaweicloud-mcp/server/mcp_huaweicloud_rds_pg", "mcp-huaweicloud-rds-pg"],
            "env": {
                "HUAWEICLOUD_ACCESS_KEY": "<你的AK>",
                "HUAWEICLOUD_SECRET_KEY": "<你的SK>",
                "HUAWEICLOUD_REGION": "cn-north-4"
            }
        }
    }
}
```

### uvx 运行（免克隆备选）

不想克隆源码时，用 uvx 直接从 git 拉取（每次冷启动较慢）。免克隆配置：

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
                "HUAWEICLOUD_ACCESS_KEY": "<你的AK>",
                "HUAWEICLOUD_SECRET_KEY": "<你的SK>",
                "HUAWEICLOUD_REGION": "cn-north-4"
            }
        }
    }
}
```

### PyPI 版（发布后）

包发布到 PyPI 后，免克隆直接安装运行（**待发布**）：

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
                "HUAWEICLOUD_ACCESS_KEY": "<你的AK>",
                "HUAWEICLOUD_SECRET_KEY": "<你的SK>",
                "HUAWEICLOUD_REGION": "cn-north-4"
            }
        }
    }
}
```

## 护栏与保护名单

护栏由 `huaweicloud_mcp_core.build_server` 自动装配，每个工具调用经过：只读检查 →
风险声明校验 → 保护规则（参数级匹配）→ confirm → 执行 → 输出脱敏（不可关）→
JSONL 审计。

**参数级匹配的已知盲区（重要）：** 保护规则的参数级匹配只覆盖工具参数中出现的
资源 ID、名称类参数与显式传入的标签。仅在云侧打了保护标签（或名称与参数不一致）
的资源，第一道防线可能放行。第二道防线弥补：所有变更类工具在执行前会
`assert_not_protected` 用云上真实属性（id/name/tags）再次校验；创建类工具
（create_pg_instance）对拟创建的实例名做名字级校验。此外域特定防线会拒绝绑定
AI 应用（Supabase/GraphRAG 等）的实例的实例级写操作。

**写默认开启建议：** 本服务写操作默认开启（开箱即用）。首次在生产账号运行建议
先只跑只读工具（或临时设 `HUAWEICLOUD_MCP_READ_ONLY=true`），确认清单与保护名单
配置无误后再放开写。

**配置保护名单的两种方式：**

环境变量（简单场景，逗号分隔）：

```bash
export HUAWEICLOUD_MCP_PROTECTED_IDS="instance-id-1,instance-id-2"
export HUAWEICLOUD_MCP_PROTECTED_NAMES="prod-keeper,pg-main"
export HUAWEICLOUD_MCP_PROTECTED_TAGS="protected=true,env=prod"
```

`guardrails.yaml`（复杂规则：按工具/风险/前缀/正则细分动作 block/confirm/warn；
完整样板见 [examples/guardrails.example.yaml](./examples/guardrails.example.yaml)）：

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

默认仅本机访问 `http://127.0.0.1:8000/mcp`（`/health` 探活）。远程部署应在网关前置 HTTPS 和客户端鉴权。

## 客户端兼容性

| 客户端 | 接入方式 | 说明 |
|---|---|---|
| Claude Code | stdio（`.mcp.json`） | 用 `uv run --directory ... mcp-huaweicloud-rds-pg`；基线配置见 [examples/client-claude-code.json](./examples/client-claude-code.json) |
| Cursor | stdio（`mcp.json`） | 同上基线；见 [examples/client-cursor.json](./examples/client-cursor.json) |
| Claude Desktop | stdio | 填入 Claude Desktop 的 MCP 配置文件，命令与上同 |
| 通用 MCP 客户端 | stdio 或 streamable-http | HTTP 模式 `uv run mcp-huaweicloud-rds-pg -t streamable-http`（默认 `127.0.0.1:8000`，`/health` 探活，`/mcp` 协议端点） |

## 示例

现成的客户端配置与护栏样板在 [examples/](./examples/) 目录（凭证一律占位符，
永不入库）：

- `client-claude-code.json` / `client-cursor.json` — stdio 基线配置
- `credentials.example.json` — 凭证文件占位模板（0600）
- `guardrails.example.yaml` — block/confirm/warn 三条规则样板

### 自然语言示例

将上述 JSON 配置填入 MCP 客户端并填入凭证，然后自然语言使用：

- "帮我规划一个新 PG 实例" → `plan_pg_instance_creation`（返回基线与决策清单）
- "创建它" → `write_pg_secret_request`（密码）→ `create_pg_instance`（confirm=false
  预览 → confirm=true 提交）
- "实例 123 状态怎么样" → `show_pg_instance` / `show_pg_instance_job`
- "把慢 SQL 拉出来看看，哪些最重" → `analyze_pg_slow_sql`（聚合 Top N）
- "重启 prod-db" → `reboot_pg_instance`（先返回预览，确认后执行）

## IAM 权限建议

- **只读起步（推荐首跑）**：系统策略 `RDS ReadOnlyAccess` + `CES ReadOnlyAccess`
  即可覆盖全部 READ 工具。
- **全量运维**：`RDS Administrator`（或按 Action 细化）+ `CES alarm:put`；
  生产环境建议把 Resource 收敛到具体实例列表。
- 403 `DBS.280015`（权限不足）：定位该工具所需 Action（以官方《权限及授权项
  说明》为准），在 IAM 控制台补授自定义策略；暂停执行，待用户确认授权生效后
  再重试原操作。
- 401 `APIGW.0301` 是 IAM 账号级限流锁定而非凭证错误：立即停止全部云调用
  （含只读——每次调用都在续锁），静默约 5 分钟后单次只读探测；恢复前
  严禁任何形式的自动重试。

## 测试

质量三件套（覆盖率门禁 cov≥80）：

```bash
uv run ruff check && uv run mypy && uv run pytest --cov
```

## 许可证

MIT
