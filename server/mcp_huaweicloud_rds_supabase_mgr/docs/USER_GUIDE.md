# RDS Supabase 管理面 MCP 用户指南

本指南让你在支持本地 MCP 的主流助手（Claude Desktop / Claude Code / Cursor / Windsurf /
Cline / Trae / Gemini CLI / VS Code Copilot / opencode 等）中，用自然语言管理华为云 RDS
Supabase 应用（创建编排、EIP、SSL、OBS 存储、认证配置、应用启停与删除）。已发布包经
uvx 一条命令拉起，无需克隆源码；本地源码方式跨平台（macOS / Linux / Windows）。先完成
接入，再验证真实云访问。

## 1. 前置条件

- [uv](https://docs.astral.sh/uv/)（uvx 随 uv 附带）；本地源码方式另需 Python 3.10+ 与本仓检出
- 华为云 AK/SK（`HUAWEICLOUD_ACCESS_KEY` / `HUAWEICLOUD_SECRET_KEY`），区域 `HUAWEICLOUD_REGION`
  ——三者**必须全部显式配置**：Region 缺失时服务入口与项目无法推导；区域为连接级配置，
  创建后切换需修改配置并重启 Agent（常见区域：cn-north-4 北京四 / cn-east-3 上海一 /
  cn-southwest-1 贵阳一）
- 安全组、EIP、OBS 相关工具需本机安装 hcloud（KooCLI）并接受首次运行隐私协议

## 2. 安装并启动

**已发布包（推荐，免克隆）**：

```bash
uvx mcp-huaweicloud-rds-supabase-mgr --help   # 验证入口可用
```

固化安装（可选）：`uv tool install mcp-huaweicloud-rds-supabase-mgr`；本地源码用
`uv tool install ./server/mcp_huaweicloud_rds_supabase_mgr`。更新重复执行并追加 `--reinstall`。

**本地源码**（未发布版本或本地调试）：

```bash
cd server/mcp_huaweicloud_rds_supabase_mgr
uv sync
uv run mcp-huaweicloud-rds-supabase-mgr --help   # 验证入口可用
```

stdio 为默认传输；`-t streamable-http` 可切换远程模式（`MCP_SERVER_HOST`/`MCP_SERVER_PORT`
控制监听地址，默认 `0.0.0.0:8000`，端点 `/mcp`；生产部署应在前置网关配置 HTTPS 与客户端鉴权）。

## 3. 客户端接入

### 3.1 stdio（推荐本地使用，由 Agent 直接拉起进程）

**通用格式**（Claude Desktop / Claude Code / Cursor / Windsurf / Cline / Trae / Gemini
CLI / VS Code Copilot：顶层 `mcpServers`，`command` 字符串 + `args` 数组 + `env` 对象）。

已发布包（生产环境建议锁定具体版本号，而非使用 `@latest`）：

```json
{
  "mcpServers": {
    "mcp_huaweicloud_rds_supabase_mgr": {
      "type": "stdio",
      "command": "uvx",
      "args": ["mcp-huaweicloud-rds-supabase-mgr@latest"],
      "env": {
        "HUAWEICLOUD_ACCESS_KEY": "<AK>",
        "HUAWEICLOUD_SECRET_KEY": "<SK>",
        "HUAWEICLOUD_REGION": "<区域，必填，例如 cn-east-3>"
      }
    }
  }
}
```

本地源码（`<仓库路径>` 为源码仓库检出目录的绝对路径，该目录下应能看到
`server/mcp_huaweicloud_rds_supabase_mgr/`）：

```json
{
  "mcpServers": {
    "mcp_huaweicloud_rds_supabase_mgr": {
      "type": "stdio",
      "command": "uv",
      "args": ["--directory", "<仓库路径>/server/mcp_huaweicloud_rds_supabase_mgr", "run", "mcp-huaweicloud-rds-supabase-mgr"],
      "env": {
        "HUAWEICLOUD_ACCESS_KEY": "<AK>",
        "HUAWEICLOUD_SECRET_KEY": "<SK>",
        "HUAWEICLOUD_REGION": "<区域，必填，例如 cn-east-3>"
      }
    }
  }
}
```

**opencode 变体**（`opencode.json`：顶层为 `mcp.servers`，`command` 为**数组**、环境字段
名为 `environment`）：

```json
{
  "mcp": {
    "servers": {
      "mcp_huaweicloud_rds_supabase_mgr": {
        "type": "local",
        "command": ["uvx", "mcp-huaweicloud-rds-supabase-mgr@latest"],
        "environment": {
          "HUAWEICLOUD_ACCESS_KEY": "<AK>",
          "HUAWEICLOUD_SECRET_KEY": "<SK>",
          "HUAWEICLOUD_REGION": "<区域，必填，例如 cn-east-3>"
        }
      }
    }
  }
}
```

（本地源码把 `command` 数组换为 `["uv", "--directory", "<仓库路径>/server/mcp_huaweicloud_rds_supabase_mgr", "run", "mcp-huaweicloud-rds-supabase-mgr"]`。）

### 3.2 Streamable HTTP（远程部署或多客户端共享同一服务）

先启动服务（凭据随服务进程环境注入，见第 2 节），再在 Agent 中配置 remote 形态——
通用格式为 `type: "http"` + `url`（opencode 变体为 `type: "remote"`）：

```json
{
  "mcpServers": {
    "mcp_huaweicloud_rds_supabase_mgr": {
      "type": "http",
      "url": "http://127.0.0.1:8000/mcp"
    }
  }
}
```

### 3.3 连接验证

配置完成后重启 Agent，在 MCP 面板确认已连接（实际工具列表应包含 58 个工具）：先调
`get_supabase_capabilities` 确认能力边界并核对返回的 `active_region` 与预期局点一致，
再以 `list_supabase_applications`（limit=1）验证凭据、端点与项目全通。只读防护默认关闭
（`HUAWEICLOUD_MCP_READ_ONLY` 默认 `false`），客户可按安全场景自行开启。

## 4. 凭据与端点

- 凭据一律走华为云 SDK Core 签名（AK/SK，可选 STS `HUAWEICLOUD_SECURITY_TOKEN`），凭据经可信宿主环境注入，不作为工具参数；建议经环境变量注入，避免密钥明文写入配置文件并提交仓库。
- 项目 ID 缺省时经 IAM 自动发现；RDS 服务入口按区域自动推导为 `https://rds.<region>.myhuaweicloud.com`，可用 `HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_ENDPOINT` 显式覆盖。

## 5. 首次验证（本地源码检出场景）

无云凭据也能跑离线协议自检（推荐第一步）：

```bash
uv run python -m mcp_huaweicloud_rds_supabase_mgr.diagnostics offline
uv run python -m mcp_huaweicloud_rds_supabase_mgr.diagnostics check      # 配置语法检查
uv run python -m mcp_huaweicloud_rds_supabase_mgr.diagnostics discover   # 用 AK/SK 列 IAM 项目与候选入口
```

- `offline`：不触网验证工具发现与两段式协议；`check`：本地配置语法；`discover`：用现有凭据查询 IAM 项目清单并按区域推导候选入口，输出 `suggested_env` 供勾选，追加 `--probe` 做一次只读可达性探测。显式配置的端点优先；探测可达不等于权限与生产验收。
- 诊断摘要不含资源响应值与凭据；成功读取不等于任务完成。CLI 所需模式变量须与客户端配置一致（若客户端开启了只读防护，另设 `HUAWEICLOUD_MCP_READ_ONLY=true` 保持一致。PowerShell 用 `$env:` 同名设置）。
- uvx 已发布包无需本地自检：连接验证直接按 3.3 节在客户端内完成。

## 6. 常见问题

| 现象 | 处置 |
|---|---|
| `/mcp` 无连接 | 检查 command/args 路径与 uv 可执行位置；本地源码方式 `--directory` 指向本包目录 |
| 工具调用报 `MCP_PROJECT_NOT_FOUND` | 在控制台 "我的凭证 > 项目列表" 查项目 ID，显式设置 `HUAWEICLOUD_PROJECT_ID` |
| 写操作全部被拦 | 只读防护已开启（`HUAWEICLOUD_MCP_READ_ONLY=true`），客户按需自行关闭 |
| 安全组/EIP/OBS 工具报 hcloud 缺失 | 本机安装 hcloud 并接受首次运行隐私协议；`HCLOUD_BIN` 可显式指定二进制位置 |
| HTTP(S) 代理拦截华为云域名致请求失败 | 将华为云域名加入代理例外（如 `NO_PROXY=.myhuaweicloud.com`），或设 `REQUESTS_CA_BUNDLE` 指向完整 CA 捆绑文件 |
| 任务受理后无进展 | 变更为异步任务，用 `show_operation_job_status` / `wait_operation_job_complete` 跟踪 job_id 至终态，业务结果回读资源核实 |

注：不同 Agent 的配置字段存在差异（例如 `mcpServers` / `mcp` 顶层、`env` / `environment`
字段名），具体以对应 Agent 的官方文档为准；本地开发调试优先使用 stdio，需要远程访问或
多客户端共享时使用 Streamable HTTP。
