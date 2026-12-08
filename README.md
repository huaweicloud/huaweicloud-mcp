<h1 align="center">HuaweiCloud MCP</h1>

<p align="center">
  华为云 MCP Server 仓库<br/>
  为每个华为云服务提供场景化的 MCP 工具，支持本地（stdio）与远程（streamable-http）部署。
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT" />
  <img src="https://badge.mcpx.dev?type=server" alt="MCP Server" title="MCP Server" />
  <img src="https://img.shields.io/badge/Python-%3E%3D3.10-3776AB?logo=python&logoColor=white" alt="Python >= 3.10" />
</p>

<p align="center">
  <a href="./README_en.md">English</a> ·
  <strong>简体中文</strong> ·
  <a href="./CONTRIBUTING.md">贡献指南</a> ·
  <a href="https://github.com/huaweicloud/huaweicloud-mcp/issues">反馈问题</a>
</p>

---

## MCP Server 列表

### 管理与治理

- **[RFS MCP](server/mcp_huaweicloud_rfs/README.md)**：资源编排服务——HCL 模板一键部署为资源栈、
  执行计划干跑预览、失败部署根因诊断、安全下线。
- **[RC MCP](server/mcp_huaweicloud_rc/README.md)**：资源中心——全局资源检索与分组管理、资源关系
  查询、ResourceQL 高级查询。

### 计算

- **[ECS Readonly MCP](server/mcp_huaweicloud_ecs_readonly)**：弹性云服务器只读——实例数量 / 开关机状态 / 规格用量 /
  运行中 vCPU 与内存 / 公网私网 IP 的只读盘点，面向周期性资源审计场景。
- **[ECS Lifecycle MCP](server/mcp_huaweicloud_ecs_lifecycle)**：弹性云服务器生命周期——
  创建（包周期/按需，智能默认 + user_data/EIP）、修改、删除、详情 / 列表 /
  异步任务查询、镜像 / 规格 / 密钥对推导查询。所有变更工具强制两段式确认
  （先预览，`confirm=true` 才执行），执行前再过一遍保护规则——agent 绝不自作主张。

### 数据库

- **[GaussDB MCP](server/mcp_huaweicloud_gaussdb/README.md)**：主要能力包含实例管理、备份、参数管理、慢 SQL 分析和监控。
- **[RDS PG MCP](server/mcp_huaweicloud_rds_pg/README.md)**：RDS for PostgreSQL 实例全生命周期运维——实例（创建/重启/停机/变配/扩容）、备份、库账号与授权、网络与安全组/EIP、监控告警、日志、参数、插件。全部写工具两段式提交（预览 → `confirm=true` + plan_id 执行）、PlanStore 重放保护、生产实例保护名单。

### AI应用

- **[RDS Supabase 管理面 MCP](server/mcp_huaweicloud_rds_supabase_mgr/README.md)**：RDS Supabase云托管BaaS开发平台的应用全生命周期编排（58 个工具）——创建编排与场景化创建（新建实例或挂载已有 PostgreSQL）、规格/磁盘/网络/安全组发现、EIP 购买与绑定、SSL 证书盘点与购买、OBS 存储对接、邮箱与 GitHub 登录配置、API Key 受控交付、包周期订单支付、应用与托管实例启停重启、密码/SSL/安全组变更、应用删除与关联资源清理。写操作一律两段式提交（预览 → `confirm=true` + plan_id 执行），密钥值不进对话，删除类四层防误校验。
- **[RDS Supabase 数据面 MCP](server/mcp_huaweicloud_rds_supabase/README.md)**：RDS Supabase云托管BaaS开发平台的数据库面操作（38 个工具）——经 Kong 网关执行 SQL 与部署 init.sql 迁移（加固版 `execute_sql` RPC + 库内只读语句白名单，不直连数据库）、表结构/索引/外键/RLS/触发器/函数查询、Auth 用户管理、Storage 存储桶配置、安全与性能体检、EXPLAIN 执行计划分析。READ/WRITE/DANGEROUS 风险分道、只读模式、保护名单、JSONL 审计与输出脱敏全程生效。

## 开发者文档

完整开发指南见 [docs/development/](docs/development/README.md)，按功能特性拆为 10 篇：核心包逐模块 API、
工具场景化方法论、service/client 层、护栏、输出错误、三层测试、从零建服务实战、
工程化与发布。参考实现：`server/mcp_huaweicloud_rfs/`（含
完整测试）；脚手架：`docs/development/template/`。

## 核心能力（所有服务共享）

- 简化认证：`HUAWEICLOUD_ACCESS_KEY / SECRET_KEY / REGION`，project_id 经 IAM 自动解析
- 安全护栏：风险分级（READ/WRITE/DANGEROUS）、DANGEROUS 二次确认、资源保护名单、
  输出脱敏、结构化审计（默认开启）
- 输出治理：结构化 JSON + token 预算（默认 20 条、字段白名单、超长截断）
- 只读模式：`HUAWEICLOUD_MCP_READ_ONLY=true` 一键拦截全部写操作

## 快速开始

```bash
cd server/mcp_huaweicloud_rfs
uv sync
export HUAWEICLOUD_ACCESS_KEY=... HUAWEICLOUD_SECRET_KEY=... HUAWEICLOUD_REGION=cn-north-4
uv run mcp-huaweicloud-rfs
```

## 新服务接入

参见 [docs/08-new-service-walkthrough.md](docs/development/08-new-service-walkthrough.md)：
提 issue → 复制脚手架模板 → 三层开发 → 自测 → 双语 README → PR 审查。

## License

MIT
