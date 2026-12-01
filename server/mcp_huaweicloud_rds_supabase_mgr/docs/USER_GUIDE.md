# RDS Supabase 管理面 MCP 用户指南

本指南让你在 Claude Code 等支持本地 MCP 的助手中，用自然语言管理华为云 RDS Supabase 应用（创建编排、EIP、SSL、OBS 存储、认证配置、应用启停与删除）。安装采用本仓统一的本地模板，跨平台（macOS / Linux / Windows）。先完成本地接入，再验证真实云访问。

## 1. 前置条件

- Python 3.10+ 与 [uv](https://docs.astral.sh/uv/)
- 华为云 AK/SK（`HUAWEICLOUD_ACCESS_KEY` / `HUAWEICLOUD_SECRET_KEY`，区域 `HUAWEICLOUD_REGION`）
- 安全组、EIP、OBS 相关工具需本机安装 hcloud（KooCLI）并接受首次运行隐私协议

## 2. 安装并启动

在本仓根目录执行：

```bash
cd server/mcp_huaweicloud_rds_supabase_mgr
uv sync
uv run mcp-huaweicloud-rds-supabase-mgr --help   # 验证入口可用
```

stdio 为默认传输；`-t streamable-http` 可切换远程模式（`MCP_SERVER_HOST`/`MCP_SERVER_PORT` 控制监听地址）。

## 3. 客户端接入（stdio）

```json
{
  "mcpServers": {
    "mcp_huaweicloud_rds_supabase_mgr": {
      "command": "uv",
      "args": ["--directory", "<仓库路径>/server/mcp_huaweicloud_rds_supabase_mgr", "run", "mcp-huaweicloud-rds-supabase-mgr"],
      "env": {
        "HUAWEICLOUD_ACCESS_KEY": "<AK>",
        "HUAWEICLOUD_SECRET_KEY": "<SK>",
        "HUAWEICLOUD_REGION": "<区域，例如 cn-east-3>"
      }
    }
  }
}
```

重载客户端后输入 `/mcp` 检查连接；实际工具列表应包含 58 个工具。只读防护默认关闭（`HUAWEICLOUD_MCP_READ_ONLY` 默认 `false`），客户可按安全场景自行开启。

## 4. 凭据与端点

- 凭据一律走华为云 SDK Core 签名（AK/SK，可选 STS `HUAWEICLOUD_SECURITY_TOKEN`），凭据经可信宿主环境注入，不作为工具参数。
- 项目 ID 缺省时经 IAM 自动发现；RDS 服务入口按区域自动推导为 `https://rds.<region>.myhuaweicloud.com`，可用 `HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_ENDPOINT` 显式覆盖。

## 5. 首次验证

无云凭据也能跑离线协议自检（推荐第一步）：

```bash
uv run python -m mcp_huaweicloud_rds_supabase_mgr.diagnostics offline
uv run python -m mcp_huaweicloud_rds_supabase_mgr.diagnostics check      # 配置语法检查
uv run python -m mcp_huaweicloud_rds_supabase_mgr.diagnostics discover   # 用 AK/SK 列 IAM 项目与候选入口
```

- `offline`：不触网验证工具发现与两段式协议；`check`：本地配置语法；`discover`：用现有凭据查询 IAM 项目清单并按区域推导候选入口，输出 `suggested_env` 供勾选，追加 `--probe` 做一次只读可达性探测。显式配置的端点优先；探测可达不等于权限与生产验收。
- 诊断摘要不含资源响应值与凭据；成功读取不等于任务完成。CLI 所需模式变量须与客户端配置一致（若客户端开启了只读防护，另设 `HUAWEICLOUD_MCP_READ_ONLY=true` 保持一致。PowerShell 用 `$env:` 同名设置）。

## 6. 常见问题

| 现象 | 处置 |
|---|---|
| `/mcp` 无连接 | 检查 command/args 路径与 uv 可执行位置；`--directory` 指向本包目录 |
| 工具调用报 `MCP_PROJECT_NOT_FOUND` | 在控制台 "我的凭证 > 项目列表" 查项目 ID，显式设置 `HUAWEICLOUD_PROJECT_ID` |
| 写操作全部被拦 | 只读防护已开启（`HUAWEICLOUD_MCP_READ_ONLY=true`），客户按需自行关闭 |
| 安全组/EIP/OBS 工具报 hcloud 缺失 | 本机安装 hcloud 并接受首次运行隐私协议；`HCLOUD_BIN` 可显式指定二进制位置 |
| 任务受理后无进展 | 变更为异步任务，用 `show_operation_job_status` / `wait_operation_job_complete` 跟踪 job_id 至终态，业务结果回读资源核实 |
