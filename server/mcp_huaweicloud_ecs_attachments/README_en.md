# ECS Attachments MCP Server

> **Language:** [Chinese](./README.md) | English

## Version

0.1.0

## Overview

MCP Server for Huawei Cloud ECS external device management. Attach/detach volumes, NICs, EIPs, change security groups on cloud servers. All mutating tools follow two-phase confirm: preview first, confirm=true to execute.

## Category

Compute / Elastic Cloud Server

## Features

- List data volumes and security groups
- Attach / detach data volumes to/from servers
- Resize (expand) data volume capacity (NOT server CPU/RAM)
- Attach / detach network interfaces (NICs)
- Associate / disassociate elastic public IPs (EIPs)
- Change security groups for servers
- All mutating tools use two-phase confirm protocol
- Cross-MCP disambiguation: resize_volume changes disk size vs resize_server changes CPU/RAM

## Available Tools

| Tool | Scenario | Risk | API |
|---|---|---|---|
| list_volumes | List data volumes (optionally by server) | READ | ListVolumes |
| list_security_groups | List security groups | READ | NovaListSecurityGroups |
| attach_volume | Mount a data volume to a server | WRITE | AttachServerVolume |
| detach_volume | Unmount a data volume from a server | WRITE | DetachServerVolume |
| resize_volume | Expand disk capacity (NOT server CPU/RAM) | WRITE | ResizeVolume |
| attach_nic | Add a network interface | WRITE | NovaAttachInterface |
| detach_nic | Remove a network interface | WRITE | NovaDetachInterface |
| associate_eip | Assign a public IP | WRITE | NovaAssociateFloatingip |
| disassociate_eip | Remove a public IP | WRITE | NovaDisassociateFloatingip |
| change_security_groups | Update server security groups | WRITE | NovaAssociateSecurityGroup |

## Usage Guide

### Prerequisites
- Python 3.10+
- UV

### Installation

    git clone <repo>
    cd huaweicloud-mcp/server/mcp_huaweicloud_ecs_attachments
    uv sync
    uv run mcp-server-ecs-attachments
    uv run mcp-server-ecs-attachments -t streamable-http

### Run with uvx

PyPI: {"mcpServers":{"huaweicloud-ecs-attachments":{"command":"uvx","args":["mcp-server-ecs-attachments"],"env":{"HUAWEICLOUD_ACCESS_KEY":"","HUAWEICLOUD_SECRET_KEY":"","HUAWEICLOUD_REGION":""}}}}

## Configuration

### Environment Variables

| Variable | Required | Description | Default |
|---|---|---|---|
| HUAWEICLOUD_ACCESS_KEY | Yes | Account AK | - |
| HUAWEICLOUD_SECRET_KEY | Yes | Account SK | - |
| HUAWEICLOUD_REGION | Yes | Region | - |
| HUAWEICLOUD_PROJECT_ID | No | Project ID (auto-resolved) | Auto |
| HUAWEICLOUD_ENDPOINT | No | Override endpoint | Auto |
| HUAWEICLOUD_MCP_READ_ONLY | No | true blocks writes | false |
| HUAWEICLOUD_MCP_PROTECTED_IDS | No | Protected resource IDs | empty |

### Two-phase confirm

All mutating tools support confirm. confirm=false (default) returns preview, confirm=true executes.

## Examples

- "List volumes on server srv-001" -> list_volumes
- "Attach volume vol-001 to server srv-001" -> attach_volume
- "Expand volume vol-001 to 100GB" -> resize_volume
- "Attach NIC to srv-001 on subnet sub-001" -> attach_nic
- "Assign public IP to srv-001" -> associate_eip
- "Change security groups for srv-001" -> change_security_groups

## License

MIT
