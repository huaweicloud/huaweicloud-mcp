# RDS Supabase Data MCP Server（RDS Supabase 数据面）

> **语言切换：** [English](./README_en.md) | 中文

## 版本

当前版本：0.1.0；Python 3.10+；MCP Python SDK 2.x；传输：stdio 与 Streamable HTTP；
许可证：MIT（上游 TypeScript 项目的衍生链见仓库 NOTICE）。

## 概述

本服务器运行在共享 `huaweicloud_mcp_core` 运行时上：三层架构（tools → service →
client）、三级风险护栏（READ / WRITE / DANGEROUS 车道、只读模式、保护名单、结构化审计）
与库内加固版 `execute_sql` RPC 函数。全部工具名、参数、默认值、返回结构与错误消息与
上游 TypeScript 服务器保持一致；适配层在其上叠加平台护栏。


## 分类

数据库 / 托管 PostgreSQL 上的自建 Supabase / 运维自动化。

## 功能

- 38 个工具覆盖六大类——database / project / auth users / storage / platform /
  inspection——名称、参数、默认值、返回结构与错误消息稳定一致。
- 经 Kong 网关的 SQL 执行：加固版 `execute_sql` RPC（service-role 密钥）+ 库内
  `read_only` 语句白名单；不支持直连数据库。
- 共享核护栏：每工具风险车道、只读模式、guardrail 规则（block / confirm / warn）、
  保护名单、JSONL 审计、输出脱敏。
- tools-config 白名单（`{"enabledTools": [...]}`），语义与上游回退行为一致。
- 启动期探测加固版 `execute_sql` 函数：经管理控制台部署一次（见 execute_sql 章节），
  缺失时告警直至部署完成。
- 双传输（stdio 与 Streamable HTTP），标准运行入口。


## 工具清单

| 工具 | 场景 | 风险级别 | 注意事项 |
|---|---|---|---|
| `list_tables` | 按 schema 列出可访问的表 | READ | 按 schema 分组返回 |
| `list_extensions` | 列出已安装的 PostgreSQL 扩展 | READ | — |
| `execute_sql` | 经加固 RPC 执行任意 SQL（service-role 密钥）；部署 init.sql 迁移批与配套清理脚本（删除场景、按用户指定执行） | WRITE | 需 service-role 密钥；经库内加固函数执行（read_only 语句白名单），需先部署一次 `execute_sql` 加固 RPC 方法 |
| `get_database_connections` | pg_stat_activity 活跃客户端后端 | READ | — |
| `get_database_stats` | pg_stat_database + bgwriter 统计快照 | READ | PG ≥17 的 checkpoint 列由 pg_stat_checkpointer 提供（沿用历史字段名）；`buffers_backend`/`buffers_backend_fsync` 仅 ≤PG16 返回；返回体含 `server_version_num` |
| `get_project_url` | 返回配置的 Supabase 项目 URL | READ | — |
| `generate_typescript_types` | 经 Supabase CLI 生成 TS 类型 | WRITE | 依赖 PATH 中的 Supabase CLI |
| `rebuild_hooks` | 重启 pg_net worker | WRITE | 需安装 pg_net 扩展 |
| `verify_jwt_secret` | 检查 JWT secret 是否配置 | READ | — |
| `list_auth_users` | 经 auth admin API 列出用户 | READ | — |
| `get_auth_user` | 按 ID 查单个 auth 用户（auth admin API） | READ | — |
| `delete_auth_user` | 按 ID 删除 auth 用户（auth admin API） | WRITE | 需 service-role 密钥；删除不可逆，提前告知下游 |
| `create_auth_user` | 创建 auth 用户（auth admin API，GoTrue 负责哈希） | WRITE | — |
| `update_auth_user` | 更新 auth 用户字段（auth admin API） | WRITE | 需 service-role 密钥；密码字段仅可信环境使用 |
| `list_storage_buckets` | 列出存储桶（直连通道，本部署形态不可用） | READ | — |
| `list_storage_objects` | 按前缀列出桶内对象 | READ | 可按前缀过滤 |
| `list_realtime_publications` | 列出 publication（直连通道，本部署形态不可用） | READ | — |
| `list_cron_jobs` | 列出 pg_cron 任务（未装返回空） | READ | pg_cron 未安装时返回空 |
| `list_vector_indexes` | 列出 ivfflat / hnsw 索引 | READ | pgvector 未安装时返回空数组 |
| `get_advisors` | 安全 / 性能体检检查 | READ | 可识别缺失 RLS 等问题 |
| `get_storage_config` | 存储桶配置 | READ | — |
| `update_storage_config` | 更新桶限额 / MIME / 可见性 | WRITE | — |
| `list_table_columns` | 表列元数据 | READ | — |
| `list_indexes` | 索引定义与大小 | READ | 可按 schema / 表过滤 |
| `list_constraints` | PK / FK / UNIQUE / CHECK / EXCLUDE | READ | 可按 schema / 表 / 类型过滤 |
| `list_foreign_keys` | 外键关系 | READ | 可按 schema / 表过滤 |
| `list_rls_policies` | 行级安全策略 | READ | 可按 schema / 表过滤 |
| `list_triggers` | 表触发器 | READ | 可按 schema / 表过滤 |
| `list_database_functions` | 用户自定义函数 | READ | 可识别 SECURITY DEFINER 函数 |
| `get_function_definition` | 数据库函数完整源码 | READ | 重载函数需指定 argument_types |
| `get_trigger_definition` | 触发器完整定义 | READ | — |
| `get_rls_status` | 各表 RLS 启用状态 | READ | 可按 schema / 表过滤 |
| `list_available_extensions` | 可安装扩展 | READ | — |
| `get_cron_job_history` | pg_cron 执行历史 | READ | pg_cron 未安装时返回空 |
| `get_index_stats` | 单索引使用统计 | READ | — |
| `get_vector_index_stats` | 向量索引使用统计 | READ | — |
| `explain_query` | EXPLAIN（可选 ANALYZE） | READ | ANALYZE 模式会实际执行语句（含写操作） |
7 个工具改变状态（`WRITE`）：`execute_sql`、`generate_typescript_types`、
`rebuild_hooks`、`delete_auth_user`、`create_auth_user`、`update_auth_user`、
`update_storage_config`。上游工具不带
`confirm` 参数，因此没有工具归入 DANGEROUS——默认行为与 TypeScript 服务器完全一致。
需要显式二次确认的运维方可加 `confirm` guardrail 规则（见配置），不改变工具签名。


### execute_sql 通道与加固函数

`execute_sql` 以 service-role 密钥调用
`public.execute_sql(query, read_only)` RPC——唯一支持的 SQL 通道。数据库侧需预先部署
`execute_sql` 加固 RPC 方法（仅 service_role 可调用、库内 `read_only` 语句白名单、首关键词
分发、授权收敛）。经云管理通道（如 postgres-meta `/pg/query`）部署一次即可；服务器启动期
探测该函数，缺失时告警直至部署完成。


## 使用指引

### 前置条件

- Python 3.10+ 与 [uv](https://docs.astral.sh/uv/)
- 运行中的 RDS Supabase（或自建 Supabase）实例
- anon 密钥；执行 SQL 与 auth 管理需 service-role 密钥（唯一特权通道）
- 不支持直连数据库
- 可选：PATH 中的 Supabase CLI（`generate_typescript_types`）

**Linux/macOS 安装 uv：**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows 安装 uv：**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```


## 配置

### 环境变量

| 变量 | 必需 | 说明 |
|---|---|---|
| `HUAWEICLOUD_MCP_RDS_SUPABASE_URL` | 是 | Kong 网关地址：`http(s)://<rds_supabase_eip>:<rds_supabase_port>`——参数说明见「示例」节已填充案例 |
| `HUAWEICLOUD_MCP_RDS_SUPABASE_ANON_KEY` | 是 | 匿名密钥 |
| `HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY` | 否 | service-role 密钥；启用 RPC SQL 通道 |
| `HUAWEICLOUD_MCP_RDS_SUPABASE_AUTH_JWT_SECRET` | 否 | JWT secret（`verify_jwt_secret` 检查） |
| `RDS_HUAWEICLOUD_MCP_RDS_SUPABASE_WORKSPACE_PATH` | 否 | 文件输出的工作区根（默认 cwd） |
| `RDS_HUAWEICLOUD_MCP_RDS_SUPABASE_TOOLS_CONFIG` | 否 | `{"enabledTools": [...]}` JSON 白名单路径 |
| `HUAWEICLOUD_MCP_READ_ONLY` | 否 | `true` 拦截全部 WRITE 工具 |
| `HUAWEICLOUD_MCP_GUARDRAILS_CONFIG` | 否 | YAML guardrail 规则（block / confirm / warn） |
| `HUAWEICLOUD_MCP_PROTECTED_IDS` | 否 | 逗号分隔保护资源 ID |
| `HUAWEICLOUD_MCP_PROTECTED_NAMES` | 否 | 逗号分隔保护名称 |
| `HUAWEICLOUD_MCP_PROTECTED_TAGS` | 否 | 逗号分隔保护标签 |
| `HUAWEICLOUD_MCP_AUDIT_FILE` | 否 | JSONL 审计文件（审计恒写 stderr） |
| `MCP_SERVER_HOST` / `MCP_SERVER_PORT` | 否 | Streamable HTTP 监听（默认 0.0.0.0:8000） |

说明：

- 未配置 `HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY` 时，SQL 类工具返回配置错误；
  存储/公开化列表工具报告直连不支持（RPC 改造待做）；
  auth 用户工具经 auth admin API（仅需 service-role 密钥）。
- 护栏中间件会对输出中类密钥键名/值做脱敏（共享核安全属性，不可关闭）。
- `confirm` 规则示例——对每次 `execute_sql` 执行要求确认，工具签名不变：

```yaml
rules:
  - id: confirm-execute-sql
    action: confirm
    message: "Review the SQL statement before executing it."
    match:
      tools: ["execute_sql"]
```

### 凭证安全

密钥只经环境变量传入；严禁粘贴到 issue、日志或文档。泄露处置见仓库 SECURITY.md。


### 运行

#### 方式一：以 stdio 协议运行（推荐本地使用）

由 Agent 直接拉起本地进程，无需手动启动服务。已发布包经 uvx 拉起。

**通用格式**（Claude Desktop / Claude Code / Cursor / Windsurf / Cline / Trae / Gemini
CLI / VS Code Copilot 等主流客户端：顶层 `mcpServers`，`command` 字符串 + `args` 数组 +
`env` 对象）：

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

将各变量替换为实际值；生产环境建议锁定具体版本号，而非使用 `@latest`。尚未发布或需本地调试时，改用本地源码：

```json
{
  "mcpServers": {
    "rds-supabase": {
      "type": "stdio",
      "command": "uv",
      "args": ["--directory", "<仓库路径>/server/mcp_huaweicloud_rds_supabase",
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

其中 `<仓库路径>` 为源码仓库检出目录的绝对路径（该目录下应能看到
`server/mcp_huaweicloud_rds_supabase/`）。

**opencode 变体**（`opencode.json`：顶层为 `mcp.servers`，`command` 为**数组**、环境字段
名为 `environment`）：

```json
{
  "mcp": {
    "servers": {
      "rds-supabase": {
        "type": "local",
        "command": ["uv", "--directory", "<仓库路径>/server/mcp_huaweicloud_rds_supabase",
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

固化安装（可选）：已发布包用 `uv tool install mcp-huaweicloud-rds-supabase`；本地源码用
`uv tool install ./server/mcp_huaweicloud_rds_supabase`。更新重复执行并追加 `--reinstall`。

#### 方式二：以 Streamable HTTP 服务方式运行

适用于远程部署或多客户端共享同一服务的场景。

1. 获取代码并启动服务

```bash
git clone <源码仓库地址>
cd <源码仓库>/server/mcp_huaweicloud_rds_supabase
uv sync
HUAWEICLOUD_MCP_RDS_SUPABASE_URL=<网关地址> \
HUAWEICLOUD_MCP_RDS_SUPABASE_ANON_KEY=<anon-key> \
HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY=<service-role-key> \
MCP_SERVER_HOST=0.0.0.0 MCP_SERVER_PORT=8000 \
uv run mcp-huaweicloud-rds-supabase -t streamable-http
```

端点为 `/mcp`（默认监听 `0.0.0.0:8000`）。上游 TypeScript 的 HTTP 鉴权中间件
（JWT bearer、角色权限、CORS、限流）不在本移植范围内——stdio 是主传输；HTTP 模式
请自行在网络层防护，生产部署应在前置网关配置 HTTPS 与客户端鉴权。

2. 在 Agent 中配置 MCP（remote 形态；通用格式为 `type: "http"` + `url`，opencode 变体为
   `type: "remote"`）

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

3. 验证

配置完成后重启 Agent，确认 MCP Server 处于已连接状态：先调 `get_project_url` 返回
配置的网关地址，再以 `list_tables`（一个查询即可）确认 REST 通道与密钥全通。

注意事项
- 不同 Agent 的配置字段存在差异（例如 mcpServers / mcp、environment / env），具体请以对应 Agent 的官方文档为准。
- service_role Key 绕过 RLS：仅安装到可信环境，不入代码仓、不进对话。
- 选择建议：本地开发调试优先使用 stdio；需要远程访问时使用 Streamable HTTP 并自行加固网络层。

## 示例

### Cursor / Claude Desktop / Trae

将上述 JSON 配置填入 MCP 客户端并填入凭证，然后自然语言使用：

- "看看库里有哪些表" → `list_tables`
- "帮我执行这份 init.sql 迁移脚本" → `execute_sql`（迁移批部署）
- "检查一下行级安全开了没有" → `get_rls_status` + `get_advisors`（security 体检）
- "创建一个测试用户" → `create_auth_user`
- "这条 SQL 为什么慢？给我看看执行计划" → `explain_query`


### 已填充配置案例（未开 SSL、EIP 127.0.0.1）

`HUAWEICLOUD_MCP_RDS_SUPABASE_URL` 即 Kong 网关地址：`http(s)://<rds_supabase_eip>:<rds_supabase_port>`。

- `<rds_supabase_eip>`：RDS Supabase 应用绑定的弹性公网 IP——应用详情 `public_ip` 的值；未绑 EIP 时仅内网可达
- `<rds_supabase_port>`：Kong 网关统一入口端口，固定 **8443**
- `http(s)`：协议跟随应用 SSL 开关——开启用 `https`，未开用 `http`
- `<anon-key>`（`HUAWEICLOUD_MCP_RDS_SUPABASE_ANON_KEY`）：匿名 API Key——anon 角色 JWT，`eyJ` 开头
- `<service-role-key>`（`HUAWEICLOUD_MCP_RDS_SUPABASE_SERVICE_ROLE_KEY`）：service_role API Key（`eyJ` 开头的 JWT）——`execute_sql` 与用户管理必需；绕过 RLS，仅入可信环境

```json
{
  "mcpServers": {
    "rds-supabase": {
      "type": "stdio",
      "command": "uv",
      "args": ["--directory", "<仓库路径>/server/mcp_huaweicloud_rds_supabase",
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

### 工作流：摸底 schema，再核查 RLS 状态


先摸底 schema，再核查 RLS 状态：

1. `list_tables` → 发现 `public.students`
2. `get_rls_status` → 检查 RLS 是否启用
3. `get_advisors`（`type="security"`）→ 查看体检问题
4. `execute_sql`（`read_only=true`）→ 进一步 SELECT 排查


## 客户端兼容性

| 客户端 | 传输 | 说明 |
|---|---|---|
| Claude Desktop / Claude Code / Cursor / Windsurf / Cline / Trae / Gemini CLI / VS Code Copilot | stdio | 通用 `mcpServers` 格式（`command` 字符串 + `args` 数组 + `env` 对象） |
| opencode | stdio | `opencode.json` 的 `mcp.servers.*` 结构：`command` 为数组、环境字段为 `environment`；保存配置后重启 Agent 连接 |
| HTTP 客户端 | Streamable HTTP | 通用 `type: "http"`（opencode 为 `"remote"`）+ `url`；端点 `/mcp`；需网络层鉴权 |

## 权限

- 只读操作：anon 密钥 + RPC 通道所需 service-role 密钥。
- 写操作（7 个 WRITE 工具）：service-role 密钥（唯一特权通道）；巡检类 Agent 建议
  `HUAWEICLOUD_MCP_READ_ONLY=true`。
- 仅需 service-role 密钥（RPC + auth admin API 双通道）。

## 开发、测试与发布

```bash
uv sync --frozen --all-packages --all-groups
uv run --package mcp-huaweicloud-rds-supabase ruff check server/mcp_huaweicloud_rds_supabase/src server/mcp_huaweicloud_rds_supabase/tests
(cd server/mcp_huaweicloud_rds_supabase && uv run --package mcp-huaweicloud-rds-supabase mypy src)
uv run --package mcp-huaweicloud-rds-supabase pytest server/mcp_huaweicloud_rds_supabase/tests
uv build --package huaweicloud-mcp-core && uv build --package mcp-huaweicloud-rds-supabase
```

## 贡献与支持

见仓库根 CONTRIBUTING.md。安全问题按 SECURITY.md 私密上报；严禁在 issue 中粘贴密钥。

## 许可证

MIT。Python 实现衍生自 MIT 许可的上游 `rds-supabase-mcp`（HenkDz 及贡献者）；见
NOTICE。
