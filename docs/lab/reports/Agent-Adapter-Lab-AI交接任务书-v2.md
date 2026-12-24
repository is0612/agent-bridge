# Agent Adapter Lab 交接任务书（v2）

## 给接手 AI

继续「跨软件多 AI 协作平台」的 **Agent Adapter Lab（对应总体可行性报告 v0.1 的阶段 1）**。产品方案尚未定型，**当前只做可行性验证，尚未授权进入阶段 2（MVP 正式代码实施），也不要初始化 Git 或修改其他仓库**。

本机独立工作目录：

```text
C:\Users\54628\Documents\Codex\2026-12-23\agent-adapter-lab-ai-1-deepseek
```

交付物均在 `outputs/`，测试中间目录在 `work/`。沿用已有实测与模拟结果，避免重复发起不必要的模型请求。

---

## 已完成与证据对账（T01–T06）

| 验收项 | 对象 | 已完成的验证 | 尚未验证 / 缺口 |
|---|---|---|---|
| **T01** | ChatGPT 随包 Codex Host（`26.1218.5643.0`） | 隔离 `CODEX_HOME` 下启动本地 STDIO MCP Server，协商 `2025-06-18`，发现并调用 `fixed_text` 一次，收到 `AGENT_ADAPTER_LAB_MCP_STDIO_OK` 后先写记录再关闭，退出码 `0`（`codex-host-mcp-adapter/verification.jsonl`，`passed: true`）。 | ChatGPT 桌面 UI 的 MCP 设置可见性、当前账号模式配置加载、从桌面对话界面触发工具调用。 |
| **T02** | DeepSeek Harness ACP | 阶段三实测仅发一次 `initialize` 返回协议版本 `1`，退出码 `0`。本轮已交付 `acp-lifecycle-probe.mjs`（支持 `session-only` 与 `fixed-prompt`）及离线模拟 `mock-lifecycle-test.mjs`（**4/4 通过**）。 | **待本机定位 `dsh.cmd` 完整路径并实测**：裸传 `"dsh.cmd"` 时 `cmd.exe` 在 56 ms 内返回退出码 `1`（2 行 stderr）。尚未实测真实 `session/new`、`session/list`、`session/prompt`、`session/close` 及多会话隔离。 |
| **T03** | Codex CLI | `codex exec --json` 只读实测返回 `AGENT_ADAPTER_LAB_PHASE3_CODEX_OK`、4 条有效事件，退出码 `0`。统一离线回归已覆盖成功、非零退出、异常 JSONL、超时清理。 | 真实任务取消、重试与失败退出行为。 |
| **T04** | WorkBuddy | 已交付官方只读状态最小适配器 `GET https://www.workbuddy.cn/openapi/v2/localassistant`（需 `user.localassistant.readable`）。离线模拟 **10/10 通过**（覆盖在线、离线、缺凭证、`401`、`403`、超时、缺/非布尔 `data.online`、非法 JSON、`500` 及令牌不泄露）。本机检查 4 个常见环境变量均为未设置，直接运行 CLI 返回 `unknown / missing_token`（退出码 `1`，未发网络请求）。此前阶段二无凭证 GET 返回 HTTP `401`（`invalid_token`）。 | 缺少含 `user.localassistant.readable` 的有效 OAuth 2.1 Bearer 令牌，线上 `data.online` 未知；且尚未验证**外部发送任务并完整提取回复**。 |
| **T05** | 统一结果信封与任务闭环 | 已交付 `adapter-envelope/envelope.mjs`（`schemaVersion: "1.0.0"`）与一键离线回归 `run-offline-regression.mjs`（Node.js `v26.13.1` 下 **10/10 通过**，零模型请求、零外网请求）。 | 尚无正式 SQLite 状态机、MCP 调度中心与 `GPT → 工作台 → Agent → GPT 验收` 端到端闭环（待产品定型并授权后实施）。 |
| **T06** | 异常恢复 | 离线回归已覆盖超时（`124`）、非零退出、非法 JSONL、协议版本不匹配、缺凭证、鉴权/HTTP 错误、缺失 `data.online`。 | 真实断线恢复、唯一 `task_id` 幂等防重复派单、`UNKNOWN_DELIVERY` 人工确认机制。 |

---

## 现有关键交付文件（`outputs/`）

- `Agent-Adapter-Lab-第二阶段本机验证报告.md`
- `Agent-Adapter-Lab-第三阶段汇总报告.md`
- `Agent-Adapter-Lab-阶段2-MVP实施授权方案.md`（仅作后续授权参考，**当前未授权实施**）
- `codex-cli-adapter/codex-adapter.mjs`
- `deepseek-acp-adapter/acp-adapter.mjs`
- `deepseek-acp-adapter/acp-lifecycle-probe.mjs` + `mock-lifecycle-test.mjs`（已修复裸命令 `dsh.cmd` 被 `resolve()` 拼成工作目录路径的 bug）
- `codex-host-mcp-adapter/Invoke-CodexHostMcp.ps1` + `fixed-text-server.cjs` + `verification.jsonl`
- `workbuddy-status-adapter/workbuddy-status-adapter.mjs` + `mock-test.mjs` + `README.md`
- `adapter-envelope/envelope.mjs` + `run-offline-regression.mjs` + `README.md`

---

## 建议接手 AI 立即执行的测试任务

1. **优先完成 T02（DeepSeek Harness ACP 真实生命周期测试）**：
   - 先在本机找到 `dsh.cmd` 的完整路径（不要假设它在 `PATH` 中）。
   - 用零模型请求模式先跑一次：
     ```powershell
     node .\outputs\deepseek-acp-adapter\acp-lifecycle-probe.mjs --dsh-path "<dsh.cmd 完整路径>"
     ```
   - 如 `session-only` 通过，再按需经用户确认后跑一次 `--mode fixed-prompt`，确认流式 `session/update`、最终返回及 `session/close`。
   - 记录实际 `steps`、`protocolVersion`、`exitCode` 与耗时。
2. **如本机能调用 `codex`，补测 T03**：
   - 在只读、临时会话模式下验证一次真实取消或超时退出码与子进程清理。
3. **T04 WorkBuddy（条件执行）**：
   - 仅当用户在受信任环境提供了含 `user.localassistant.readable` 的 `WORKBUDDY_ACCESS_TOKEN` 时，运行一次：
     ```powershell
     node .\outputs\workbuddy-status-adapter\workbuddy-status-adapter.mjs
     ```
   - 无令牌时保持 `unknown`，不要反复发起无凭证请求。
4. **回写结果**：
   - 更新 `T01–T06` 实测结论，严格区分：**本机实测 / 离线模拟 / 官方文档 / 待验证**。

---

## 延续的硬性边界

- 保持在独立目录 `C:\Users\54628\Documents\Codex\2026-12-23\agent-adapter-lab-ai-1-deepseek` 内，不要访问或修改忆灵空间仓库。
- **不要开始阶段 2 MVP 正式代码实施**（如 SQLite 工作台、Electron 界面），产品方案尚未定型。
- 不要修改现有软件或账号配置，不要初始化或推送 Git。
- 凭证仅通过受信任运行环境注入，不要把令牌写入聊天、代码、任务书或日志，也不要从桌面客户端私有存储提取凭证。
