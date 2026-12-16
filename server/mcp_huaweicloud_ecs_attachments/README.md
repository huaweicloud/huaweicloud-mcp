# ECS Attachments MCP Server（弹性云服务器外设管理）

> **语言切换：** [English](./README_en.md) | 中文

## 版本

0.1.0

## 概述

华为云 ECS 外设管理的 MCP Server。挂载/卸载磁盘、网卡、公网 IP，变更安全组。所有变更类工具都遵循两段式确认协议：第一次调用只返回预览，必须显式传 confirm=true 才会真正执行。

## 分类

计算 / 弹性云服务器

## 功能

- 查询数据盘列表和安全组列表
- 挂载 / 卸载数据盘
- 扩容磁盘容量（非服务器规格）
- 挂载 / 卸载网卡
- 绑定 / 解绑公网 IP
- 变更安全组
- 所有变更工具执行两段式确认：先预览，传 confirm=true 才执行

## 工具清单

| 工具 | 场景 | 风险级别 | API 文档 |
|---|---|---|---|
| list_volumes | 查询数据盘列表 | READ | ListVolumes |
| list_security_groups | 查询安全组列表 | READ | NovaListSecurityGroups |
| attach_volume | 挂载数据盘 | WRITE | AttachServerVolume |
| detach_volume | 卸载数据盘 | WRITE | DetachServerVolume |
| resize_volume | 扩容磁盘（非服务器规格） | WRITE | ResizeVolume |
| attach_nic | 挂载网卡 | WRITE | NovaAttachInterface |
| detach_nic | 卸载网卡 | WRITE | NovaDetachInterface |
| associate_eip | 绑定公网 IP | WRITE | NovaAssociateFloatingip |
| disassociate_eip | 解绑公网 IP | WRITE | NovaDisassociateFloatingip |
| change_security_groups | 变更安全组 | WRITE | NovaAssociateSecurityGroup |

## 使用指引

### 前置条件
- Python 3.10+
- UV

### 安装

    git clone <仓库地址>
    cd huaweicloud-mcp/server/mcp_huaweicloud_ecs_attachments
    uv sync
    uv run mcp-server-ecs-attachments
    uv run mcp-server-ecs-attachments -t streamable-http

### 使用 uvx

PyPI 版：

    {"mcpServers":{"huaweicloud-ecs-attachments":{"command":"uvx","args":["mcp-server-ecs-attachments"],"env":{"HUAWEICLOUD_ACCESS_KEY":"","HUAWEICLOUD_SECRET_KEY":"","HUAWEICLOUD_REGION":""}}}}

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

- "列一下服务器 srv-001 上的盘" -> list_volumes
- "给服务器 srv-001 挂载云盘 vol-001" -> attach_volume
- "把云盘 vol-001 扩容到 100GB" -> resize_volume
- "给服务器 srv-001 挂载网卡，子网 sub-001" -> attach_nic
- "给服务器 srv-001 分配公网 IP" -> associate_eip
- "变更服务器 srv-001 的安全组" -> change_security_groups

## 许可证

MIT
