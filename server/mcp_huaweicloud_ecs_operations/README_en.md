# ECS Operations MCP Server

> **Language:** [Chinese](./README.md) | English

## Version

0.1.0

## Overview

MCP Server for Huawei Cloud ECS runtime operations. Start, stop, reboot, resize, change OS, reset password on cloud servers. All mutating tools follow two-phase confirm: preview first, confirm=true to execute.

## Category

Compute / Elastic Cloud Server

## Features

- Start / stop (SOFT/HARD) / reboot one or more servers
- Resize server flavor (CPU/RAM), NOT disk size
- Reinstall OS (erases system disk data)
- Reset server login password
- All mutating tools use two-phase confirm protocol
- Cross-MCP disambiguation: resize_server changes CPU/RAM vs resize_volume changes disk

## Available Tools

| Tool | Scenario | Risk | API |
|---|---|---|---|
| start_server | Power on servers | WRITE | BatchStartServers |
| stop_server | Shut down servers (SOFT/HARD) | WRITE | BatchStopServers |
| reboot_server | Reboot servers | WRITE | BatchRebootServers |
| resize_server | Change server flavor (CPU/RAM, NOT disk) | WRITE | BatchResizeServers |
| change_os | Reinstall OS (erases system disk) | WRITE | ReinstallServerWithCloudInit |
| reset_password | Reset login password | DANGEROUS | BatchResetServersPassword |

## Usage Guide

### Prerequisites
- Python 3.10+
- UV

### Installation

    git clone <repo>
    cd huaweicloud-mcp/server/mcp_huaweicloud_ecs_operations
    uv sync
    uv run mcp-server-ecs-operations
    uv run mcp-server-ecs-operations -t streamable-http

### Run with uvx

PyPI: {"mcpServers":{"huaweicloud-ecs-operations":{"command":"uvx","args":["mcp-server-ecs-operations"],"env":{"HUAWEICLOUD_ACCESS_KEY":"","HUAWEICLOUD_SECRET_KEY":"","HUAWEICLOUD_REGION":""}}}}

git: {"mcpServers":{"huaweicloud-ecs-operations":{"command":"uvx","args":["--from","git+https://github.com/<org>/huaweicloud-mcp#subdirectory=server/mcp_huaweicloud_ecs_operations","mcp-server-ecs-operations"],"env":{"HUAWEICLOUD_ACCESS_KEY":"","HUAWEICLOUD_SECRET_KEY":"","HUAWEICLOUD_REGION":""}}}}

## Configuration

### Environment Variables

| Variable | Required | Description | Default |
|---|---|---|---|
| HUAWEICLOUD_ACCESS_KEY | Yes | Account AK | - |
| HUAWEICLOUD_SECRET_KEY | Yes | Account SK | - |
| HUAWEICLOUD_REGION | Yes | Region | - |
| HUAWEICLOUD_PROJECT_ID | No | Project ID (auto-resolved) | Auto |
| HUAWEICLOUD_ENDPOINT | No | Override ECS endpoint | Auto |
| HUAWEICLOUD_MCP_READ_ONLY | No | true blocks writes | false |
| HUAWEICLOUD_MCP_PROTECTED_IDS | No | Protected resource IDs | empty |

### Two-phase confirm

All mutating tools support confirm. confirm=false (default) returns preview, confirm=true executes. resize_server requires server stopped. change_os erases system disk. reset_password requires server stopped.

## Examples

- "Start server srv-001" -> start_server
- "Stop srv-001 and srv-002, hard shutdown" -> stop_server
- "Resize srv-001 to c7.large.4" -> resize_server
- "Reinstall OS on srv-001 to Ubuntu 22.04" -> change_os
- "Reset password of srv-001" -> reset_password

## License

MIT
