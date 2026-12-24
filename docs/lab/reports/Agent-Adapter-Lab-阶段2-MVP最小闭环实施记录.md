# Agent Adapter Lab 阶段 2 MVP 最小闭环实施记录（MVP-A + MVP-C）

日期：2026-12-23 晚
授权：项目所有者于本轮对话确认「授权阶段 2 最小闭环（SQLite 任务状态机 + 统一信封调度 + DeepSeek/Codex 适配器，跑通最小任务闭环；WorkBuddy 只读占位）」。
目录：`C:\Users\54628\Documents\Codex\2026-12-23\agent-adapter-lab-ai-1-deepseek\outputs\mvp-core\`
运行环境：Node.js `v22.23.4`（内置 `node:sqlite`），零第三方依赖。

## 一、本轮交付

| 文件 | 说明 |
|---|---|
| `mvp-core/state.mjs` | 15 个任务状态、合法迁移表、适配器/权限常量、`PlatformError` |
| `mvp-core/store.mjs` | SQLite 六表（`projects`、`tasks`、`task_events`、`evidence`、`handoffs`、`approvals`）、可重入事务、幂等建任务、受控迁移、审批、复核、`UNKNOWN_DELIVERY` 人工定性 |
| `mvp-core/dispatcher.mjs` | `deepseek-acp`、`codex-cli` 执行器；`workbuddy-status` 只读占位并拒绝派单；`getPlatformStatus` |
| `mvp-core/loop.mjs` | `TaskLoop`：建任务 → 入队 → 派单 → 验证信封 → 交付 → 验收；`attempt-N/` 证据落盘与 sha256 |
| `mvp-core/cli.mjs` | `status / create / dispatch / review / requeue / approve / list / get / loop` |
| `mvp-core/test-offline.mjs` | 离线测试 14 条 |
| `mvp-core/README.md` | 用法、状态机、幂等语义、适配器默认值、未做项 |
| `mvp-core/data/platform.sqlite` + `data/runs/` | 本轮 2 条真实任务的库与证据 |
| 探针扩展 | `deepseek-acp-adapter/acp-lifecycle-probe.mjs` 新增 `promptText`、`sessionId`、`finalMessage`、`thoughtText`、`usage`、`promptSent`；`adapter-envelope/envelope.mjs` 的 DeepSeek 归一化补 `finalMessage`/`stopReason`/`sessionId`（向后兼容） |

## 二、离线验证

| 套件 | 结果 |
|---|---|
| `mvp-core/test-offline.mjs` | **14/14 通过**：成功闭环与证据 sha256、建任务幂等与 `task_id_conflict`、派单幂等（runner 只调 1 次）、非法迁移（`QUEUED→COMPLETED`、`DISPATCHED→RUNNING`）、超时→`TIMEOUT`→显式 requeue→`COMPLETED`、干净失败→`FAILED`、歧义失败→`UNKNOWN_DELIVERY` 且 `dispatch`/`requeue` 均被拒绝、`resolveUnknownDelivery` 后可重试、返工 `REWORK→QUEUED→COMPLETED`（两次 attempt 目录）、非法信封→`FAILED`、runner 抛错→`FAILED`、L2 审批通过与 L3 审批拒绝、只读适配器拒绝建任务/派单、WorkBuddy 无令牌 `unknown/missing_token`、项目与交接记录 |
| `deepseek-acp-adapter/mock-lifecycle-test.mjs` | **7/7 通过**（新增自定义 `promptText` 用例，并断言 `finalMessage`/`sessionId`/`promptSent`） |
| `adapter-envelope/run-offline-regression.mjs` | **10/10 通过** |

三套离线测试均为零模型请求、零外网请求。

## 三、真实最小闭环（共 2 次模型请求）

| 任务 | 适配器 | 最终状态 | 回复 | 耗时 | 会话 / 事件 |
|---|---|---|---|---|---|
| `T-MVP-20261223-DS-001` | `deepseek-acp` | `COMPLETED` | `AGENT_ADAPTER_LAB_MVP_LOOP_OK`，`stopReason: end_turn` | 7507 ms | 会话 `4c338427-7a33-4871-9117-58ae316f4b90` |
| `T-MVP-20261223-CODEX-001` | `codex-cli` | `COMPLETED` | `AGENT_ADAPTER_LAB_MVP_LOOP_CODEX_OK`，4 条 JSONL 事件 | 14240 ms | — |

- 事件流（两条相同）：`null→PREPARING(user) → QUEUED(user) → DISPATCHED(dispatcher) → ACCEPTED(agent) → RUNNING(agent) → VERIFYING(verifier) → DELIVERED(verifier) → REVIEWING(supervisor) → COMPLETED(supervisor)`，共 9 条。
- 证据：每条任务 3 条（`task` 输入、`log` 原始结果、`report` 信封），文件均存在且 sha256 与库内一致。
- 验收：`--auto-review --expect <令牌>` 做确定性文本比对，命中即 `COMPLETED`；不是模型评审。
- 幂等复跑：对 `T-MVP-20261223-DS-001` 再执行一次 `loop`，308 ms 返回 `reused: true, dispatched: false`，事件仍 9 条、证据仍 3 条，未触发新模型请求。
- `status`：`deepseek-acp`、`codex-cli` 可用；`workbuddy-status` 为 `unknown / missing_token`（`evidenceType: unknown`，未发请求），不阻塞调度。

## 四、三条铁律与权限的落点

1. `DISPATCHED` 不等于 `ACCEPTED`/`RUNNING`：迁移表无 `DISPATCHED → RUNNING`，必须经 `ACCEPTED`；离线测试显式断言。
2. `DELIVERED` 不等于 `COMPLETED`：只有 `REVIEWING` 能进入 `COMPLETED`，且 `review_result` 由 `recordReview` 写入。
3. `UNKNOWN_DELIVERY` 禁止自动重试：无 `UNKNOWN_DELIVERY → QUEUED` 迁移，`requeue()` 直接抛 `manual_resolution_required`，只能人工定性后走 `FAILED`/`DELIVERED`/`CANCELLED`。
4. 审批：`L2`/`L3` 任务 `dispatch` 自动停在 `WAITING_APPROVAL` 并写入 `approvals(pending)`；`approve --decision approve|reject` 后才继续或取消，重复 `dispatch` 不重复建审批行。

## 五、尚未实施 / 边界

- **MVP-B（本地 STDIO MCP 入口）**：已在同日后续交付（`mvp-core/mcp-server.mjs`，8 个工具，离线 13/13 与真实 STDIO 演示通过），详见 `Agent-Adapter-Lab-阶段2-MVP-B-MCP入口实施记录.md`；本记录正文保持 MVP-A/C 当时状态。
- **MVP-D 部分**：`codex-cli` 已作为第二执行方接入（只读、临时会话、`--ignore-user-config`），工作区写入类任务尚未实现。
- **MVP-E 部分**：`workbuddy-status` 只读占位已接入；缺令牌仍为 `unknown`，完整消息控制留待阶段 3。
- 未接入 ChatGPT 随包 Codex Host（T01 仍为独立适配器验证）。
- 任务库依赖 `node:sqlite` 实验 API，Node 版本变化需回归。
- 未初始化 Git、未推送，未修改任何现有软件或账号配置；所有数据仅在本机 `outputs/mvp-core/data/`。
