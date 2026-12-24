# Agent Adapter Lab 第三阶段汇总报告

## 当前阶段定位

目前处于 **阶段三（最小适配器原型）收尾**。四个目标软件的最小适配器均已在独立目录完成交付，阶段二与阶段三的既有本机实测结果全部沿用，本轮未重复发起任何模型请求，也未修改现有软件或账号配置。

| 阶段 | 状态 | 主要产出 |
|---|---|---|
| 阶段二：本机可行性验证 | 已完成 | `Agent-Adapter-Lab-第二阶段本机验证报告.md` |
| 阶段三：四个最小适配器 | **已全部交付（WorkBuddy 线上授权待补测）** | Codex CLI、DeepSeek Harness ACP、Codex Host MCP、WorkBuddy 只读状态适配器 |
| 阶段四：统一契约与进阶验证 | 待启动 | 见文末建议路线 |

## 四个最小适配器总览

| 对象 | 协议 / 接口 | 交付文件 | 本机实测 | 本地模拟测试 | 退出码约定 | 尚未验证 / 缺口 |
|---|---|---|---|---|---|---|
| Codex CLI | STDIN 非交互 `codex exec --json`，逐行 JSONL | `codex-cli-adapter/codex-adapter.mjs` | 固定文本返回 `AGENT_ADAPTER_LAB_PHASE3_CODEX_OK`，4 条有效事件；CLI 与适配器退出码均为 `0`（沿用交接记录）。**本轮补测**：对 `0.180.0-alpha.5` 发起 5 s 截止超时的真实任务，在 `turn.started` 后杀进程树，适配器退出码 `124`、子进程退出码 `1`、耗时 5707 ms，运行后无新增 `codex.exe` 残留（`codex-cli-adapter/verification-t03-timeout.json`） | 已覆盖非零退出、异常 JSONL、超时清理（沿用交接记录） | `0` 成功，`124` 超时，其他为子进程退出码或 `1` | 真实失败（`turn.failed`）与重试行为；适配器仅有截止超时，无显式取消 API；独立安装的 Codex CLI `0.167.0-alpha.3.2` 不识别 `--web-search/--no-read-memories/--no-subagents`（退出码 `2`），需用随 ChatGPT 桌面版附带的 `0.180.0-alpha.5` |
| DeepSeek Harness ACP | 随包 `dsh.cmd --profile acp` STDIO JSON-RPC 2.0 | `deepseek-acp-adapter/acp-adapter.mjs`、`acp-lifecycle-probe.mjs` | 仅发一次 `initialize`，返回协议版本 `1`；Harness 与适配器退出码均为 `0`（沿用交接记录）。**本轮补测**：定位 `D:\软件\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd`，`session-only` 两次通过（`initialize → session/new → session/list → session/close`，退出码 `0`，3538/5067 ms）；`fixed-prompt` 一次通过（`session/set_config_option` 选 `deepseek-account` 路由，3 条 `session/update`，`stopReason: end_turn`，退出码 `0`，6511 ms）。默认 `deepseek-official` 路由在启动环境无 `DEEPSEEK_API_KEY` 时 `session/prompt` 返回 `-32603`（`deepseek-acp-adapter/verification-t02-*.json`） | 已覆盖握手与退出超时（沿用交接记录）；本轮新增 `model-option` 选路与错误消息透出，模拟 **6/6 通过** | `0` 成功，`124` 超时，其他为子进程退出码或 `1` | `session/list` 固定返回 100 条而 `~/.dsh/sessions` 下有 360 个会话目录，新建会话已落盘但不在返回列表（上限或过滤规则待确认）；多会话隔离、`session/resume`、`session/cancel` 取消 |
| ChatGPT 随包 Codex Host | `codex.exe app-server --stdio` + 隔离 `CODEX_HOME` + 本地 MCP Server | `codex-host-mcp-adapter/Invoke-CodexHostMcp.ps1`、`fixed-text-server.cjs`、`verification.jsonl` | 隔离配置启动，协商 MCP `2025-06-18`，发现并调用 `fixed_text` 一次，收到 `AGENT_ADAPTER_LAB_MCP_STDIO_OK` 后先写记录再关闭，Host 与适配器退出码均为 `0`，无残留进程 | N/A（本地隔离实测已直接覆盖） | `0` 验证通过，非零失败 | 桌面界面 MCP 设置可见性、账号模式加载与桌面对话触发工具调用 |
| WorkBuddy | 官方只读 `GET https://www.workbuddy.cn/openapi/v2/localassistant`（需 `user.localassistant.readable`） | `workbuddy-status-adapter/workbuddy-status-adapter.mjs`、`mock-test.mjs`、`README.md` | 阶段二无凭证 GET 返回 HTTP `401`（`invalid_token`）；本轮环境检查 `WORKBUDDY_ACCESS_TOKEN` 等 4 个变量均未设置，直接运行 CLI 返回 `status: "unknown"`、`failure: "missing_token"`、退出码 `1`（未发网络请求） | Node.js `v26.13.1` 下 10/10 通过：在线、离线、缺少凭证、HTTP `401`、HTTP `403`、超时、缺失或非布尔 `data.online`、非法 JSON、HTTP `500` 及令牌不泄露 | `0` 已判定在线/离线，`124` 超时，`1` 未知/失败 | 缺少含 `user.localassistant.readable` 的有效 OAuth 2.1 Bearer 令牌；真实 `200` 与 `data.online` 待授权后单次实测 |

## 统一契约与安全边界检查

1. **退出码一致性**：三个 Node.js 适配器均采用 `0`（成功）、`124`（超时）、非零（失败/未知）约定；PowerShell 适配器以 `0` 与 `verification.jsonl` 的 `passed: true` 作为成功收据。
2. **明确区分未知与离线**：WorkBuddy 适配器仅在 HTTP 2xx 且 `data.online === false` 时判定 `offline`，其余异常或缺少凭证一律返回 `unknown`。
3. **凭证隔离**：WorkBuddy 适配器仅从环境变量读取令牌，无 CLI 明文令牌参数，输出对象、错误码与日志不回显令牌，不读取桌面客户端私有存储。
4. **独立目录隔离**：所有交付文件均位于 `outputs/`，测试运行目录位于 `work/`，未触及忆灵空间仓库，未修改现有软件或账号配置，未推送 Git。

## 证据来源分类

- **本机实测**：阶段二报告、交接任务书记录的 Codex CLI 与 DeepSeek ACP 实测、`codex-host-mcp-adapter/verification.jsonl`（包版本 `26.1218.5643.0`，`elapsedMs: 3191`）、本轮 WorkBuddy 环境变量检查与 CLI 缺凭证退出验证；以及 **v2 交接回写新增**：`deepseek-acp-adapter/verification-t02-session-only.json`、`deepseek-acp-adapter/verification-t02-fixed-prompt.json`、`codex-cli-adapter/verification-t03-timeout.json`。
- **本地模拟测试**：`workbuddy-status-adapter/mock-test.mjs`（10/10 通过）、`deepseek-acp-adapter/mock-lifecycle-test.mjs`（6/6 通过），以及交接任务书中已记录的 Codex CLI / DeepSeek ACP 模拟用例。
- **官方文档**：WorkBuddy Open API `GET /openapi/v2/localassistant` 及其 `user.localassistant.readable` 权限与布尔型 `data.online` 字段；Codex App Server 文档。
- **待验证项**：上述表中「尚未验证 / 缺口」列所列全部事项。

## v2 交接回写（本轮新增本机实测）

| 验收项 | 新增实测结论 | 证据文件 |
|---|---|---|
| T02 DeepSeek ACP | 定位随安装包 `dsh.cmd`：`D:\软件\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd`（不在 `PATH`）。零模型请求 `session-only` 两次通过；一次 `fixed-prompt` 通过（流式 `agent_thought_chunk` / `agent_message_chunk` / `usage_update`，最终 `stopReason: end_turn`，`session/close` 成功，退出码 `0`）。关键发现：默认 `deepseek-official` 路由在启动环境缺 `DEEPSEEK_API_KEY` 时 `session/prompt` 立即返回 `-32603`；用会话级 `session/set_config_option` 选 `deepseek-account` 路由即可正常完成，未改动任何持久化配置 | `verification-t02-session-only.json`、`verification-t02-fixed-prompt.json`；探针 `acp-lifecycle-probe.mjs` 新增 `--model-option` 与错误消息透出 |
| T03 Codex CLI | 以 `0.180.0-alpha.5` 执行 5 s 截止超时的真实任务：`thread.started` / `turn.started` 后被 `taskkill /T /F` 清理，适配器退出码 `124`、子进程退出码 `1`、耗时 5707 ms，运行后仅剩运行前已有的 2 个 ChatGPT 桌面 `codex.exe`，无新增残留。另发现独立安装的 `0.167.0-alpha.3.2` 与适配器参数不兼容（`--web-search` 未知参数，退出码 `2`） | `verification-t03-timeout.json` |
| T04 WorkBuddy | 再次确认 4 个常见令牌环境变量均未设置，未发网络请求，保持 `unknown / missing_token` | 沿用 `workbuddy-status-adapter/` |
| 离线回归 | `adapter-envelope/run-offline-regression.mjs` 全通过；`mock-lifecycle-test.mjs` 6/6 通过 | — |

## 阶段四建议路线

1. **定义统一适配器输出信封（纯离线，零风险）**：在不破坏各原型 CLI 行为的前提下，抽离统一的 JSON 结果 Schema（如 `adapter`、`ok`、`status`、`failure`、`timedOut`、`durationMs`、`exitCode`、`evidenceType`），供上层「跨软件多 AI 协作平台」调度层直接消费。（已交付 `adapter-envelope/envelope.mjs` 与离线回归。）
2. **补齐本地回归测试入口（纯离线）**：为 `codex-cli-adapter`、`deepseek-acp-adapter`、`workbuddy-status-adapter` 提供统一的离线模拟测试运行脚本，避免每次回归误触发模型请求。（已交付 `adapter-envelope/run-offline-regression.mjs`。）
3. **单次线上补测 WorkBuddy（需你提供授权）**：在受信任环境中注入含 `user.localassistant.readable` 的 `WORKBUDDY_ACCESS_TOKEN` 后，仅执行一次只读 GET，记录 `httpStatus` 与 `data.online`。
4. **进阶协议验证（按需）**：DeepSeek ACP 的 `session/cancel`、多会话隔离与 `session/resume`、`session/list` 上限确认；Codex CLI 的失败回合（`turn.failed`）与显式取消；ChatGPT 桌面端界面配置可见性确认。
