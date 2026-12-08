# RDS Supabase Management MCP Server（RDS Supabase 管理面）

> **语言切换：** [English](./README_en.md) | 中文

## 版本

当前版本：`0.1.0`；Python `3.10+`；MCP Python SDK `2.x`；58 个工具。

## 概述

该服务把华为云 RDS Supabase 应用的全生命周期管理能力封装为 MCP 工具，覆盖创建编排与场景化创建（托管实例两种来源）、网络与安全组规格、EIP 购买与绑定、SSL 证书查询与购买、OBS 存储对接、认证与登录配置、API Key 交付、包周期订单、应用启停与重启（应用与托管实例两层）、安全组绑定修改、SSL/密码/安全组规则等日常变更以及变更与删除，供 AgentArts 及其他 MCP 客户端调用；凭据一律经华为云 SDK Core 签名注入；stdio 与 Streamable HTTP 两种传输共用同一套工具、安全护栏与输出协议。写操作一律以预览/确认双段执行，敏感字段经本地请求文件承载，不进入对话；需要全局只读拦截时由客户经 `HUAWEICLOUD_MCP_READ_ONLY` 按安全场景自行开启（默认关闭）。发现与编排结果附图表化输出（visual），供直接查阅。本服务仅覆盖管理面（control plane），不执行 SQL 与数据操作。


## 分类

云资源管理 / 应用生命周期编排 / 数据库托管。


## 功能

- **编排与发现**
  - 创建编排基线：托管来源两决策、三大必选模块实时固化、SSL 与公网 EIP 独立配置、步骤化创建流程
  - 规格发现：全部可售规格按规格类型（group_type 十大类）分组展示；应用与实例规格分开询问，实例默认推荐与应用同规格
  - 磁盘类型：中文名、官方说明与实时兼容规格清单
  - 应用、实例、网络与安全组四类发现工具，参数实时固化并给出推荐
- **场景化创建**：新建实例（推荐）与挂载已有实例两种场景工具；专用安全组与 OBS 桶自动准备、参数回填注入、一次提交
- **网络与安全组**
  - VPC/子网选址：空闲 IP 优选、无网络给默认推荐
  - 专用组建组与规则、双标签防护（AUTO_CREATE/USE_FOR）、入方向来源三选一
  - 安全组换绑：应用/托管实例/待挂载实例三目标，多组全量替换
- **EIP**：空闲优先购买（按需、全动态 BGP 独享带宽）；绑定三重校验（in32 应用 ID、归属、格式）
- **SSL 证书**
  - 账号已有证书盘点（SCM 全局服务）
  - 两段式购买与申请：免费档 DV_SSL_CERT_BASIC 推荐；纯 EIP 公网 IP 证书仅文件验证
  - SSL 开关变更
- **OBS 存储**：复用/新建两选择；私有桶固定规格（标准/多AZ/阻止公共访问）；临时凭证检测与读测试
- **认证与登录**：注册开关、邮箱/GitHub 登录、确认模板；应用密码变更（仅应用登录密码，托管实例 root 密码不在范围）
- **密钥交付**：Key 元数据查询、重置、受保护本地文件交付，密钥值不进入对话
- **订单**：包周期订单查询、余额支付与取消，金额币种逐项核对
- **应用启停与重启**
  - 启动（不自动拉起托管实例）、停止（不停实例、继续计费）、重启（短暂中断、建议低峰）
  - 状态护栏校验；异步任务经 `show_operation_job_status` 跟踪至终态
- **托管实例生命周期**
  - 详情查询：引擎/版本/状态/规格/磁盘/可用区/进行中动作，附计费与十五天自动启动说明
  - 目标强制解析自应用 `managed_instance`，不接受裸 `instance_id`，杜绝误操作独立实例
  - 停止仅按需实例（VM 停计费、EIP/存储/备份继续）；先启实例再启应用
- **变更与删除**：SSL、EIP 与存储对接变更；应用删除（可选级联托管实例）与托管实例单独拆除
- **安全与体验**：只读模式与风险分级、敏感字段脱敏、JSONL 审计、图表化输出、删除类四层防误校验


## 工具清单

全部写工具执行两阶段确认：先以预览模式返回变更内容与计划编号，经确认后才真正提交。
涉及密码、凭据等秘密的工具不接收明文，秘密由操作方预先写入本地请求文件，工具仅凭
别名引用。

| 工具 | 场景 | 风险 | API 文档 |
|---|---|---|---|
| `get_supabase_capabilities` | 查看服务能力与操作边界 | READ | - |
| `list_supabase_applications` | 分页浏览应用，可过滤排序 | READ | [ListSupabaseApplications](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ListSupabaseApplications) |
| `show_supabase_application` | 查应用详情与接入素材 | READ | [ShowSupabaseApplication](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ShowSupabaseApplication) |
| `list_supabase_api_keys` | 查 Key 元数据，不返回值 | READ | [ListSupabaseApplicationApiKeys](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ListSupabaseApplicationApiKeys) |
| `reset_supabase_api_key` | 重置 Key，旧 Key 渐进失效 | DANGEROUS | [ResetSupabaseApplicationApiKey](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ResetSupabaseApplicationApiKey) |
| `deliver_supabase_api_key` | Key 值落受保护本地文件 | DANGEROUS | [ShowSupabaseApplicationApiKeyValue](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ShowSupabaseApplicationApiKeyValue) |
| `show_supabase_auth_config` | 查认证配置基线 | READ | [ShowSupabaseApplicationAuthConfig](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ShowSupabaseApplicationAuthConfig) |
| `update_supabase_auth_flags` | 开关注册与匿名访问 | WRITE | [ModifySupabaseApplicationAuthConfig](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ModifySupabaseApplicationAuthConfig) |
| `update_supabase_auth_config` | 配置邮箱/GitHub 登录与模板 | WRITE | [ModifySupabaseApplicationAuthConfig](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ModifySupabaseApplicationAuthConfig) |
| `update_supabase_storage` | 对接或轮换 OBS 存储 | WRITE | [ModifySupabaseApplicationStorage](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ModifySupabaseApplicationStorage) |
| `discover_supabase_storage` | OBS 获取两选择与凭证检测 | READ | `KooCLI OBS ls` |
| `discover_supabase_create_basic_options` | 应用要素发现，规格分组展示 | READ | [ListSupabaseApplicationFlavors](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ListSupabaseApplicationFlavors) |
| `plan_supabase_creation_arrangement` | 端到端创建编排与参数基线 | READ | 实时组合（发现工具的只读查询） |
| `list_supabase_flavors_with_azs` | 查应用规格与可用区售卖 | READ | [ListSupabaseApplicationFlavors](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ListSupabaseApplicationFlavors) |
| `list_supabase_manageable_instances` | 查可挂载的 PG 实例 | READ | [ListSupabaseManageableInstances](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ListSupabaseManageableInstances) |
| `list_db_instance_engine_versions` | 查托管实例引擎版本 | READ | [ListDatastores](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ListDatastores) |
| `list_db_instance_flavors_with_azs` | 查实例规格与可用区售卖 | READ | [ListFlavors](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ListFlavors) |
| `list_db_instance_storage_types` | 查磁盘类型与兼容规格 | READ | [ListStorageTypes](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ListStorageTypes) |
| `discover_db_instance_for_create` | 实例来源发现，规格分组展示 | READ | 组合查询（ListDatastores/ListFlavors/ListStorageTypes）+ ListManageableInstances |
| `discover_network_for_create` | 网络选址与安全组规格 | READ | [ListVpcs](https://console.huaweicloud.com/apiexplorer/#/openapi/VPC/doc?api=ListVpcs) + [ListSubnets](https://console.huaweicloud.com/apiexplorer/#/openapi/VPC/doc?api=ListSubnets) |
| `create_supabase_with_new_instance` | 新建实例场景创建（推荐） | WRITE | [CreateSupabaseApplication](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=CreateSupabaseApplication) |
| `create_supabase_link_exist_instance` | 挂载已有实例创建应用 | WRITE | [CreateSupabaseApplication](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=CreateSupabaseApplication) |
| `delete_supabase_application` | 删应用，实例去留必选 | DANGEROUS | [DeleteSupabaseApplication](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=DeleteSupabaseApplication) |
| `delete_supabase_managed_instance` | 单独拆除托管实例 | DANGEROUS | [DeleteInstance](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=DeleteInstance) |
| `delete_supabase_eip` | 删 EIP，应用删除后按需清理 | DANGEROUS | [DeletePublicip](https://console.huaweicloud.com/apiexplorer/#/openapi/EIP/doc?api=DeletePublicip)（KooCLI） |
| `clean_supabase_obs_ws` | 清空并删除桶根目录下应用 ID 子文件夹（不动桶与其他目录） | DANGEROUS | KooCLI `hcloud OBS rm`（文件夹级，清空并删除） |
| `delete_supabase_obs` | 删 OBS 桶 | DANGEROUS | KooCLI `hcloud OBS rm`（桶级） |
| `show_supabase_residuals` | 残留清单（资源记录+实时核对，场景八入口） | READ | 资源记录 + EIP/OBS/VPC/RDS 只读 |
| `cleanup_supabase_residuals` | 一键清理四类残留（必选布尔开关） | DANGEROUS | 资源记录 + EIP/OBS/VPC 删除 |
| `start_supabase_application` | 启动已停止的应用 | DANGEROUS | [StartSupabaseApplication](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=StartSupabaseApplication) |
| `stop_supabase_application` | 停止应用，实例继续计费 | DANGEROUS | [StopSupabaseApplication](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=StopSupabaseApplication) |
| `restart_supabase_application` | 重启运行中的应用 | DANGEROUS | [RestartSupabaseApplication](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=RestartSupabaseApplication) |
| `show_supabase_managed_instance` | 查托管实例详情与状态 | READ | [ListSimplifiedInstances](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ListSimplifiedInstances) |
| `stop_supabase_managed_instance` | 停托管实例，VM 停计费 | DANGEROUS | [StopInstance](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=StopInstance) |
| `start_supabase_managed_instance` | 开启已停止的托管实例 | DANGEROUS | [StartupInstance](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=StartupInstance) |
| `restart_supabase_managed_instance` | 重启托管实例，低峰执行 | DANGEROUS | [StartInstanceRestartAction](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=StartInstanceRestartAction) |
| `get_supabase_order` | 查订单状态金额与明细 | READ | [ShowCustomerOrderDetails](https://console.huaweicloud.com/apiexplorer/#/openapi/BSS/doc?api=ShowCustomerOrderDetails) |
| `pay_supabase_order` | 核对后余额支付订单 | DANGEROUS | [PayOrders](https://console.huaweicloud.com/apiexplorer/#/openapi/BSS/doc?api=PayOrders) |
| `cancel_supabase_order` | 取消待支付订单 | DANGEROUS | [CancelCustomerOrder](https://console.huaweicloud.com/apiexplorer/#/openapi/BSS/doc?api=CancelCustomerOrder) |
| `change_supabase_ssl` | 开关应用 SSL | WRITE | [SwitchSupabaseApplicationSsl](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=SwitchSupabaseApplicationSsl) |
| `plan_supabase_ssl` | SSL 切换前规划评估 | READ | - |
| `list_ssl_certificates` | 盘点已有 SSL 证书 | READ | - |
| `purchase_supabase_ssl_cert` | 两段式购买并申请证书 | DANGEROUS | - |
| `create_supabase_eip` | EIP 空闲优先购买 | WRITE | [CreatePublicip](https://console.huaweicloud.com/apiexplorer/#/openapi/EIP/doc?api=CreatePublicip) |
| `bind_supabase_eip` | EIP 首次绑定（应用级 public-eip） | WRITE | [SwitchSupabaseApplicationEipBind](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=SwitchSupabaseApplicationEipBind) |
| `create_supabase_new_obs` | 新建私有 OBS 桶 | WRITE | `KooCLI OBS mb` |
| `change_supabase_eip` | 绑定或解绑 EIP | WRITE | [SwitchSupabaseApplicationEipBind](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=SwitchSupabaseApplicationEipBind) |
| `change_supabase_application_password` | 改应用登录密码，不涉实例 | DANGEROUS | [ModifySupabaseApplicationPassword](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ModifySupabaseApplicationPassword) |
| `list_supabase_security_groups` | 浏览安全组列表 | READ | [ListSecurityGroups](https://console.huaweicloud.com/apiexplorer/#/openapi/VPC/doc?api=ListSecurityGroups) |
| `show_supabase_security_group` | 查安全组详情与规则 | READ | [ShowSecurityGroup](https://console.huaweicloud.com/apiexplorer/#/openapi/VPC/doc?api=ShowSecurityGroup) |
| `create_supabase_security_group` | 建专用组并打双标签 | WRITE | [CreateSecurityGroup](https://console.huaweicloud.com/apiexplorer/#/openapi/VPC/doc?api=CreateSecurityGroup) |
| `add_supabase_security_group_rule` | 新增规则，拒收全 0 入 | DANGEROUS | [CreateSecurityGroupRule](https://console.huaweicloud.com/apiexplorer/#/openapi/VPC/doc?api=CreateSecurityGroupRule) |
| `delete_supabase_security_group_rule` | 删规则收窄开放面 | DANGEROUS | [DeleteSecurityGroupRule](https://console.huaweicloud.com/apiexplorer/#/openapi/VPC/doc?api=DeleteSecurityGroupRule) |
| `delete_supabase_security_group` | 删组，标签门防误删 | DANGEROUS | [DeleteSecurityGroup](https://console.huaweicloud.com/apiexplorer/#/openapi/VPC/doc?api=DeleteSecurityGroup) |
| `change_supabase_security_group` | 换绑安全组，多组全量替换 | DANGEROUS | [SetSecurityGroup](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=SetSecurityGroup) |
| `show_operation_job_status` | 查询异步任务状态 | READ | [ListJobInfo](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ListJobInfo) |
| `show_supabase_creation_progress` | 跟踪应用创建全阶段 | READ | - |
| `wait_operation_job_complete` | 有界轮询任务至终态 | READ | [ListJobInfo](https://console.huaweicloud.com/apiexplorer/#/openapi/RDS/doc?api=ListJobInfo) |

## 使用指引

应用的启动、停止与重启均为异步操作：受理返回 `job_id` 后用 `show_operation_job_status` 跟踪至终态再回查应用；停止不会停止托管实例（实例继续计费），启动不自动拉起实例；重启短暂中断，建议低峰期执行。

托管实例的停止与重启同为异步操作，同样以 `show_operation_job_status` 跟踪至终态、以 `show_supabase_managed_instance` 回查实例状态：目标实例强制解析自该应用的 `managed_instance` 字段（不接受裸 `instance_id`，杜绝误操作独立数据库实例）；仅超高IO/SSD云盘/极速型SSD 的按需实例可停止（专属云不支持），VM 停止计费但 EIP/存储/备份继续计费，默认停止十五天、十五天内未开启将于可维护时段自动启动；停止主实例同时停止只读实例，重启亦同步作用于只读实例；停止/重启期间实例不可用，应用功能将受影响（应用仍会产生请求失败）；可能因资源不足开启失败。**先启实例再启应用**是正确顺序——启动应用不会自动拉起托管实例。

### 前置条件

1. Python 3.10+ 与 [uv](https://docs.astral.sh/uv/)。
2. 具有所需最小权限的华为云凭证（见[权限建议](#权限建议)）。
3. 使用安全组工具时：本机安装 KooCLI 并完成隐私协议（见
   [KooCLI 协同](#koocli-协同)）。

**Linux/macOS 安装 uv：**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows 安装 uv：**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 诊断 CLI

```bash
uv run python -m mcp_huaweicloud_rds_supabase_mgr.diagnostics check       # 只检查配置格式与依赖
uv run python -m mcp_huaweicloud_rds_supabase_mgr.diagnostics offline     # 离线 stdio 自检
# 从凭据自动发现项目与候选 RDS 入口：
uv run python -m mcp_huaweicloud_rds_supabase_mgr.diagnostics discover
uv run python -m mcp_huaweicloud_rds_supabase_mgr.diagnostics discover --probe   # 追加只读可达性探测
# 仅在已授权测试环境执行真实只读检查：
uv run python -m mcp_huaweicloud_rds_supabase_mgr.diagnostics readonly --allow-cloud-read
```

`discover` 联调 IAM 查询项目清单，按区域推导候选入口并列出 `suggested_env`
供勾选；显式配置的 `HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_ENDPOINT` 优先。探测可达不等于权限与生产验收。
诊断 CLI 不提交云写操作，摘要不含资源值与凭据。


### KooCLI 协同

安全组 VPC 六个工具（查列表/详情、建组、加规则、删规则、删组）已内置 KooCLI
能力，开箱即用：原生 RDS 入口不代理 VPC API，工具内部经本机 KooCLI（`hcloud`）调用
VPC v3 操作，自动完成凭据注入与结果解析，并提供预览确认、来源标签与误删防护。
更换目标绑定的安全组走 `change_supabase_security_group`（RDS SetSecurityGroup，不经
KooCLI）：多组全量替换——清单即最终清单，未列入的既有组被摘除，须保留的组一并列入，
替换后 8443/5432 放行缺失会导致应用不可访问；组内规则的增删仍走既有规则工具。
使用原则：优先用本服务工具，工具未覆盖的场景再用 KooCLI 原生命令。

| 场景 | 用什么 |
|---|---|
| 安全组全部常规操作（查列表/详情、建组、加/删规则、删组、换绑绑定） | 本服务工具 |
| 放行 0.0.0.0/0 全网入方向（工具按设计拒绝，需用户明确确认） | KooCLI 原生命令 |
| 工具明确不支持的边缘操作（如地址组管理） | KooCLI 原生命令 |

运维排障要点：

- **前置条件**：本机安装 hcloud 并接受首次运行隐私协议。
- **二进制定位**：`HCLOUD_BIN` 环境变量 → 固定安装目录 → PATH，每次调用重新定位，
  安装后无需重启会话。
- **凭据注入**：`HUAWEICLOUD_ACCESS_KEY` 与 `HUAWEICLOUD_SECRET_KEY` 同时存在时
  按命令注入，否则回落 hcloud profile；两者都缺时安全组工具报凭据缺失。
- **区域与项目**：区域取 `HUAWEICLOUD_REGION`；项目由 KooCLI 按区域默认项目解析，
  子项目账号须在 profile 配置 `--cli-project-id`。
- **错误透传**：VPC 后端 error_code/error_msg/request_id 原样透传；隐私协议未接受、
  二进制缺失、超时各有专用错误码与处置指引。
- **来源标记**：建组自动打 `AUTO_CREATE=true` 与 `USE_FOR=Supabase` 双标签；整组
  删除校验双标签匹配，非本流程创建的安全组一律拒绝。


## 配置

### 环境变量

凭据一律经华为云 SDK Core 签名注入：`HUAWEICLOUD_ACCESS_KEY` 与
`HUAWEICLOUD_SECRET_KEY`（可选 STS `HUAWEICLOUD_SECURITY_TOKEN`）。凭据经可信宿主环境
注入，不作为工具参数。

| 变量 | 必填 | 说明 | 默认值 |
|---|---|---|---|
| `HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_ENDPOINT` | 否 | 原生 RDS HTTPS 服务入口（不含路径/查询/用户信息；非 Console 或 /rest 代理）。缺省时由 `HUAWEICLOUD_REGION` 推导标准区域入口 `https://rds.<region>.myhuaweicloud.com`；也可由 `diagnostics discover` 从凭据推导生成 | 按区域推导 |
| `HUAWEICLOUD_PROJECT_ID` | 否 | 目标项目 ID；缺省时通过 IAM 按 `HUAWEICLOUD_REGION` 自动发现（需 AK/SK 具备项目列表权限；子项目账号请显式配置） | IAM 发现 |
| `HUAWEICLOUD_ACCESS_KEY` | 是 | 账号 AK | - |
| `HUAWEICLOUD_SECRET_KEY` | 是 | 账号 SK | - |
| `HUAWEICLOUD_SECURITY_TOKEN` | 否 | STS 临时凭据 token | - |
| `HUAWEICLOUD_REGION` | 是 | 连接级区域：RDS 服务入口推导、IAM 项目发现与安全组工具共用（同时显式配置 ENDPOINT 与 PROJECT_ID 时可省）；切换需修改配置并重启 Agent | - |
| `HCLOUD_BIN` | 否 | KooCLI 二进制路径覆盖（固定目录与 PATH 之外的显式指定） | 自动定位 |
| `HUAWEICLOUD_MCP_READ_ONLY` | 否 | `true` 拦截所有 WRITE/DANGEROUS 工具 | `false` |
| `HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_STATE_FILE` | 否 | 本地执行记录（SQLite）路径；跨重启保持同一记录 | 用户本地状态目录 |
| `HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_REQUESTS_FILE` | 否 | 敏感请求本地引用注册表（操作方预置） | - |
| `REQUESTS_CA_BUNDLE` | 否 | 自定义可信 CA（PEM 文件） | - |
| `HUAWEICLOUD_MCP_PROTECTED_IDS` | 否 | 护栏：受保护资源 ID（逗号分隔，命中即 block） | 空 |
| `HUAWEICLOUD_MCP_PROTECTED_NAMES` | 否 | 护栏：受保护资源名称（逗号分隔，命中即 block） | 空 |
| `HUAWEICLOUD_MCP_PROTECTED_TAGS` | 否 | 护栏：受保护标签（逗号分隔 `k` 或 `k=v`） | 空 |
| `HUAWEICLOUD_MCP_GUARDRAILS_CONFIG` | 否 | 复杂规则文件 `guardrails.yaml` 路径 | 空 |
| `HUAWEICLOUD_MCP_AUDIT_FILE` | 否 | 审计 JSONL 文件路径（审计始终开启，默认写 stderr） | 空 |
| `MCP_SERVER_PORT` | 否 | streamable-http 端口 | `8000` |
| `MCP_SERVER_HOST` | 否 | streamable-http 绑定地址 | `0.0.0.0` |

**系统代理注意事项（macOS）**：本服务经华为云 SDK（requests 系）调用云端 API，
而 Python 的 requests/urllib 会读取 macOS 系统代理设置。若宿主机开启了会做 HTTPS
MITM 的本地代理（如 Watt Toolkit/Steam++ 等"加速"工具，其证书不在标准信任链），
华为云 API 调用会报 `CERTIFICATE_VERIFY_FAILED`。处置：为 MCP 注册环境加
`NO_PROXY=*`（本服务只需直连中国区域端点），或在使用此类代理工具时暂时关闭其
系统代理；也可经 `REQUESTS_CA_BUNDLE` 信任对应 CA（不推荐）。

**配置层级与凭据存放**：绑定信息（区域/项目/服务入口）跟随 MCP 注册级别——项目级
注册放项目根 `opencode.json`，用户级注册放用户配置目录，项目级覆盖用户级。AK/SK
等凭据本体不落项目级配置文件：项目根配置通常处于 git 仓库内，明文会随提交扩散；
确需内嵌时将该文件加入 `.gitignore`。敏感请求注册表（REQUESTS_FILE）与交付密钥
文件建议放用户级目录（`0600`），与配置级别解耦——云上资源是账号级资产，
寿命跨项目、跨重装。

### 安全护栏

全部写工具执行预览/确认双段：`confirm=false` 先持久化十分钟计划并返回 `plan_id`，
复核后以相同参数 `confirm=true` + `plan_id` 提交；参数、项目、服务地址或凭据任一
变更都须重新预览确认。SQLite 本地执行记录（`HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_STATE_FILE`）登记每笔计划与
执行状态：提交超时或结果未知时直接查询操作任务与目标资源核对，任何已提交的计划
不得重复提交，防止重复执行。

密码、SMTP、GitHub、OBS 等敏感字段不进入对话，由操作方预先写入本地请求注册表
（`HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_REQUESTS_FILE`），工具仅凭别名引用，不接受明文。云写开关
与只读拦截（`HUAWEICLOUD_MCP_READ_ONLY`，默认 `false`，安全场景由客户自主开启）
独立生效，均不可由 Agent 自行修改。任务 `completed` 仅表示云 API 受理，业务结果
须回查资源确认。

保护名单经 `HUAWEICLOUD_MCP_PROTECTED_*` 环境变量或 `guardrails.yaml` 配置，可按
工具名、风险级别、资源 ID、名称正则与标签执行 block/confirm/warn。护栏为参数级
匹配：仅存在于云侧而未出现在工具参数中的保护属性无法命中，建议主动配置保护名单。

`guardrails.yaml` 示例：

```yaml
version: 1
rules:
  - id: protect-prod-supabase
    match:
      tools: ["delete_supabase_application"]
      risks: [DANGEROUS]
      resources:
        name_patterns: ["^prod-"]
    action: block
    message: 生产 Supabase 应用受保护，请联系运维。
```


### 运行

凭据与区域仅经环境变量显式注入（本服务不读取 huaweicloud-devkit 凭证文件）：
`HUAWEICLOUD_ACCESS_KEY`、`HUAWEICLOUD_SECRET_KEY`、`HUAWEICLOUD_REGION` 三者必须显式
配置——Region 缺失时服务入口与项目无法推导，局点无法确认。区域为连接级配置，创建后
切换需修改配置并重启 Agent（常见区域：cn-north-4 北京四 / cn-east-3 上海一 /
cn-southwest-1 贵阳一）。

#### 方式一：以 stdio 协议运行（推荐本地使用）

由 Agent 直接拉起本地进程，无需手动启动服务。已发布包经 uvx 拉起。

**通用格式**（Claude Desktop / Claude Code / Cursor / Windsurf / Cline / Trae / Gemini
CLI / VS Code Copilot 等主流客户端：顶层 `mcpServers`，`command` 字符串 + `args` 数组 +
`env` 对象）：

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
        "HUAWEICLOUD_REGION": "<区域，必填——见上方凭据与区域说明>",
        "HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_REQUESTS_FILE": "<敏感请求注册表绝对路径，如 ~/.rds-supabase-mgr-requests.json，0600>"
      }
    }
  }
}
```

生产环境建议锁定具体版本号，而非使用 `@latest`。尚未发布或需本地调试时，改用本地源码：

```json
{
  "mcpServers": {
    "mcp_huaweicloud_rds_supabase_mgr": {
      "type": "stdio",
      "command": "uv",
      "args": ["--directory", "<仓库路径>/server/mcp_huaweicloud_rds_supabase_mgr",
               "run", "mcp-huaweicloud-rds-supabase-mgr"],
      "env": {
        "HUAWEICLOUD_ACCESS_KEY": "<AK>",
        "HUAWEICLOUD_SECRET_KEY": "<SK>",
        "HUAWEICLOUD_REGION": "<区域，必填——见上方凭据与区域说明>",
        "HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_REQUESTS_FILE": "<敏感请求注册表绝对路径，如 ~/.rds-supabase-mgr-requests.json，0600>"
      }
    }
  }
}
```

注册模板建议一并预置 `HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_REQUESTS_FILE`（操作方预置的
0600 JSON 文件，见环境变量表）：创建、改密、存储对接等写操作的敏感字段都经它引用，
未配置时首次调用会以 `Local request file is not configured` 显式报错。**所有环境变量
（凭据、区域、请求注册表）变更都不热加载——修改后需重启宿主会话（MCP 客户端）重新拉起
服务进程。**

其中 `<仓库路径>` 为源码仓库检出目录的绝对路径（该目录下应能看到
`server/mcp_huaweicloud_rds_supabase_mgr/`）。

**opencode 变体**（`opencode.json`：顶层为 `mcp.servers`，`command` 为**数组**、环境字段
名为 `environment`）：

```json
{
  "mcp": {
    "servers": {
      "mcp_huaweicloud_rds_supabase_mgr": {
        "type": "local",
        "command": ["uv", "--directory", "<仓库路径>/server/mcp_huaweicloud_rds_supabase_mgr",
                    "run", "mcp-huaweicloud-rds-supabase-mgr"],
        "environment": {
          "HUAWEICLOUD_ACCESS_KEY": "<AK>",
          "HUAWEICLOUD_SECRET_KEY": "<SK>",
          "HUAWEICLOUD_REGION": "<区域，必填——见上方凭据与区域说明>"
        }
      }
    }
  }
}
```

固化安装（可选）：已发布包用 `uv tool install mcp-huaweicloud-rds-supabase-mgr`；本地源码用
`uv tool install ./server/mcp_huaweicloud_rds_supabase_mgr`。更新重复执行并追加 `--reinstall`。

配置完成后重启 Agent 验证连接：先调 `get_supabase_capabilities` 确认能力边界并核对返回的
`active_region` 与预期局点一致，再以 `list_supabase_applications`（limit=1）验证凭据、端点与项目全通。

#### 方式二：以 Streamable HTTP 服务方式运行

适用于远程部署或多客户端共享同一服务的场景。

1. 获取代码并启动服务

```bash
git clone <源码仓库地址>
cd <源码仓库>/server/mcp_huaweicloud_rds_supabase_mgr
uv sync
HUAWEICLOUD_ACCESS_KEY=<AK> HUAWEICLOUD_SECRET_KEY=<SK> HUAWEICLOUD_REGION=<区域，必填> \
uv run mcp-huaweicloud-rds-supabase-mgr -t streamable-http   # 默认监听 8000 端口
```

服务启动后，MCP 端点地址为 http://127.0.0.1:8000/mcp（默认监听 `0.0.0.0:8000`；
生产部署应在前置网关配置 HTTPS 与客户端鉴权）。

2. 在 Agent 中配置 MCP（remote 形态；凭据随服务进程环境注入，见上方启动命令；通用格式为
   `type: "http"` + `url`，opencode 变体为 `type: "remote"`）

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

3. 验证

配置完成后重启 Agent，确认 MCP Server 处于已连接状态：先调 `get_supabase_capabilities`
确认能力边界并核对 `active_region` 与预期局点一致，再以 `list_supabase_applications`（limit=1）
验证凭据、端点与项目全通。

注意事项
- 不同 Agent 的配置字段存在差异（例如 mcpServers / mcp、environment / env），具体请以对应 Agent 的官方文档为准。
- 建议通过环境变量注入 AK/SK，避免将密钥明文写入配置文件并提交至代码仓库。
- 选择建议：本地开发调试优先使用 stdio；需要远程访问或多客户端共享时使用 Streamable HTTP。
- 变更类任务受理后均为异步：以 `show_operation_job_status` / `wait_operation_job_complete` 跟踪 job_id 至终态，业务结果回读资源核实。
- 本机开启 HTTP(S) 系统代理（企业网关或本地加速工具）且拦截华为云域名时，Python 信任库会校验失败：将华为云域名加入代理例外（如 `NO_PROXY=.myhuaweicloud.com`），或设置 `REQUESTS_CA_BUNDLE` 指向完整 CA 捆绑文件。


## 示例

### Cursor / Claude Desktop / Trae

将上述 JSON 配置填入 MCP 客户端并填入凭证，然后自然语言使用：

- "帮我看看这个区域能创建什么规格的 Supabase 应用" → `plan_supabase_creation_arrangement` / `list_supabase_flavors_with_azs`
- "创建一个 Supabase 应用，带上新的 PostgreSQL 实例" → `create_supabase_with_new_instance`（先预览，确认后提交）
- "给应用绑定一个公网 EIP，按流量计费" → `create_supabase_eip` + `bind_supabase_eip`
- "开启 HTTPS，先看看有哪些证书" → `list_ssl_certificates` + `change_supabase_ssl`
- "应用删掉了，把残留的 EIP 和桶清一清" → `show_supabase_residuals` + `cleanup_supabase_residuals`
- "停掉这个应用的托管实例省点钱" → `stop_supabase_managed_instance`（先预览，确认后提交）

### 工作流一：从零创建一个能访问的应用

1. 调用 `plan_supabase_creation_arrangement(manage_type, az_code, ...)`，按托管
   来源决策与意图（含 `needs_storage` 存储答复）取得端到端编排基线：必选模块参数
   固化、公网访问（EIP）与 SSL 配置两个独立模块、OBS 桶对接方案与步骤编号的创建
   流程。
2. 按编排逐步执行：网络就绪（默认推荐场景按 `default_create` 建网）→ 存储就绪
   （`discover_supabase_storage` 定复用或新建，新建桶走 `create_supabase_new_obs`）
   → 本地请求文件（含 root 密码、存储凭据等秘密）。**前置**：创建流要求服务端环境已配置
   `HUAWEICLOUD_MCP_RDS_SUPABASE_MGR_REQUESTS_FILE`（请求注册表绝对路径，0600）——创建
   预览会校验该注册表，未配置时报 "Local request registry unavailable or unsafe"。
3. 按托管来源二选一提交（安全组由创建工具自动创建注入，**请求文件不得携带
   `security_group_id`**——顶层与 `managed_instance` 均同，携带即拒绝并提示删除；
   自备安全组请在创建完成后经 `change_supabase_security_group` 换绑）：新建实例（推荐）走
   `create_supabase_with_new_instance(request_ref, confirm=false)`，挂载已有实例走
   `create_supabase_link_exist_instance(request_ref, confirm=false)`。预览 → 脱敏
   参数交用户核对 → 相同参数 `confirm=true` + `plan_id` 提交。
4. 用返回的工作流 ID 调用 `show_supabase_creation_progress`（或
   `show_operation_job_status` / `wait_operation_job_complete` 有界等待）到终态。
5. 回查 `show_supabase_application`：公网未开通时按场景三执行 EIP 购买与绑定并
   同步 `api_external_url`，再以 `list_supabase_api_keys` +
   `deliver_supabase_api_key` 交付接入信息。

### 工作流二：给应用开安全组端口

1. `create_supabase_security_group` 预览 → 确认，创建带用途描述的专用组。
2. `add_supabase_security_group_rule` 加 8443 入方向（来源网段）与 5432 出方向
   （`direction='egress'`），各自预览 → 确认。
3. `show_supabase_security_group` 回读规则，核对方向与端口。
4. 需要收回时 `delete_supabase_security_group_rule`（先核对该组未被共用）；
   整组下线走 `delete_supabase_security_group`（删前核对无实例/NIC 引用）。

所有写接口都可能异步执行。MCP 调用成功只表示云 API 已受理，不表示资源变更已经
完成。


## 业务场景

### 场景一：创建前置准备

创建前置准备由 `plan_supabase_creation_arrangement` 一次完成，仅做规划，不创建任何
资源。它先明确呈现托管实例的两种来源，并要求用户给出确定性结论：新建实例为推荐
与默认，挂载已有实例为备选。随后将关键参数模块实时固化——三大必选模块与一个关键可选模块：

- **Supabase 基本信息**：名称建议与命名规则、版本、部署模式与规格（全部可售规格
  供选择或自定义；**推荐生产档**——通用型、内存 ≥8GB 的最小可售规格（如 2U8G），
  2U4G 级规格不推荐、仅测试验证场景可用且生产环境不可用；`flavor_options.production`
  为其结构化契约——具体规格码与 vCPU/内存、最低适配档性质、无生产档时如实告知，
  必须向用户展示），来自 `discover_supabase_create_basic_options`。
- **托管实例**：新建来源经 `discover_db_instance_for_create` 返回引擎版本、规格与
  磁盘类型的逐字段推荐——应用规格与实例规格分两次交互单独询问：实例规格按
  group_type 十大类分组展示全部可售规格，默认推荐与应用同规格；磁盘类型明确展示
  中文名、官方说明与实时兼容规格类型供选择。挂载来源分页（每页 20 条）列出可托管
  实例，版本、部署类型、端口、可用区、创建时间与当前操作（action 锁）齐全——正在
  重启、升级或变更的实例须排除，以免任务冲突。
- **网络控制**：VPC/子网选址与双组安全组规格——应用组 8443 入方向三选一加 5432
  出方向、数据库组 5432 入方向，网段均为所选子网 CIDR，来自
  `discover_network_for_create`。
- **OBS 桶存储对接（关键可选）**：是否大文件存储场景（图片/视频/大文件）须经用户
  明确答复——强烈建议创建时当场启用（避免遗漏与流程拉长；未启用的应用事后可经
  `update_supabase_storage` 补开对接，首次须全量凭据 桶名+AK/SK）；确认启用时输出
  复用/新建两选择（现有桶列表**私有桶优先**）、新桶完整规格与临时凭证提示，随创建
  请求一次提交。

编排同时输出两个意图独立模块：**公网访问（EIP）** 给出购买基线（按需购买、全动态 BGP
按需计费固定（不支持包周期）+全动态 BGP 独享带宽——**计费方式由用户按场景选择**（bandwidth 按带宽计费 / traffic 按流量计费，单 EIP 峰值上限 300Mbps）、**带宽大小由用户决策**，购买前展示收费标准：带宽费/流量费+IP 保有费，官方示例 6Mbps≈0.565 元/小时 / 0.64 元/GB / 0.02 元/小时保有，精确单价以官网价格详情为准）与绑定、`api_external_url` 同步步骤；**SSL 配置** 给出
证书获取三路径——复用已有证书（`list_ssl_certificates` 盘点）、购买新证书
（`purchase_supabase_ssl_cert`，推荐，免费档 DV_SSL_CERT_BASIC、付费档生成待支付订单）、
导入自有证书。纯 EIP 公网 IP 证书仅支持文件验证。输出为步骤编号的创建流程与创建后动作
清单，供创建阶段 1:1 严格执行。

### 场景二：应用创建全流程

两个托管实例来源共用同一套纪律：意图先行、参数经编排固化、敏感字段只入本地
请求文件、预览确认双段提交。创建工具自动完成资源准备（专用安全组、启用存储
时的 OBS 桶）并将结果回填注入请求体，一次提交成功。

**密码与 Dashboard 登录**：密码 8-32 位、至少三类字符（云侧规则）；**强烈建议
12-16 位大小写字母+数字，不掺特殊字符**（确需符号只用 `-`/`_`），避免输入法、
URL/JSON 转义与人工抄录错误——预览时若含字母/数字/`-`/`_` 以外字符会给出告警。
创建路径**不生成、不改动密码**：Dashboard 登录账号固定 `supabase`，密码即本地
请求文件 `create.password` 原文；受理响应携带 `dashboard_credential` 说明，登录
失败先核对该文件原文，更换密码走 `change_supabase_application_password`。

#### 新建实例场景（推荐，`create_supabase_with_new_instance`）

1. 意图确认：托管来源取新建实例；是否大文件存储（强烈建议创建时当场定，事后可经
   `update_supabase_storage` 补开对接）；公网访问安排三选一——创建等待期内提前购
   EIP（应用就绪后立即绑定并同步 `api_external_url`，总时长最短）、创建完成后再
   开通（场景四）、仅内网访问（不购 EIP，公网浏览器无法访问。公网浏览器访问必须
   绑 EIP：购买可先于应用，绑定须应用就绪后）；是否 HTTPS。
2. 编排基线（场景一）固化必选模块参数与 OBS 对接方案（若启用存储）；`az_code` 触发实时发现，无 VPC 时采纳
   默认推荐并按 `default_create` 建网。
3. 组装本地请求文件：全部参数与敏感字段（应用密码、数据库密码、存储 AK/SK）
   只入文件，不进对话。
4. 预览（`request_ref`、`public_access_cidr`、`confirm=false`）：解析入方向
   三选一并返回 `plan_id`。
5. 确认提交（`confirm=true` + `plan_id`）：自动创建应用组与数据库组两个专用
   安全组；启用存储时确保 OBS 桶存在（已有复用、缺失新建、全局重名自动加短
   uuid）；全部回填注入后一次提交。
6. 回显 `application_id`/`instance_id` 与双工作流 ID，经
   `show_supabase_creation_progress` 持续查询：整体约 20-30 分钟，实例先就绪、
   应用任务才开始；预付费按场景七支付订单后才开始建资源。
7. `show_supabase_application` 验证就绪，随后按需执行公网开通（场景三）、SSL
   （证书三路径：复用/购买/导入自有）、登录配置与接入信息交付。

#### 已有实例挂载场景（`create_supabase_link_exist_instance`）

1. 意图确认同上，托管来源取已有实例。
2. 编排基线分页（每页 20 条）列出可托管候选，版本、部署类型、端口、可用区、
   创建时间与当前操作（action 锁）齐全——排除正在重启、升级或变更的实例后，
   由用户选定 `instance_id` 回填编排。
3. 组装本地请求文件：`manage_type=existed_instance` 与
   `existing_instance{instance_id, database_name:"root", database_pwd}`，数据库
   密码只入文件。
4. 预览与确认提交：自动创建应用组（8443 入方向三选一、5432 出方向指向实例
   子网 CIDR），实例自身安全组不动；启用存储时同样确保 OBS 桶；回填注入后
   一次提交。
5. 回显 `application_id` 与应用工作流 ID（无实例任务），经
   `show_supabase_creation_progress` 跟踪至就绪。
6. 验证与创建后动作与新建实例场景一致。

### 场景三：EIP 创建与绑定

**购买**：`create_supabase_eip` 空闲优先（`prefer_idle=true`）——先列出未绑定 EIP
供用户选定，选定后直接用于绑定、不新建；无空闲时新建：按需计费固定（不支持
包周期）、全动态 BGP（`publicip.type=5_bgp`）、独享带宽（`share_type=PER`）
按需计费固定——计费方式（bandwidth 按带宽 / traffic 按流量，无默认由用户按场景选择）与带宽大小（bandwidth 5-1000 / traffic 5-300 峰值）均由用户决策；收费（带宽费/流量费+IP 保有费）在购买前展示并确认，并自动添加 USAGE_FOR 标签。提交响应丢失时先按基线差集+参数匹配实查核对——确认已创建直接返回实际结果（`reconciliation.verified`）、实查未发现报 `verified_absent`、多候选报 `ambiguous_candidates` 不自动归属、实查不可读才报 `submission_unknown`；标签写入失败降级为 `tag_warning` 不影响创建结果。

**绑定（首次）**：`bind_supabase_eip` 执行三重校验——`instance_id` 必须为 in32 结尾的
Supabase 应用 ID 且真实存在（以应用详情接口核对）、`public_ip_id` 为规范 UUID、`public_ip`
为合法 IPv4；仅运行中且无进行中操作、尚未绑定 EIP 的应用可首次绑定，经应用级
public-eip 接口（SwitchSupabaseApplicationEipBind）提交；已绑定应用更换或解绑须改用
`change_supabase_eip`。

绑定成功后必须经 `update_supabase_auth_config` 同步 `api_external_url`（邮箱链接与
OAuth 回调依赖该地址），并探活验证。

需要 HTTPS 时，SSL 证书可经本服务获取，无需到控制台购买：`list_ssl_certificates`
盘点账号已有证书（SCM 全局服务）供复用；`purchase_supabase_ssl_cert` 两段式购买并
申请——免费档 DV_SSL_CERT_BASIC 推荐，付费档生成待支付订单，纯 EIP 公网 IP 证书
仅支持文件验证；取得 `cert_id` 后经 `change_supabase_ssl` 开启。

### 场景四：应用与托管实例运维管理

上线后的日常运维——应用启停与重启、托管实例详情/启停/重启、安全组换绑、应用改密、
Key 重置与 SSL 开关——共用统一节奏：**操作前核对**（`show_supabase_application`
或 `show_supabase_managed_instance` 确认目标状态与进行中动作，状态护栏不满足即拦截
并如实转述）→ **两段式提交**（`confirm=false` 预览取 `plan_id`，确认后一次提交）→
**任务跟踪**（受理返回 `job_id`/`workflowId`，经 `show_operation_job_status` 跟踪至
终态）→ **回查**（只读工具确认业务结果）。启停与重启短暂影响可用性，建议低峰执行。

#### 应用启停与重启

`start_supabase_application` 仅停止态可受理，且不自动拉起托管实例（实例状态异常
可能启动失败）；`stop_supabase_application` 仅运行态可受理，停止期间应用功能不可用，
不停托管实例、实例继续计费；`restart_supabase_application` 仅运行态可受理，重启内部
组件、短暂服务中断并释放内存缓存，已停止应用须先启动。

#### 托管实例详情与启停重启

`show_supabase_managed_instance` 与启停重启三工具均以 `application_id` 入参，目标
实例强制解析自应用的 `managed_instance` 字段——不接受裸 `instance_id`，杜绝误操作
独立数据库实例。详情查询返回引擎/版本/instance_status 语义/规格/磁盘/可用区/进行中
动作，附计费与十五天自动启动说明。停止仅 normal 且无进行中操作、仅超高IO/SSD云盘/
极速型SSD 的按需实例可停（专属云不支持）：VM 停止计费，EIP/存储/备份继续计费，十五
天内未开启将于可维护时段自动启动，已停止实例删除不进回收站，主实例连带只读实例；
启动仅 shutdown 可受理、可能因资源不足失败；重启仅 normal 未冻结且无进行中操作，
重启期间实例不可用。**先启实例、再启应用**是正确顺序——启动应用不会自动拉起实例。

#### 安全组换绑

`change_supabase_security_group` 支持三目标（应用自身/托管实例/挂载已有实例场景的
待挂载实例），按**多组全量替换**执行——清单即最终清单，未列入的既有组被摘除，须保留
的组一并列入；摘掉承载 8443/5432 放行的组会导致应用不可访问。实例处于创建、数据库
升级、变更规格、创建/删除用户状态时不能设置。本工具决定目标绑哪些组；组内规则增删
仍走 `add_supabase_security_group_rule` / `delete_supabase_security_group_rule`。
受理返回 workflowId，经 `show_operation_job_status` 跟踪至终态。

#### 应用密码修改与 Key 重置

`change_supabase_application_password` 仅修改**应用登录密码**（dashboard 用户
supabase）；托管实例 root 登录密码不在本工具范围，实例密码经控制台实例管理修改；
修改后旧密码会话失效；新密码经本地请求文件承载，不进对话。`reset_supabase_api_key`
重置指定 Key（异步）：旧 Key 逐渐失效、新 Key 是一条新记录，新值经
`deliver_supabase_api_key` 重新交付，提前告知下游会断。

#### SSL 开关

`change_supabase_ssl` 开启需证书 ID（获取三路径见场景三），关闭必须不带证书；切换会
闪断，建议低峰执行，生效后提醒同步回调地址协议。EIP 绑定/解绑、存储桶轮换与注册
开关等其余日常变更同样按上述统一节奏执行。

### 场景五：应用删除（关联 PG 实例）

`delete_supabase_application` 的 `delete_managed_instance` 为必选项：`false` 仅删
应用，托管实例保留并继续计费；`true` 应用与实例并发双删——实例删除不可逆，仅
pay-per-use 可级联。删除前执行四层校验（均在提交前触发、应用保持可读）：实例
归属、云端 `managed_instance` 现状复核、实例未被其他应用挂载、**计费模式门禁**——
包周期（包年/包月）实例不支持 API 级联删除（含挂载已有实例场景接入的包周期
PG）：`true` 会被整体拒绝（应用未删除），改 `false` 删应用后到控制台退订实例
（费用中心→退订管理）；`charge_info` 缺失同样失败关闭。提交后返回双任务
ID，经 `wait_operation_job_complete` 跟踪到终态并复查资源。

托管实例亦可经 `delete_supabase_managed_instance` 在应用存续时单独拆除，同样执行
四层校验（计费模式门禁同样适用：仅按需实例可直删，包周期走控制台退订）。自动创建的安全组经 `delete_supabase_security_group` 按标签门清理：仅
允许删除带 `AUTO_CREATE=true`/`USE_FOR=Supabase` 双标签且无引用的安全组。

### 场景六：删除后关联资源清理（按需显式或联动触发）

应用删除后三类残留各有专用清理工具，均两段式提交、提交前实时校验：

- **EIP**：`delete_supabase_eip`（KooCLI EIP DeletePublicip）——实读 EIP 校验身份、
  可选地址交叉核对、全量扫描应用清单拦截仍被存活应用公网地址引用者；绑定中的
  EIP 由后端拒绝（先 `change_supabase_eip` 置 `is_bind=false` 解绑）；删除即停
  IP 保有费。
- **应用数据目录**：`clean_supabase_obs_ws`（KooCLI 内嵌 obsutil）——删除范围
  严格限定桶根目录下名称等于应用 ID 的目录 `obs://<bucket>/<application_id>/`，
  桶与其他任何目录不受影响（前缀仅由校验后的桶名与 in32 应用 ID 构造，无任何
  调用方路径片段）；仍存活应用的 ID 拦截（先删应用再清目录）；目录不存在或为
  空幂等返回 `already_clean`。
- **OBS 桶**：`delete_supabase_obs`（obsutil rm）——仍被存活应用
  `storage_component` 引用拦截；非空拦截（先 `clean_supabase_obs_ws` 清各应用
  目录，其余对象人工核对）；桶不存在幂等返回 `already_absent`。

### 场景七：购买方式

RDS Supabase 应用公测期间免费，费用仅产生于托管实例；购买方式在创建请求
`managed_instance.charge_info` 中确定。

#### 计费边界（应用免费，实例计费）

- **应用本身**：公测期免费，不产生任何费用。
- **托管实例**：唯一计费主体——**固定按需计费**（创建仅支持 `postPaid`，不支持包周期）：计费项=实例规格+存储空间（必选）+备份空间超出免费额度（存储容量 100%）部分；按秒计费、整点小时结算，自实例创建成功时间点起计费至删除（[计费规则](https://support.huaweicloud.com/price-rds-pg/rds_00_0005.html)）。
- 托管实例固定按需后，创建不再产生待支付订单；订单工具（`get`/`pay`/`cancel`）保留用于控制台侧产生的包周期订单（如存量实例）的核对与取消。

#### 计费方式（固定按需）

- **托管实例固定按需计费（postPaid）**：`charge_info` 仅携带 `charge_mode`，不支持
  包周期。按秒计费、整点小时结算，自实例创建成功时间点起计费至删除；计费项=实例
  规格+存储空间（必选）+备份空间超出免费额度（存储容量 100%）部分，公网带宽/
  跨区域备份为可选计费项（计费规则：
  https://support.huaweicloud.com/price-rds-pg/rds_00_0005.html ）。
- 提交前向用户明确展示计费规则与费用构成（发现与编排输出同样携带），取得授权。

#### 包周期订单支付（控制台侧存量订单）

1. 控制台侧产生包周期订单后，先 `get_supabase_order(order_id)` 查询订单状态、
   金额、币种与明细（默认 20 条，`marker` 分页）；`amount_after_discount` 为
   优惠后、不含券与卡的金额，金额须结合返回币种与度量单位解释。
2. 核对并取得用户对准确金额与币种的授权后，调用
   `pay_supabase_order(order_id, expected_amount, currency, confirm=true)`：
   `expected_amount` 必须同时等于 `official_amount` 与 `amount_after_discount`——
   两者不同即为存在折扣或券，工具拒绝支付以防丢失优惠，此类订单请在费用中心
   处理；托管账户的最终扣款以账单为准。
3. 单次确认单次提交，不自动重试；返回 `payment_submitted` 与
   `payment_verified`，支付后复查订单状态与支付时间确认到账。超时等异常可能
   使提交结果未知（`payment_submitted=false`）：先查询同一订单，不自动再次付款。
4. 支付完成、订单开通后出现创建任务，再按场景二跟踪创建进度并验证。

#### 包周期订单取消

1. 弃用未支付订单：先 `get_supabase_order` 确认订单准确，再
   `cancel_supabase_order(order_id, confirm=true)`。
2. 服务重新核验云端待支付状态、产品范围与全部明细，仅未支付订单可取消；取消
   不可逆；已取消订单返回幂等结果。
3. 返回 `cancellation_verified`；为 false 时继续用 `get_supabase_order` 查询，
   不盲目重复提交。已支付资源须走控制台退订流程，本工具不受理。

### 场景八：资源清理与保留

用户不再需要 Supabase 完整能力时的下线清理：应用删除（PG 实例去留必选——新建实例
场景建议同步删除，避免残留）之后，对关联资源做确认式清理。**全流程保护机制（资源记录）**：本 MCP 在创建、复用、绑定、修改的每一步都把资源写入本地资源记录（EIP 的自动
创建/复用来源、OBS 桶的自动创建/接入、应用组与数据库组两个专用安全组、应用与托管
实例的对应关系、删除时的实例去留选择），清理与联动操作据此精准圈定范围，绝不猜测。

**入口**：`show_supabase_residuals(application_id)`（READ）——资源记录圈定 + 云端实时核对，
输出四类残留清单与逐项建议：EIP（是否仍在、地址、流程自动创建者建议删除、复用者
用户决策）、OBS 桶（是否存在、删除建议）、应用数据目录 `obs://<bucket>/<应用ID>/`
（对象数量；**保留桶时高危提醒：桶内数据持续计费，强烈建议清理**）、安全组（应用组
/数据库组；**实例保留时数据库组不可删**）；附实例现状与一键清理说明。资源记录无记录时
如实拒绝（创建于资源记录机制之前的资源请人工核对，走单项工具）。

**一键清理**：`cleanup_supabase_residuals(application_id, cleanup_eip, cleanup_obs_bucket,
cleanup_obs_workspace, cleanup_security_groups, confirm, plan_id)`（DANGEROUS）——四个
类别开关均为必选布尔（全 True 即按清单一次清理全部；选择否则按类别逐项确认，走
单项工具）。预览输出实时残留清单与分类警示（含保留桶时的高危计费提醒）；确认后单
计划执行：逐项守卫复检（引用中拦截、非空桶拦截、存活应用目录拦截、标签门），被拦
项自动跳过并如实报告（如实例保留时的数据库组），失败项不中断其他类别；成功项资源记录
回写。执行后重跑 `show_supabase_residuals` 复核。

**分类确认纪律**：EIP 与 OBS 桶必须经用户明确确认才删除，流程自动创建的建议删除
（避免残留与持续计费）；保留桶时必须提醒清理桶内存储占用（高危：持续扣费，强烈
建议清理应用目录）；安全组为流程自动创建的建议删除，实例保留时数据库组不可删；安全
组换绑的全量替换语义会同步更新资源记录（被摘除的自动创建组转为未绑定残留）。

**单项工具**（部分清理）：`delete_supabase_eip`、`delete_supabase_obs`、
`clean_supabase_obs_ws`、`delete_supabase_security_group`（场景六）。


## 客户端兼容性

| 客户端 | 接入方式 | 说明 |
|---|---|---|
| Claude Desktop / Claude Code / Cursor / Windsurf / Cline / Trae / Gemini CLI | stdio | 通用 `mcpServers` 格式（`command` 字符串 + `args` 数组 + `env` 对象），配置文件位置见各客户端官方文档；Claude Code 项目级 `.mcp.json` 会话内批准一次即连 |
| VS Code (Copilot) | stdio | 通用格式；项目级 `.mcp.json` 或用户级 `~/.copilot/mcp-config.json` |
| opencode | stdio | `opencode.json` 的 `mcp.servers.*` 结构：`command` 为数组、环境字段为 `environment`；保存配置后重启 Agent 连接 |
| CodeArts | stdio | 项目级 `mcp_settings.json`（设置 → MCP 工具）；改既有条目需手动重启 |
| 远程模式 | Streamable HTTP | 通用 `type: "http"`（opencode 为 `"remote"`）+ `url`；`mcp-huaweicloud-rds-supabase-mgr -t streamable-http`，端点 `/mcp`；生产部署应前置网关配置 HTTPS 与鉴权 |

不提供旧版 SSE 传输。


## 权限建议

- **只读发现**：RDS 应用/规格/可托管实例查询 + IAM 项目查询；创建选型所需的
  VPC、子网、可用区、EIP 查询经 KooCLI，权限随 KooCLI profile。
- **写操作**：只增加实际启用工具对应的 RDS 应用创建/变更权限与 VPC 安全组写权限。
- **危险操作**：删除类、改密、Key 重置建议使用单独身份或临时授权，并配合
  `HUAWEICLOUD_MCP_PROTECTED_*` 保护名单与确认规则。
- 不要为方便而把长期管理员凭证配置到 MCP 客户端；生产环境建议使用临时安全凭证。


## 开发、测试和发布

```bash
uv sync --all-groups
uv run ruff check src tests
uv run pytest                       # 默认不访问云上资源，80% 覆盖率门槛
uv run python tests/smoke_stdio.py  # 离线 stdio 冒烟
```

Live 验证只能在专用测试账号中显式启用；创建计费资源时必须在失败路径也执行清理，
并确认删除任务到达终态。发布前检查 wheel 元数据、全新 Python 3.10 环境安装与
MCP 工具列表。


## 贡献和支持

贡献流程、安全报告方式和版本变更分别见仓库根目录的 `CONTRIBUTING.md`、
`SECURITY.md` 和 `CHANGELOG.md`。普通问题可使用 GitHub Issue；凭证泄露和安全
问题不得提交到公开 Issue。


## 深入文档

- [用户指南](docs/USER_GUIDE.md)——安装、验证与自然语言操作全流程
- [工具契约](docs/TOOL_CONTRACTS.md)——输入输出与确认语义的权威定义
- [恢复规则](docs/RECOVERY.md)、[核对契约](docs/RECONCILIATION.md)——异常分流与 Auth 计划核对
- [本地秘密输入输出](docs/LOCAL_REQUESTS.md)——敏感请求引用机制
- [SDK 模式](docs/SDK.md)


## 许可证

MIT
