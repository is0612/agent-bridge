# Agent Adapter Lab 交接任务书 v2 回写报告（T01–T06）

日期：2026-12-23 晚
工作目录：`C:\Users\54628\Documents\Codex\2026-12-23\agent-adapter-lab-ai-1-deepseek`
Node.js：`v22.23.4`（本轮实测环境）

本轮仅做可行性验证：未进入阶段 2 MVP 实施，未初始化 Git，未修改现有软件或账号配置，未访问忆灵空间仓库，未从桌面客户端私有存储提取凭证。

## 一、T01–T06 结论对账

| 验收项 | 对象 | 本机实测（截至本轮） | 离线模拟 | 官方文档 | 待验证 |
|---|---|---|---|---|---|
| **T01** | ChatGPT 随包 Codex Host `26.1218.5643.0` | 隔离 `CODEX_HOME` 启动本地 STDIO MCP Server，协商 `2025-06-18`，发现并调用 `fixed_text` 一次，收到 `AGENT_ADAPTER_LAB_MCP_STDIO_OK` 后先写记录再关闭，退出码 `0`（沿用 `codex-host-mcp-adapter/verification.jsonl`，本轮未复跑） | N/A（本地隔离实测直接覆盖） | Codex App Server 文档 | 桌面 UI 的 MCP 设置可见性、账号模式配置加载、桌面对话触发工具调用 |
| **T02** | DeepSeek Harness ACP | **本轮新增**：定位 `dsh.cmd` 完整路径；`session-only` 两次通过（退出码 `0`，3538 / 5067 ms）；`fixed-prompt` 一次通过（3 条 `session/update` 流、`stopReason: end_turn`、`session/close` 成功，退出码 `0`，6511 ms）；已解压会话日志核对 `assistant/message` 文本为 `AGENT_ADAPTER_LAB_ACP_T02_OK`（`deepseek-account` / `deepseek-flash`）。见 `deepseek-acp-adapter/verification-t02-session-only.json`、`verification-t02-fixed-prompt.json` | `mock-lifecycle-test.mjs` 扩至 **6/6 通过**（新增 `--model-option` 选路成功与拒绝两条用例，并透出 RPC 错误消息） | ACP JSON-RPC 2.0 会话生命周期 | `session/list` 固定返回 100 条而 `~/.dsh/sessions` 下有 360 个会话目录，新建会话已落盘但不在返回列表（上限或过滤规则待确认）；多会话隔离、`session/resume`、`session/cancel` |
| **T03** | Codex CLI | 固定文本实测返回 `AGENT_ADAPTER_LAB_PHASE3_CODEX_OK`、4 条事件、退出码 `0`（沿用）。**本轮新增**：`0.180.0-alpha.5` 上 5 s 截止超时的真实任务，`thread.started` / `turn.started` 后杀进程树，适配器退出码 `124`、子进程退出码 `1`、耗时 5707 ms，运行后无新增 `codex.exe` 残留。见 `codex-cli-adapter/verification-t03-timeout.json` | 统一离线回归全通过（沿用）；新增实测未改适配器 | — | 失败回合 `turn.failed`、重试与幂等；显式取消 API（当前仅有截止超时） |
| **T04** | WorkBuddy | 只读状态适配器沿用：本机 4 个令牌环境变量本轮再次确认为未设置，未发网络请求，`unknown / missing_token`（退出码 `1`）；此前无凭证 GET 返回 `401 invalid_token` | `mock-test.mjs` 10/10 通过（沿用） | `GET /openapi/v2/localassistant`，需 `user.localassistant.readable`，`data.online` 为布尔 | 有效 OAuth 2.1 Bearer 令牌下的线上 `200` 与 `data.online`；外部派发任务并完整提取回复 |
| **T05** | 统一结果信封与任务闭环 | 离线回归 `adapter-envelope/run-offline-regression.mjs` 本轮复跑全通过（零模型请求、零外网请求） | 信封归一化与各适配器离线用例 | — | SQLite 状态机、MCP 调度中心、`GPT → 工作台 → Agent → GPT 验收` 端到端闭环（待产品定型并授权） |
| **T06** | 异常恢复 | 离线回归覆盖超时（`124`）、非零退出、非法 JSONL、协议版本不匹配、缺凭证、鉴权/HTTP 错误、缺失 `data.online`；本轮新增真实超时清理（T03）与真实 RPC 错误（`-32603`）记录 | 同上 | — | 真实断线恢复、唯一 `task_id` 幂等防重复派单、`UNKNOWN_DELIVERY` 人工确认 |

## 二、本轮新增实测详情

### T02-a 定位 `dsh.cmd`

- `where dsh` 无结果，不在 `PATH`。通过运行中进程 `D:\软件\DeepSeek Harness\DeepSeek Harness.exe` 与安装目录定位到：
  `D:\软件\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd`（内部以 `ELECTRON_RUN_AS_NODE=1` 调用 `app.asar\dsh\node_modules\@deepseek-ai\dsh-desktop-host\lib\cli.js --profile acp`）。
- 路径含空格与中文，探针原有 `.cmd` 引号包装可正常启动，无需改动。

### T02-b 零模型请求 `session-only`（两次均通过）

```text
initialize  -> protocolVersion 1, sessionCapabilities {close, list, resume}
session/new -> sessionId 返回
session/list -> sessionCount 100, createdSessionFound false
session/close -> {} 成功，进程退出码 0
```

耗时：第 1 次 5067 ms（步骤 3994 / 4493 / 4934 / 4943 ms），第 2 次 3538 ms（2870 / 3249 / 3452 / 3455 ms）。无非法 JSONL 行，stderr 各 1 行。

### T02-c `fixed-prompt`（经用户确认后执行）

- **首次（默认路由）失败**：`session/prompt` 立即返回 JSON-RPC `-32603`，探针退出码 `1`（耗时 4821 ms）。诊断得到的错误消息：
  `Internal error: turn failed: llm-deepseek: no API key for provider route "deepseek-official"; store DEEPSEEK_API_KEY through the credentials service ... or export DEEPSEEK_API_KEY in the launching environment`
  原因：`session/new` 返回的 `configOptions.model.currentValue` 为 `["deepseek-official","deepseek-v4-flash"]`，该路由要求启动环境有 `DEEPSEEK_API_KEY`，CLI 子进程环境中未设置。
- **改用会话级选路后成功**：在 `session/new` 后调用 `session/set_config_option {configId:"model", value:"[\"deepseek-account\",\"deepseek-flash\"]"}`（仅作用于本次会话，不写入任何持久化配置），随后 `session/prompt` 正常：
  - 流式通知 3 条：`agent_thought_chunk` 1、`agent_message_chunk` 1（文本 `AGENT_ADAPTER_LAB_ACP_T02_OK`）、`usage_update` 1（`used: 6930, size: 1048576`）；
  - 最终响应 `stopReason: "end_turn"`；`session/close` 返回 `{}`；进程退出码 `0`；总耗时 6511 ms。
- 模型请求计数：诊断 1 次 + 正式探针 1 次，共 2 次最小固定令牌请求（同一提示词、同一 `deepseek-account` 路由）；另 1 次在模型调用前即失败。
- 会话日志核对（19:30 复核）：解压 `~/.dsh/sessions/.../session.v4.jsonl.zstd`，正式探针会话 `efb8be3b-0176-429d-bdaf-825e8399fccc` 与诊断会话 `b8bcfa67-785d-4eda-83fd-92be19582a41` 的 `assistant/message` 文本均为 `AGENT_ADAPTER_LAB_ACP_T02_OK`（`provider: deepseek-account`，`model: deepseek-flash`）；失败尝试会话 `73ebb1cd-...` 仅有 `assistant/attempt`，无 `assistant/message`，与 `-32603` 一致。
- 探针改动：`acp-lifecycle-probe.mjs` 新增 `--model-option JSON`（调用 `session/set_config_option` 并校验回显）、输出 `updateTypes`、并在失败步骤记录 `errorMessage`（截断 300 字符）。

### T03 Codex CLI 真实超时与进程清理

- 版本发现：独立安装的 `C:\Users\54628\AppData\Local\OpenAI\Codex\bin\f71a721e0e6193a9\codex.exe` 为 `codex-cli 0.167.0-alpha.3.2`，不识别适配器参数 `--web-search`（`exec` 子命令报 `unexpected argument`，退出码 `2`，386 ms）。随 ChatGPT 桌面版 `26.1218.5643.0` 附带的 `codex.exe` 为 `codex-cli 0.180.0-alpha.5`（与阶段二一致），本轮实测使用该二进制，**适配器参数未改动**。
- 测试：`--timeout-ms 5000`，只读、`--ephemeral`、`--ignore-user-config`，提示词要求输出 1–500 的整数列表。结果：收到 `thread.started`、`turn.started` 后超时触发 `taskkill /T /F`，`failure: "timeout"`、`timedOut: true`、子进程退出码 `1`、适配器退出码 `124`、耗时 5707 ms，无非法 JSONL。
- 清理核对：运行前后各查一次 `codex` 进程，运行前已有 2 个 ChatGPT 桌面进程（PID 13396 / 42244，启动时间 11:09 / 17:32），运行后仅剩这 2 个，无新增残留。

## 三、本轮新增 / 修改文件

| 文件 | 说明 |
|---|---|
| `outputs/deepseek-acp-adapter/verification-t02-session-only.json` | T02 零模型请求实测记录（两次） |
| `outputs/deepseek-acp-adapter/verification-t02-fixed-prompt.json` | T02 固定提示实测记录、阻塞原因与选路方案 |
| `outputs/codex-cli-adapter/verification-t03-timeout.json` | T03 真实超时与进程清理记录 |
| `outputs/deepseek-acp-adapter/acp-lifecycle-probe.mjs` | 新增 `--model-option`、`updateTypes`、`errorMessage` 记录 |
| `outputs/deepseek-acp-adapter/mock-lifecycle-test.mjs` | 扩至 6 条用例（新增选路成功 / 选路拒绝） |
| `outputs/Agent-Adapter-Lab-第三阶段汇总报告.md` | 回写 T02 / T03 实测结论与证据分类 |

中间产物（未纳入交付）：`work/deepseek-acp-t02-session-only-1798023821/`、`work/deepseek-acp-t02-fixed-prompt-1798024680/`（含诊断脚本与原始响应）、`work/deepseek-acp-t02-fixed-prompt-ok-1798024751/`、`work/codex-cancel-1798023789/`。

## 四、仍未验证（按优先级）

1. **WorkBuddy 线上补测**：需含 `user.localassistant.readable` 的令牌，一次只读 GET 即可；外部派发任务与回复提取仍无接口结论。
2. **T02 剩余**：`session/cancel` 取消、多会话隔离、`session/resume`、`session/list` 为何固定返回 100 条且不含新建会话（`~/.dsh/sessions` 下共 360 个会话目录，上限或过滤规则待确认）。
3. **T03 剩余**：`turn.failed` 失败退出、重试/幂等、显式取消；若需兼容独立版 `0.167.0-alpha.3.2`，需另做参数探测与降级。
4. **T01 剩余**：ChatGPT 桌面 UI 的 MCP 设置可见性与桌面对话触发。
5. **T05 / T06 剩余**：SQLite 状态机、调度中心与端到端闭环，均待产品定型并授权后进入阶段 2。

## 五、复核记录（2026-12-23 19:28–19:35）

- 3 个验证 JSON、4 个 `work/` 原始输出与回归结果均可被 `JSON.parse` 解析。
- `mock-lifecycle-test.mjs` 复跑 **6/6**；`adapter-envelope/run-offline-regression.mjs` 复跑 **10/10**（`evidenceType: mock+readonly-receipt`）。
- 用修改后的探针再做一次零模型请求 `session-only` 实跑：`ok: true`、退出码 `0`、3384 ms，4 步全 `true`，无非法 JSONL。
- 解压 DeepSeek Harness 会话日志核对固定提示输出文本，确认 `AGENT_ADAPTER_LAB_ACP_T02_OK`（见二、T02-c）。
- 报告中 9 项关键数字（6511 / 3538 / 5067 / 5707 / 124 / 3 条 update / `end_turn` / 无残留 / `0.180.0-alpha.5`）与对应 JSON 逐项比对一致。
- 进程核对：`codex.exe` 仅剩 2 个运行前已存在的 ChatGPT 桌面进程（PID 13396、42244）；无 `--profile acp` 的 Harness CLI 残留；`dsh-cua-windows.exe` 为桌面版常驻组件（启动于 09:46），非本次测试产生。
- `WORKBUDDY_ACCESS_TOKEN` 等 4 个变量仍未设置，T04 未发任何请求。
