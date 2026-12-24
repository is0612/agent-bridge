# Codex Host × mvp-core MCP Server 隔离验证记录

日期：2026-12-23 21:22–21:26
决策：项目所有者选择「A. 先隔离验证」——不改真实 `C:\Users\54628\.codex\config.toml`、不改 ChatGPT 桌面版配置，只在临时 `CODEX_HOME` 中验证随包 Codex Host 能否拉起 `mvp-core/mcp-server.mjs`。
模型请求：0 次（全程只调用只读/L1 建任务工具，未派单）。

## 一、改了什么 / 没改什么

- **没改**：真实 `C:\Users\54628\.codex\config.toml`。验证前后 sha256 一致：`f1b492608a0a6a9fc6bdb30091c55f3e97ff06b531337bf652e5834f2225d2b2`。
- **临时目录**：`work/codex-host-mvp-<id>/`（`home/` 为临时 `CODEX_HOME`、`workspace/`、`temp/`、`data/`），验证结束已删除，无残留。
- **新增文件**：`outputs/mvp-core/verify-codex-host.mjs`（可复跑脚本）、`outputs/mvp-core/verification/codex-host-isolated-receipt.jsonl`、`outputs/mvp-core/verification/codex-mcp-list-copied-config.json`。

## 二、步骤 1：真实配置副本 + 追加块，`codex mcp list --json`

把真实 `config.toml` 复制到临时 `CODEX_HOME`，在副本末尾追加：

```toml
[mcp_servers.agent-adapter-lab]
command = 'C:\Users\54628\.workbuddy\binaries\node\versions\22.23.4-6\node.exe'
args = ['C:\Users\54628\Documents\Codex\2026-12-23\agent-adapter-lab-ai-1-deepseek\outputs\mvp-core\mcp-server.mjs']
startup_timeout_sec = 20
tool_timeout_sec = 30
```

结果：`codex mcp list --json` 输出 `agent-adapter-lab`（`enabled: true`，`type: stdio`）与原有 `node_repl`（`enabled: true`），TOML 解析正常，原条目不受影响。证据：`verification/codex-mcp-list-copied-config.json`。

## 三、步骤 2：临时 `CODEX_HOME` 启动随包 Codex Host

`node outputs/mvp-core/verify-codex-host.mjs` 使用最小隔离配置（只含本 MCP Server，不含桌面注入的 `cua_repl`/`node_repl`，避免环境变量缺失造成干扰），以清洗后的环境变量启动 `codex.exe app-server --stdio --strict-config`，按 T01 相同协议驱动：

| 阶段 | 结果 |
|---|---|
| `initialize` | `isolatedHome: true`，`codexHomeMatches: true` |
| `thread/start`（`ephemeral: true`） | 成功，获得临时 thread id |
| `mcpServerStatus/list`（`detail: toolsAndAuthOnly`） | 发现 `agent-adapter-lab`，**8 个工具**：`approval_request`、`platform_get_status`、`project_get_memory`、`task_create`、`task_dispatch`、`task_get`、`task_list`、`task_record_review`；`serverCapabilities: ["tools"]`；耗时 1054 ms |
| `mcpServer/tool/call` → `platform_get_status` | `isError: false`；WorkBuddy `unknown / missing_token`；`deepseek-acp`、`codex-cli` 可用 |
| `mcpServer/tool/call` → `task_list` | `isError: false`，`count: 0` |
| `mcpServer/tool/call` → `task_create`（`HOST-ISOLATED-001`，`codex-cli`，提示词标注 never dispatched） | `isError: false`，`created: true`，`status: QUEUED`（未派单，未触发模型请求） |
| `thread/unsubscribe` | `unsubscribed` |
| Host 退出 | 退出码 `0`，`stderr` 0 行，总耗时约 1.2 s |
| 清理 | 临时目录已删除（首次删除命中 sandbox safe-delete 瞬时错误，重试后成功） |

## 四、结论

- 随包 Codex Host（ChatGPT Windows `26.1218.5643.0` 附带的 `codex.exe 0.180.0-alpha.5`）能识别、拉起并调用 `mvp-core` 的 STDIO MCP Server，工具发现与调用协议（`2025-06-18`）均正常，且不产生模型请求。
- 真实桌面端尚未接入：要让 ChatGPT 桌面 / Codex 会话里直接看到这 8 个工具，仍需向真实 `~/.codex/config.toml` 追加上述块（方案 B），或先给服务加 `--read-only` 再追加（方案 C）。两者都待项目所有者确认。
- 风险提示不变：真实接入后，任何能调用该 MCP 的会话都能执行 `task_create` 与 `task_dispatch`（后者会真实发起 DeepSeek/Codex 模型请求并消耗额度）；L2/L3 仍需人工经 CLI `approve`。
