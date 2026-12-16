# ECS Extras MCP Server（弹性云服务器属性类扩展）

> **语言切换：** [English](./README_en.md) | 中文

## 版本

0.1.0

## 概述

华为云 ECS 属性类扩展的 MCP Server。管理服务器元数据和标签。所有变更类工具都遵循两段式确认协议：第一次调用只返回预览，必须显式传 confirm=true 才会真正执行。

## 分类

计算 / 弹性云服务器

## 功能

- 设置 / 删除服务器元数据键值对
- 添加 / 移除服务器标签
- 所有变更工具执行两段式确认：先预览，传 confirm=true 才执行
- 预留扩展空间：未来可加入自动恢复策略、自定义脚本注入、云监控配置等属性类操作

## 工具清单

| 工具 | 场景 | 风险级别 | API 文档 |
|---|---|---|---|
| set_server_metadata | 设置/更新元数据 | WRITE | UpdateServerMetadata |
| delete_server_metadata | 删除元数据 | WRITE | DeleteServerMetadata |
| add_server_tags | 添加标签 | WRITE | BatchCreateServerTags |
| remove_server_tags | 移除标签 | WRITE | BatchDeleteServerTags |

## 使用指引

### 前置条件
- Python 3.10+
- UV

### 安装

    git clone <仓库地址>
    cd huaweicloud-mcp/server/mcp_huaweicloud_ecs_extras
    uv sync
    uv run mcp-server-ecs-extras
    uv run mcp-server-ecs-extras -t streamable-http

### 使用 uvx

PyPI 版：

    {"mcpServers":{"huaweicloud-ecs-extras":{"command":"uvx","args":["mcp-server-ecs-extras"],"env":{"HUAWEICLOUD_ACCESS_KEY":"","HUAWEICLOUD_SECRET_KEY":"","HUAWEICLOUD_REGION":""}}}}

## 配置

### 环境变量

| 变量 | 必填 | 说明 | 默认值 |
|---|---|---|---|
| HUAWEICLOUD_ACCESS_KEY | 是 | 账号 AK | - |
| HUAWEICLOUD_SECRET_KEY | 是 | 账号 SK | - |
| HUAWEICLOUD_REGION | 是 | 资源所在区域 | - |
| HUAWEICLOUD_PROJECT_ID | 否 | 项目 ID（不填时自动 IAM 解析） | 自动 |
| HUAWEICLOUD_ENDPOINT | 否 | 覆盖接入点 | 自动 |
| HUAWEICLOUD_MCP_READ_ONLY | 否 | true 拦截所有写操作 | false |
| HUAWEICLOUD_MCP_PROTECTED_IDS | 否 | 受保护资源 ID | 空 |

### 两段式确认

所有变更类工具支持 confirm 参数。confirm=false（默认）只返回预览，confirm=true 才执行。

## 示例

- "给服务器 srv-001 设置元数据 env=prod" -> set_server_metadata
- "删除服务器 srv-001 的元数据键 env" -> delete_server_metadata
- "给服务器 srv-001 添加标签 owner=dev-team env=test" -> add_server_tags
- "移除服务器 srv-001 的标签 env" -> remove_server_tags

## 许可证

MIT
