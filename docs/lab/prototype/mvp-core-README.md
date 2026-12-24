# mvp-core —— 阶段 2 MVP 最小闭环（MVP-A + MVP-B + MVP-C）

> **状态：验证性参考实现，已冻结（2026-12-23 22:10）。不是产品代码。**
> 本目录只用于证明「跨软件多 AI 协作平台」的技术链路可行：SQLite 状态机 + 统一信封调度 + DeepSeek/Codex 适配器 + 本地 STDIO MCP。产品形态、前端/后端技术栈、Git 仓库均未确定，因此本目录不再迭代，仅作为证据与参考实现保留。
> 原型痕迹（进正式仓库前需处理）：本机绝对路径写死、`node:sqlite` 实验 API、单机单用户、无 UI/打包/安装器、测试用固定令牌提示词、数据在 `data/`。
> 冻结声明与后续路径见 `outputs/Agent-Adapter-Lab-可行性结论-v1.md`。

2026-12-23 经项目所有者授权启动（授权范围：SQLite 任务状态机 + 统一信封调度 + DeepSeek/Codex 适配器 + WorkBuddy 只读占位）。零第三方依赖，仅用 Node.js 内置模块（`node:sqlite` 需 Node ≥ 22.5；本机 `v22.23.4`，启动时会打印一条 `ExperimentalWarning: SQLite`，不影响功能）。

## 文件

| 文件 | 作用 |
|---|---|
| `state.mjs` | 状态集合、合法迁移表、适配器与权限常量、`PlatformError` |
| `store.mjs` | SQLite 六表（`projects` / `tasks` / `task_events` / `evidence` / `handoffs` / `approvals`）、幂等建任务、受控迁移、证据索引、审批与复核、交接记录 |
| `dispatcher.mjs` | 适配器调度：`deepseek-acp`、`codex-cli` 执行器；`workbuddy-status` 只读状态占位（拒绝派单） |
| `loop.mjs` | 最小任务闭环 `TaskLoop`：建任务 → 入队 → 派单 → 验证 → 交付 → 验收；证据与 sha256 落盘 |
| `cli.mjs` | 命令行入口 |
| `mcp-server.mjs` | **MVP-B**：本地 STDIO MCP Server（newline-delimited JSON-RPC 2.0），8 个受控工具 |
| `verify-codex-host.mjs` | 隔离验证脚本：用临时 `CODEX_HOME` 启动随包 Codex Host（`codex.exe app-server --stdio`），确认 Host 能拉起本 MCP Server、发现 8 个工具并调用只读工具；不发起模型请求、不碰真实配置 |
| `verification/` | 隔离验证回执：`codex-host-isolated-receipt.jsonl`、`codex-mcp-list-copied-config.json` |
| `test-offline.mjs` | 离线测试 14 条（零模型请求、零外网请求，全部用进程内 mock runner） |
| `test-mcp-offline.mjs` | MCP 离线测试 16 条（含只读模式 3 条：4 工具面、拒绝写工具、真实子进程 `--read-only` 冒烟；均不派单） |
| `data/platform.sqlite` | 默认任务库（本轮 3 条真实任务记录） |
| `data/runs/<task_id>/` | 每次任务的输入与证据（`input.json`、`attempt-N/raw-result.json`、`attempt-N/envelope.json`） |

## 状态机

主路径：`PREPARING → QUEUED → DISPATCHED → ACCEPTED → RUNNING → VERIFYING → DELIVERED → REVIEWING → COMPLETED`
返工：`REVIEWING → REWORK → QUEUED`
异常态：`FAILED`、`TIMEOUT`、`CANCELLED`、`WAITING_APPROVAL`、`UNKNOWN_DELIVERY`

三条铁律在代码中的落点：

1. `DISPATCHED` 不等于 `ACCEPTED`/`RUNNING`：`DISPATCHED → RUNNING` 不在迁移表里，必须经 `ACCEPTED`。
2. `DELIVERED` 不等于 `COMPLETED`：`COMPLETED` 只能从 `REVIEWING` 进入，且必须由 `recordReview` 写入 `review_result`。
3. `UNKNOWN_DELIVERY` 禁止自动重试：迁移表里没有 `UNKNOWN_DELIVERY → QUEUED`；`requeue()` 遇到该状态直接抛 `manual_resolution_required`，只能用 `resolveUnknownDelivery()` 人工定性为 `DELIVERED` / `FAILED` / `CANCELLED`。

`UNKNOWN_DELIVERY` 判定：适配器在提示已发出后失败（`process_error`、`lifecycle_error`、`session_close_failed`、`nonzero_exit`、`invalid_jsonl`），既不是干净超时也不是模型明确报错。干净超时进 `TIMEOUT`，明确失败（如 `rpc_error`、未发提示即失败）进 `FAILED`。

## 权限与审批

- `L0`：只读状态查询（`status`），不能建任务。
- `L1`：只读执行任务，可自动派单（本轮的 DeepSeek/Codex 任务均为 L1，沙箱只读）。
- `L2` / `L3`：派单前必须人工审批。`dispatch()` 发现 `L2`/`L3` 任务时自动进入 `WAITING_APPROVAL` 并写入 `approvals(pending)`；`approve --decision approve` 后回到 `QUEUED` 才真正派发，`reject` 则 `CANCELLED`。已批准的审批记录会被该任务的后续派单复用，不重复建审批行。

## 幂等与恢复

- **建任务幂等**：`task_id` 为主键；重复 `createTask` 且 agent / 权限级一致 → 返回已有任务，不覆盖输入、不追加事件；agent 或权限级不一致 → `task_id_conflict`。
- **派单幂等**：任务已 `DELIVERED`/`REVIEWING`/`COMPLETED` 时再次 `dispatch` → 直接返回已落盘的 `envelope.json`（`reused: true, dispatched: false`），不会再调适配器。
- **重试**：`FAILED` / `TIMEOUT` / `REWORK` 只能经显式 `requeue()` 回到 `QUEUED`；每次派单写入 `attempt-N/` 子目录，历史证据不被覆盖。
- **验收**：`review --verdict COMPLETED|REWORK`；`loop`/`dispatch` 加 `--auto-review --expect <文本>` 时由确定性文本比对自动给出 `COMPLETED` 或 `REWORK`（不是模型评审）。

## 命令

```bash
# 平台状态：执行器可用性 + WorkBuddy 只读在线状态（无令牌时 unknown / missing_token，不发请求）
node outputs/mvp-core/cli.mjs status

# 一条命令跑完最小闭环（建任务 → 派单 → 验证 → 自动验收）
node outputs/mvp-core/cli.mjs loop --task-id T-001 --agent deepseek-acp \
  --prompt "Please reply with only this exact token and nothing else: TOKEN" \
  --expect TOKEN --auto-review --timeout-ms 90000

# 分步
node outputs/mvp-core/cli.mjs create   --task-id T-002 --agent codex-cli --prompt "..." [--level L1]
node outputs/mvp-core/cli.mjs dispatch --task-id T-002 [--expect TEXT] [--auto-review] [--timeout-ms 120000]
node outputs/mvp-core/cli.mjs review   --task-id T-002 --verdict COMPLETED --comment "ok"
node outputs/mvp-core/cli.mjs requeue  --task-id T-002
node outputs/mvp-core/cli.mjs approve  --approval-id 1 --decision approve
node outputs/mvp-core/cli.mjs list     [--status QUEUED] [--agent codex-cli]
node outputs/mvp-core/cli.mjs get      --task-id T-002
```

通用选项：`--db PATH`（默认 `outputs/mvp-core/data/platform.sqlite`）、`--runs-dir DIR`、`--dsh-path`、`--codex-path`、`--model-option`、`--evidence live|mock`。
退出码：`0` 正常（含 `WAITING_APPROVAL` 等待审批），`124` 任务超时，`1` 失败或参数错误（错误以 JSON 输出到 stderr）。

## MCP 入口（MVP-B）

```bash
node outputs/mvp-core/mcp-server.mjs [--db PATH] [--runs-dir DIR] [--dsh-path PATH] [--codex-path PATH] [--model-option JSON]
```

- 传输：STDIO，换行分隔的 JSON-RPC 2.0；`stdout` 只输出协议消息，告警与错误走 `stderr`。不监听端口。
- 协议：`initialize` 协商 `2025-06-18`（也接受 `2025-03-26` / `2024-11-05`，未知版本回落到 `2025-06-18`）；支持 `notifications/initialized`、`ping`、`tools/list`、`tools/call`。
- 工具结果：成功 `{content:[{type:"text",text:"<JSON>"}], isError:false}`；业务错误（非法参数、非法迁移、任务不存在、只读适配器拒绝派单等）以 `isError:true` 返回结构化 `{ok:false,error:{code,message,detail}}`；未知工具/未知方法走 JSON-RPC 错误 `-32602` / `-32601`。

| 工具 | 级别 | 参数 | 行为 |
|---|---|---|---|
| `platform_get_status` | L0 | 无 | 执行器可用性 + WorkBuddy 只读状态（`online`/`offline`/`unknown`） |
| `project_get_memory` | L0 | `project_id?` | 项目目标、已批准决策、约束、交接记录 |
| `task_list` | L0 | `status?`, `agent?`, `project_id?` | 任务列表 |
| `task_get` | L0 | `task_id` | 任务 + 事件流 + 证据索引 + 审批记录 |
| `task_create` | L1 | `task_id`, `agent`, `prompt`, `title?`, `permission_level?`, `project_id?`, `created_by?` | 幂等建任务并 `QUEUED` |
| `task_dispatch` | L1/L2 | `task_id`, `expect_text?`, `auto_review?`, `reviewer?`, `timeout_ms?`, `evidence?`, `wait?` | 派单并返回结果信封；L2/L3 先停 `WAITING_APPROVAL`；已交付任务直接复用；`wait:false` 后台执行立即返回 |
| `task_record_review` | L1 | `task_id`, `verdict`（`COMPLETED`/`REWORK`）, `comment?`, `reviewer?` | 记录主管验收结论 |
| `approval_request` | L3 | `task_id`, `level`（`L2`/`L3`）, `action_summary` | 对排队任务发起人工审批，任务阻塞在 `WAITING_APPROVAL`，由人工用 CLI `approve` 决定 |

接入 MCP 宿主的示例配置（如 Codex / ChatGPT 的 MCP 配置，仅本机 STDIO）：

```json
{
  "mcpServers": {
    "agent-adapter-lab": {
      "command": "node",
      "args": ["C:\\Users\\54628\\Documents\\Codex\\2026-12-23\\agent-adapter-lab-ai-1-deepseek\\outputs\\mvp-core\\mcp-server.mjs", "--read-only"]
    }
  }
}
```

### 只读模式 `--read-only`（方案 C，已接入真实 Codex 配置）

```bash
node outputs/mvp-core/mcp-server.mjs --read-only        # 或设环境变量 MVP_MCP_READ_ONLY=1
```

- `tools/list` 只返回 4 个 L0 读工具：`platform_get_status`、`project_get_memory`、`task_list`、`task_get`；`initialize.instructions` 会声明只读。
- `task_create`、`task_dispatch`、`task_record_review`、`approval_request` 即使被调用也返回 `isError: true`、`error.code: "read_only_mode"`，不会写库、不会启动任何执行器；未知工具仍是 JSON-RPC `-32602`。
- 真实 `C:\Users\54628\.codex\config.toml` 已追加 `[mcp_servers.agent-adapter-lab]`（`args` 末尾带 `--read-only`），备份为 `config.toml.bak-20261223-213502`；撤销时恢复备份或删掉该块即可。桌面端需重启或新开会话才会加载新配置。
- 实测：`codex mcp list --json` 显示 `agent-adapter-lab`（`enabled: true`）；隔离 Host 以 `--read-only` 启动后发现 4 个工具、`task_create` 被 `read_only_mode` 拒绝；用配置里的同一条命令直连真实任务库：4 工具、`task_list` 返回 3 条、`task_get` 读到 `T-MVP-20261223-DS-001`（`COMPLETED`，9 事件/3 证据）、`task_create`/`task_dispatch` 均被拒且任务数仍为 3、退出码 0。证据：`verification/codex-host-isolated-readonly-receipt.jsonl`、`work/readonly-real-config-smoke.json`。

### Codex Host 隔离验证（零改动、零模型请求）

```bash
node outputs/mvp-core/verify-codex-host.mjs
```

脚本在 `work/codex-host-mvp-<id>/` 下建临时 `CODEX_HOME`（只含本 MCP Server 的最小配置）、空工作区和临时数据目录，以清洗过的环境变量启动随包 `codex.exe app-server --stdio --strict-config`，依次调用 `initialize → thread/start(ephemeral) → mcpServerStatus/list → mcpServer/tool/call(platform_get_status / task_list / task_create) → thread/unsubscribe`，结束后删除临时目录并写回执到 `verification/codex-host-isolated-receipt.jsonl`。真实 `~/.codex/config.toml` 全程不改。

实测结果：`initialize` 回报 `isolatedHome: true`；`mcpServerStatus/list` 发现 `agent-adapter-lab` 的 **8 个工具**（`serverCapabilities: ["tools"]`）；Host 发起 `platform_get_status` 返回 `workbuddy-status: unknown / missing_token`、两个执行器可用；`task_list` 返回 `count: 0`；`task_create` 返回 `created: true, status: QUEUED`（未派单）；Host 退出码 `0`、`stderr` 0 行、耗时约 1.2 s；临时目录已删除。另用「真实配置副本 + 追加块」的临时 `CODEX_HOME` 跑 `codex mcp list --json`，`agent-adapter-lab` 显示 `enabled: true`，原 `node_repl` 条目不受影响（`verification/codex-mcp-list-copied-config.json`）。

## 适配器默认值

| 适配器 | 默认启动器 | 环境变量覆盖 |
|---|---|---|
| `deepseek-acp` | `D:\软件\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd` | `MVP_DSH_PATH` |
| `codex-cli` | `C:\Program Files\WindowsApps\OpenAI.Codex_26.1218.5643.0_x64__2p2nqsd0c76g0\app\resources\codex.exe`（`0.180.0-alpha.5`） | `MVP_CODEX_PATH` |
| `workbuddy-status` | 官方只读端点，令牌只从 `WORKBUDDY_ACCESS_TOKEN` 读取 | 同左 |

DeepSeek 会话模型路由默认 `["deepseek-account","deepseek-flash"]`（经 `session/set_config_option` 仅作用于本次会话；默认的 `deepseek-official` 路由需要启动环境有 `DEEPSEEK_API_KEY`）。

## 实测（2026-12-23 晚，真实模型请求共 3 次）

| 任务 | 适配器 | 结果 | 耗时 | 证据 |
|---|---|---|---|---|
| `T-MVP-20261223-DS-001` | `deepseek-acp` | `COMPLETED`，回复 `AGENT_ADAPTER_LAB_MVP_LOOP_OK`，`stopReason: end_turn`，会话 `4c338427-7a33-4871-9117-58ae316f4b90` | 7507 ms | `data/runs/T-MVP-20261223-DS-001/` |
| `T-MVP-20261223-CODEX-001` | `codex-cli` | `COMPLETED`，回复 `AGENT_ADAPTER_LAB_MVP_LOOP_CODEX_OK`，4 条事件 | 14240 ms | `data/runs/T-MVP-20261223-CODEX-001/` |
| `T-MVP-20261223-MCP-001` | `deepseek-acp`（经 MCP `task_create` → `task_dispatch`） | `COMPLETED`，回复 `AGENT_ADAPTER_LAB_MVP_MCP_OK`，`stopReason: end_turn`，会话 `3b000732-3957-4cc3-9058-a097e41f31eb` | 7195 ms | `data/runs/T-MVP-20261223-MCP-001/` |

三条任务的事件流均为 `PREPARING → QUEUED → DISPATCHED → ACCEPTED → RUNNING → VERIFYING → DELIVERED → REVIEWING → COMPLETED`（9 条事件），证据 3 条（`task`/`log`/`report`），sha256 与文件一致。对已完成任务重复执行 `loop`：308 ms 返回 `reused: true, dispatched: false`，事件与证据数量不变，未产生新的模型请求。

`status` 实测：`deepseek-acp` / `codex-cli` 可用；`workbuddy-status` 为 `unknown / missing_token`（`evidenceType: unknown`，未发网络请求），不阻塞调度。

MCP 实测（`work/mvp-mcp-live-demo.mjs`，真实子进程 STDIO）：`initialize` 协商 `2025-06-18` → `tools/list` 8 个工具 → `platform_get_status`（WorkBuddy `unknown`）→ `task_create`（`QUEUED`）→ `task_dispatch`（`COMPLETED`）→ `task_get`（9 步事件、3 类证据），服务端退出码 `0`，`stderr` 仅 2 行（SQLite 实验 API 告警）。完整报文见 `work/mvp-mcp-live-demo-transcript.json`。

桌面会话实测（方案 C 只读，2026-12-23 22:04:54 +08，项目所有者在 ChatGPT 桌面 / Codex 发起）：模型 `gpt-6.2-sol` 在新会话中调用 `platform_get_status` 成功，返回 `deepseek-acp` 启动器存在、`codex-cli` 可用、`workbuddy-status` `unknown / missing_token`。桌面日志佐证：22:04:43 本服务被拉起并返回只读说明；22:04:49–22:04:58 该轮执行两次工具调用；`tool_catalog` 显示 `available_server_count=1 unavailable_server_count=0 tool_count=4`。证据：`verification/desktop-session-platform-get-status.json`。

## 未做 / 边界

- **桌面端只读已走通**：真实 `~/.codex/config.toml` 按方案 C 只读接入（`--read-only`），22:02 重启后桌面加载并拉起服务，22:04:54 桌面会话成功调用 `platform_get_status`。桌面端全工具模式（去掉 `--read-only`，允许 `task_create`/`task_dispatch`）尚未开启，需另行确认。
- **WorkBuddy 仅状态位**：不能派发任务；完整消息控制属阶段 3。
- **Codex 工作区写入任务**：`codex-cli` 当前固定只读沙箱与临时会话，写入类任务未实现。
- 任务库默认使用 `node:sqlite` 实验 API；Node 版本升级后需回归。
- 所有服务与数据仅在本机，不监听端口、不暴露公网；任务记录与日志不写入任何令牌。
