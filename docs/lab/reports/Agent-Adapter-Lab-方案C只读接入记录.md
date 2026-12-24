# 方案 C：mvp-core MCP Server 只读接入真实 Codex 配置记录

日期：2026-12-23 21:31–21:38
决策：项目所有者选择「方案 C：先给 mcp-server 加 `--read-only`（只暴露 L0 查询工具），再改真实 `config.toml`」。
模型请求：0 次。

## 一、代码改动

| 文件 | 改动 |
|---|---|
| `outputs/mvp-core/mcp-server.mjs` | 新增 `--read-only` 开关（或环境变量 `MVP_MCP_READ_ONLY=1`）：`initialize.instructions` 声明只读；`tools/list` 仅返回 4 个 L0 工具（`platform_get_status`、`project_get_memory`、`task_list`、`task_get`）；`task_create`、`task_dispatch`、`task_record_review`、`approval_request` 即使被调用也返回 `isError: true` + `error.code: "read_only_mode"`，不写库、不启动执行器；未知工具仍为 `-32602` |
| `outputs/mvp-core/test-mcp-offline.mjs` | 新增 3 条只读用例：进程内 4 工具面与 4 个写工具全拒（runner 调用 0 次）；只读模式下仍可读已有任务但无法派单；真实子进程 `--read-only` 冒烟。合计 **16/16 通过** |
| `outputs/mvp-core/verify-codex-host.mjs` | 新增 `--read-only` 选项：隔离 Host 验证改为期望 4 工具，并断言 `task_create` 被 `read_only_mode` 拒绝 |

## 二、隔离验证（改真实配置之前先做）

`node outputs/mvp-core/verify-codex-host.mjs --read-only --receipt outputs/mvp-core/verification/codex-host-isolated-readonly-receipt.jsonl`：

- `initialize`：`isolatedHome: true`；
- `mcpServerStatus/list`：发现 `agent-adapter-lab` **4 个工具**（`platform_get_status`、`project_get_memory`、`task_get`、`task_list`），`serverCapabilities: ["tools"]`；
- Host 调用 `platform_get_status`：`isError: false`，WorkBuddy `unknown / missing_token`，两个执行器可用；
- Host 调用 `task_list`：`isError: false`，`count: 0`；
- Host 调用 `task_create`：`isError: true`，`code: read_only_mode`；
- Host 退出码 `0`、`stderr` 0 行、约 1.2 s；临时目录已删除。

## 三、真实配置改动

- 备份：`C:\Users\54628\.codex\config.toml.bak-20261223-213502`（3317 字节，sha256 `f1b492608a0a6a9fc6bdb30091c55f3e97ff06b531337bf652e5834f2225d2b2`，与改动前原文件一致）。
- 改动：在 `config.toml` 末尾追加 6 行（其余内容一行未动）：

```toml
[mcp_servers.agent-adapter-lab]
command = 'C:\Users\54628\.workbuddy\binaries\node\versions\22.23.4-6\node.exe'
args = ['C:\Users\54628\Documents\Codex\2026-12-23\agent-adapter-lab-ai-1-deepseek\outputs\mvp-core\mcp-server.mjs', '--read-only']
startup_timeout_sec = 20
tool_timeout_sec = 30
```

- 改动后 sha256：`21e1fd253948a28ea3aa8018aacf47ac4c9301ab3c3478856695c27208d6e1dc`。
- `codex mcp list --json`（真实配置）：`agent-adapter-lab`（`enabled: true`，`args: [...mcp-server.mjs, "--read-only"]`）与原有 `codex_app`（禁用）、`cua_repl`、`node_repl` 共存，解析正常（`work/codex-mcp-list-real.json`）。
- 用配置里的同一条命令直连真实任务库（`work/readonly-real-config-smoke.mjs`，报文 `work/readonly-real-config-smoke.json`）：4 个工具；`task_list` 返回 **3** 条；`task_get T-MVP-20261223-DS-001` 返回 `COMPLETED`、9 条事件、3 条证据；`task_create` 与 `task_dispatch` 均被 `read_only_mode` 拒绝；之后任务数仍为 3；服务端退出码 `0`，`stderr` 仅 2 行 SQLite 实验 API 告警。

## 五、重启后确认（2026-12-23 22:02，用户重启 ChatGPT 桌面 / Codex 后）

1. **配置未被桌面覆盖**：桌面在 22:02:03 重写了 `config.toml`（只更新了运行时生成的 `SKY_CUA_NATIVE_PIPE_DIRECTORY` 管道名），`[mcp_servers.agent-adapter-lab]` 6 行块原样保留（第 88–92 行）；当前 sha256 `5a69a9d2693d295bef70589c6877f39ac88849b8b7af23edffdda68a48bfa0a0`，大小 3609 字节。
2. **桌面端日志（`~/.codex/logs_2.sqlite`）显示已加载**：
   - 22:02 前后 Codex Desktop（`26.1218.42203`）多次以 `mcpServerStatus/list` 触发 `mcp.request:new{server_name=agent-adapter-lab}`，日志记录了我们的 node 进程启动（PID 36600 / 32296 / 32932）与 stderr 的 SQLite 实验告警；
   - `Service started as client peer_info=...` 显示协议 `2025-06-18`、`server_info: agent-adapter-lab-mvp-core 0.2.0`、`tools` 能力，以及只读说明 `Read-only mode: only L0 read tools ...`；
   - `tool_catalog` 行：`available_server_count=5 unavailable_server_count=0 tool_count=401/402`（5 个服务器全部可用，含本服务）。
3. **真实配置直连 Host 复核**（`work/real-home-host-probe.mjs`，不写配置、不改 `CODEX_HOME`、不发模型请求）：
   - `initialize.codexHome = C:\Users\54628\.codex`；
   - `mcpServerStatus/list` 服务器列表：`agent-adapter-lab`、`codex_app`、`codex_apps`、`cua_repl`、`node_repl`；`agent-adapter-lab` 工具为 4 个只读工具，`capabilities: ["tools"]`；
   - `mcpServer/tool/call platform_get_status` → `isError: false`，WorkBuddy `unknown / missing_token`；
   - `mcpServer/tool/call task_list` → `count: 3`（真实任务库）；
   - `mcpServer/tool/call task_create` → `isError: true`，`code: read_only_mode`；
   - Host 退出码 `0`、`stderr` 0 行、810 ms。摘要：`work/real-home-host-probe.json`。
4. 桌面端按需拉起服务、状态查询结束后进程退出（日志 `serve finished quit_reason=Cancelled`），因此平时看不到常驻的 `mcp-server.mjs` 进程属正常。

## 六、回滚与切换

- **回滚（完全撤销）**：删掉 `config.toml` 末尾的 `[mcp_servers.agent-adapter-lab]` 6 行块即可（桌面已在 22:02 重写过 CUA 管道行，用旧备份 `config.toml.bak-20261223-213502` 整体恢复会把它换回旧管道名，桌面下次启动会自动再改，但没必要）；然后 `codex mcp list` 确认不再出现 `agent-adapter-lab`。
- **以后要放开写入/派单**：把 `args` 里的 `--read-only` 去掉即可（即方案 B 的全工具模式）；其余不变。

## 七、桌面会话实际调用（2026-12-23 22:04:54，项目所有者发起）

- 项目所有者在 ChatGPT 桌面 / Codex 新会话中让模型调用 `platform_get_status`，**调用成功**，返回：
  - 检查时间 `2026-12-23 14:04:54 UTC`（即 22:04:54 +08）；
  - `deepseek-acp`：启动器存在，实际运行需按任务验证；
  - `codex-cli`：可用；
  - `workbuddy-status`：在线状态未知，缺少具 `user.localassistant.readable` 权限的令牌（`missing_token`）。
- 桌面日志佐证（`~/.codex/logs_2.sqlite`）：
  - 22:04:43（id 1250249）`rmcp::service` 记录本服务 `initialize`，带只读说明；
  - 22:04:49–22:04:58（id 1250307–1250389）`model=gpt-6.2-sol` 在会话目录 `agent-adapter-lab-platform-get-status` 中执行两次 `custom_tool_call`/`exec` 并输出最终消息，时间与用户回传的 22:04:54 一致；
  - id 1250360 `tool_catalog`：`available_server_count=1 unavailable_server_count=0 tool_count=4`（该会话仅暴露本服务的 4 个只读工具）。
- 结论：**`GPT（桌面会话）→ 本地工作台（MCP 只读）→ SQLite/状态查询 → 回到 GPT` 只读链路首次在真实桌面会话中走通**；本实验室未发起该次模型请求，服务端全程只读（仅 4 个 L0 工具）。
- 证据：`outputs/mvp-core/verification/desktop-session-platform-get-status.json`。

## 八、还没验证 / 后续

- 桌面会话里调用 `task_list` / `task_get` / `project_get_memory` 尚未由模型实际发起（工具已在列表中，可随时让模型调用一次确认）。
- 桌面端全工具模式（去掉 `--read-only`，方案 B：允许 `task_create` / `task_dispatch`）未开启，需另行确认；开启后模型可经 MCP 触发真实 DeepSeek/Codex 模型请求。
- 风险提示：只读模式下不会通过 MCP 触发任何模型请求或写库，但本机任何能调用该 MCP 的会话都能读取任务列表、任务事件、证据路径与结果文本（含输入提示词）。
