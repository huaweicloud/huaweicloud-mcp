# ECS Operations MCP Server（弹性云服务器运行态变更）

> **语言切换：** [English](./README_en.md) | 中文

## 版本

0.1.0

## 概述

华为云 ECS 运行态变更的 MCP Server。让 MCP 客户端执行开机、关机、重启、变更规格、重装系统、重置密码等运行态操作。所有变更类工具都遵循两段式确认协议：第一次调用只返回预览，必须显式传 confirm=true 才会真正执行。

## 分类

计算 / 弹性云服务器

## 功能

- 开机 / 关机（SOFT/HARD）/ 重启一台或多台云服务器
- 变更服务器规格（CPU/内存），非磁盘扩容
- 重装操作系统（清空系统盘数据）
- 重置服务器登录密码
- 所有变更工具执行两段式确认：先预览，传 confirm=true 才执行

## 工具清单

| 工具 | 场景 | 风险级别 | API 文档 |
|---|---|---|---|
| start_server | 开机 | WRITE | BatchStartServers |
| stop_server | 关机（SOFT/HARD） | WRITE | BatchStopServers |
| reboot_server | 重启 | WRITE | BatchRebootServers |
| resize_server | 变更规格（CPU/内存，非磁盘） | WRITE | BatchResizeServers |
| change_os | 重装系统（清空系统盘） | WRITE | ReinstallServerWithCloudInit |
| reset_password | 重置密码 | DANGEROUS | BatchResetServersPassword |

## 使用指引

### 前置条件
- Python 3.10+
- UV

### 安装

    git clone <仓库地址>
    cd huaweicloud-mcp/server/mcp_huaweicloud_ecs_operations
    uv sync
    uv run mcp-server-ecs-operations
    uv run mcp-server-ecs-operations -t streamable-http

### 使用 uvx

PyPI 版：

    {"mcpServers":{"huaweicloud-ecs-operations":{"command":"uvx","args":["mcp-server-ecs-operations"],"env":{"HUAWEICLOUD_ACCESS_KEY":"","HUAWEICLOUD_SECRET_KEY":"","HUAWEICLOUD_REGION":""}}}}

git 仓库版：

    {"mcpServers":{"huaweicloud-ecs-operations":{"command":"uvx","args":["--from","git+https://github.com/<org>/huaweicloud-mcp#subdirectory=server/mcp_huaweicloud_ecs_operations","mcp-server-ecs-operations"],"env":{"HUAWEICLOUD_ACCESS_KEY":"","HUAWEICLOUD_SECRET_KEY":"","HUAWEICLOUD_REGION":""}}}}

## 配置

### 环境变量

| 变量 | 必填 | 说明 | 默认值 |
|---|---|---|---|
| HUAWEICLOUD_ACCESS_KEY | 是 | 账号 AK | - |
| HUAWEICLOUD_SECRET_KEY | 是 | 账号 SK | - |
| HUAWEICLOUD_REGION | 是 | 资源所在区域 | - |
| HUAWEICLOUD_PROJECT_ID | 否 | 项目 ID（不填时自动 IAM 解析） | 自动 |
| HUAWEICLOUD_ENDPOINT | 否 | 覆盖 ECS 接入点 | 自动 |
| HUAWEICLOUD_MCP_READ_ONLY | 否 | true 拦截所有写操作 | false |
| HUAWEICLOUD_MCP_PROTECTED_IDS | 否 | 受保护资源 ID | 空 |

### 两段式确认

所有变更类工具支持 confirm 参数。confirm=false（默认）只返回预览，confirm=true 才执行。resize_server 需要服务器处于关机状态。change_os 会清空系统盘数据。reset_password 需要服务器处于关机状态。

## 示例

- "帮我开机 srv-001" -> start_server（先预览，确认才执行）
- "关机 srv-001 和 srv-002，用硬关机" -> stop_server
- "把 srv-001 的规格变更到 c7.large.4" -> resize_server
- "给 srv-001 重装系统到 Ubuntu 22.04" -> change_os
- "重置 srv-001 的密码" -> reset_password

## 许可证

MIT
