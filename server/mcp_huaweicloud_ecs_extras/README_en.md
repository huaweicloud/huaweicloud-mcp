# ECS Extras MCP Server

> **Language:** [Chinese](./README.md) | English

## Version

0.1.0

## Overview

MCP Server for Huawei Cloud ECS attribute extensions. Manage server metadata and tags. All mutating tools follow two-phase confirm: preview first, confirm=true to execute.

## Category

Compute / Elastic Cloud Server

## Features

- Set / delete server metadata key-value pairs
- Add / remove server tags
- All mutating tools use two-phase confirm protocol
- Reserved extension space for future attribute operations (auto-recovery policy, custom script injection, cloud monitoring config)

## Available Tools

| Tool | Scenario | Risk | API |
|---|---|---|---|
| set_server_metadata | Set or update a metadata key-value pair | WRITE | UpdateServerMetadata |
| delete_server_metadata | Remove a metadata key | WRITE | DeleteServerMetadata |
| add_server_tags | Add tags to a server | WRITE | BatchCreateServerTags |
| remove_server_tags | Remove tags from a server | WRITE | BatchDeleteServerTags |

## Usage Guide

### Prerequisites
- Python 3.10+
- UV

### Installation

    git clone <repo>
    cd huaweicloud-mcp/server/mcp_huaweicloud_ecs_extras
    uv sync
    uv run mcp-server-ecs-extras
    uv run mcp-server-ecs-extras -t streamable-http

### Run with uvx

PyPI: {"mcpServers":{"huaweicloud-ecs-extras":{"command":"uvx","args":["mcp-server-ecs-extras"],"env":{"HUAWEICLOUD_ACCESS_KEY":"","HUAWEICLOUD_SECRET_KEY":"","HUAWEICLOUD_REGION":""}}}}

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

- "Set metadata key env=prod on server srv-001" -> set_server_metadata
- "Delete metadata key env from server srv-001" -> delete_server_metadata
- "Add tags owner=dev-team and env=test to server srv-001" -> add_server_tags
- "Remove tag env from server srv-001" -> remove_server_tags

## License

MIT
