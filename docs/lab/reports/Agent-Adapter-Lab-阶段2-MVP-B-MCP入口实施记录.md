# Agent Adapter Lab 阶段 2 MVP-B 实施记录（本地 STDIO MCP 入口）

日期：2026-12-23 晚（紧接 MVP-A/C 之后）
目录：`C:\Users\54628\Documents\Codex\2026-12-23\agent-adapter-lab-ai-1-deepseek\outputs\mvp-core\`
运行环境：Node.js `v22.23.4`，零第三方依赖。

## 一、交付

| 文件 | 说明 |
|---|---|
| `mvp-core/mcp-server.mjs` | 本地 STDIO MCP Server：换行分隔 JSON-RPC 2.0，`stdout` 仅协议消息，`stderr` 承载告警/错误；不监听端口 |
| `mvp-core/test-mcp-offline.mjs` | MCP 离线测试 13 条（12 条进程内工具流 + 1 条真实子进程 stdio 冒烟） |
| `mvp-core/README.md` | 新增「MCP 入口」章节：工具表、协议协商、错误语义、宿主配置示例、MCP 实测 |
| `work/mvp-mcp-live-demo.mjs` + `work/mvp-mcp-live-demo-transcript.json` | 真实 STDIO 演示客户端与完整报文记录（中间产物） |

## 二、协议与工具面（对应授权方案 3.4）

- `initialize`：协商 `2025-06-18`（接受 `2025-03-26` / `2024-11-05`，未知版本回落 `2025-06-18`），返回 `capabilities.tools` 与 `serverInfo {name: "agent-adapter-lab-mvp-core", version: "0.2.0"}`。
- 通知：`notifications/initialized`、`notifications/cancelled` 不回包；`ping` 返回 `{}`。
- 错误语义：未知工具 `-32602`、未知方法 `-32601`、非法 JSON-RPC `-32600`、解析失败 `-32700`；业务错误（`invalid_arguments`、`readonly_adapter`、`task_not_found`、`illegal_transition`、`not_queued`、`manual_resolution_required` 等）以 `isError: true` 的结构化 JSON 返回，便于模型自行纠正。

| 工具 | 级别 | 说明 |
|---|---|---|
| `platform_get_status` | L0 | 执行器可用性 + WorkBuddy 只读状态（`online`/`offline`/`unknown`） |
| `project_get_memory` | L0 | 项目目标、已批准决策、约束、交接记录 |
| `task_list` / `task_get` | L0 | 任务列表；单任务含事件流、证据索引、审批记录 |
| `task_create` | L1 | 幂等建任务并 `QUEUED`；只读适配器 `workbuddy-status` 被拒（`readonly_adapter`） |
| `task_dispatch` | L1/L2 | 派单并返回信封；L2/L3 先停 `WAITING_APPROVAL`；已交付任务复用不重跑；`wait:false` 后台执行 |
| `task_record_review` | L1 | `COMPLETED` / `REWORK`，仅 `REVIEWING`/`DELIVERED` 可评审 |
| `approval_request` | L3 | 对排队任务发起人工审批，任务阻塞 `WAITING_APPROVAL`，由人工用 CLI `approve` 决定 |

## 三、验证

### 离线（零模型请求、零外网请求）

`node outputs/mvp-core/test-mcp-offline.mjs` → **13/13 通过**：

- 协议：版本协商与回落、通知不回包、`ping`、未知工具/方法/版本错误码、非对象 arguments 拒绝；
- 工具面：8 个工具齐全且 schema 合法；`platform_get_status` 在无令牌时返回 WorkBuddy `unknown / missing_token`（`evidenceType: unknown`）；
- 业务流（进程内 mock runner）：`task_create` 幂等与参数校验、`task_list`/`task_get` 事件与证据、`task_dispatch` 成功与复用（runner 只调 1 次）、手工评审与非法 verdict、超时→`TIMEOUT`、歧义→`UNKNOWN_DELIVERY` 且再派单被拒、L2 审批闸门与 L3 `approval_request`、`wait:false` 后台完成；
- 传输：真实子进程 `node mcp-server.mjs --db <temp> --runs-dir <temp>` 完成 `initialize → tools/list → platform_get_status → task_create → task_get`，`stdout` 无杂散行、退出码 `0`，全程未派单。

### 真实 STDIO 演示（1 次模型请求）

`node work/mvp-mcp-live-demo.mjs`（真实子进程 + 真实任务库）：

| 步骤 | 结果 |
|---|---|
| `initialize` | `protocolVersion: 2025-06-18`，`serverInfo: agent-adapter-lab-mvp-core 0.2.0` |
| `tools/list` | 8 个工具 |
| `platform_get_status` | WorkBuddy `unknown`；两个执行器可用 |
| `task_create` `T-MVP-20261223-MCP-001`（`deepseek-acp`，L1） | `created: true`，`QUEUED` |
| `task_dispatch`（`expect_text` + `auto_review`） | `COMPLETED`，回复 `AGENT_ADAPTER_LAB_MVP_MCP_OK`，`stopReason: end_turn`，会话 `3b000732-3957-4cc3-9058-a097e41f31eb`，7195 ms |
| `task_get` | 9 步事件流、3 类证据（`task`/`log`/`report`） |
| 服务端退出 | 退出码 `0`，`stderr` 仅 2 行（SQLite 实验 API 告警） |

阶段 2 真实模型请求累计 **3 次**（DS-001、CODEX-001、MCP-001），均为固定令牌最小提示。

## 四、仍未做

- 尚未把 ChatGPT 桌面 / 随包 Codex Host 指向本 MCP Server 做一次真实「桌面对话触发工具」（需要改宿主配置，属 T01 剩余项，须另行确认）。
- WorkBuddy 仅只读状态位；Codex 工作区写入任务未实现；`node:sqlite` 为实验 API。
- 未初始化 Git、未推送、未改任何现有软件或账号配置。
