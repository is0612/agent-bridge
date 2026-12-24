# Agent Adapter Lab 可行性结论（v1）

日期：2026-12-23
范围：独立实验目录 `C:\Users\54628\Documents\Codex\2026-12-23\agent-adapter-lab-ai-1-deepseek`（阶段 1 Agent Adapter Lab + 经授权的最小原型阶段 2 MVP-A/B/C）
状态：**实验收口。`mvp-core/` 标注为验证性参考实现并冻结，不作为产品代码继续迭代。**

## 一句话结论

**技术可行性成立，但产品尚未定义。** 已在本机实测证明：外部程序可以稳定驱动 DeepSeek Harness（ACP）与 Codex CLI 并取回结果；ChatGPT 桌面 / Codex 会话可以经本地 MCP 调用我们自己的工具；一个带幂等、状态机、审批与证据落盘的最小任务闭环可以跑通。下一步的瓶颈是「产品要做啥」，不是技术。

## 一、已验证（本机实测）

| 验收项 | 对象 | 实测结论 | 证据 |
|---|---|---|---|
| T01 | ChatGPT 随包 Codex Host（`26.1218.5643.0`） | 隔离 `CODEX_HOME` 下完成 STDIO MCP 握手（`2025-06-18`）并调用 `fixed_text` 一次，退出码 0；**本轮新增**：随包 Host 能以真实配置拉起 `mvp-core` MCP Server 并发现工具；**桌面会话（model `gpt-6.2-sol`）于 22:04:54 成功调用 `platform_get_status`** | `codex-host-mcp-adapter/verification.jsonl`、`mvp-core/verification/codex-host-isolated-receipt.jsonl`、`mvp-core/verification/desktop-session-platform-get-status.json` |
| T02 | DeepSeek Harness ACP | 定位随包 `dsh.cmd`；`initialize → session/new → session/list → session/close` 两次通过；`session/prompt` 一次通过（选 `deepseek-account` 路由后 3 条流式 `session/update`、`stopReason: end_turn`、`session/close` 成功、退出码 0，6511 ms）；会话日志核对回复文本为 `AGENT_ADAPTER_LAB_ACP_T02_OK` | `deepseek-acp-adapter/verification-t02-session-only.json`、`verification-t02-fixed-prompt.json` |
| T03 | Codex CLI | 固定文本返回、4 条 JSONL、退出码 0；5 s 截止超时的真实任务：适配器退出码 `124`、杀进程树、无残留进程。需用随 ChatGPT 桌面版附带的 `0.180.0-alpha.5`（独立版 `0.167.0-alpha.3.2` 不识别适配器参数） | `codex-cli-adapter/verification-t03-timeout.json` |
| T04 | WorkBuddy | 只读状态适配器交付，离线 10/10；本机无 `WORKBUDDY_ACCESS_TOKEN`，返回 `unknown / missing_token`（未发请求）；此前无凭证 GET 返回 `401 invalid_token` | `workbuddy-status-adapter/` |
| T05 | 统一信封与任务闭环 | 信封 `1.0.0` + 离线回归 10/10；`mvp-core` 实现 SQLite 六表、15 状态状态机、三条铁律、L2/L3 审批、MCP 入口；真实任务 3 条全部 `COMPLETED`：`DS-001`（7507 ms）、`CODEX-001`（14240 ms）、`MCP-001`（7195 ms，经 MCP）；已完成任务重复派单 308 ms 复用、不再调适配器 | `adapter-envelope/`、`mvp-core/data/`、`Agent-Adapter-Lab-阶段2-MVP最小闭环实施记录.md`、`Agent-Adapter-Lab-阶段2-MVP-B-MCP入口实施记录.md` |
| T06 | 异常恢复 | 离线覆盖超时（124）、非零退出、非法 JSONL、协议版本不匹配、鉴权/HTTP 错误；真实超时清理；`task_id` 幂等与派单幂等；`UNKNOWN_DELIVERY` 禁止自动重试、需人工定性；只读模式下写工具被 `read_only_mode` 拒绝 | `mvp-core/test-offline.mjs`、`mvp-core/test-mcp-offline.mjs`、`Agent-Adapter-Lab-方案C只读接入记录.md` |

离线测试（全部零模型请求、零外网请求）：`mvp-core` 14/14、MCP 16/16、ACP mock 7/7、信封回归 10/10、WorkBuddy mock 10/10。

真实模型请求计数：阶段 2 实验室内 3 次（固定令牌最小提示）+ 桌面会话 1 次（项目所有者发起）；阶段 1 另有若干固定令牌请求（见既有报告）。

## 二、未验证 / 已知缺口

1. **WorkBuddy**：缺含 `user.localassistant.readable` 的 OAuth 2.1 令牌，线上 `data.online` 未知；官方接口只支持只读状态，**发消息/派任务并提取回复未验证**（属阶段 3 议题）。
2. **T02**：`session/cancel` 取消、多会话隔离、`session/resume` 未测；`session/list` 固定返回 100 条而本机有 360 个会话目录，规则未确认。
3. **T03**：失败回合（`turn.failed`）、重试、显式取消未测；独立版 Codex CLI `0.167` 参数不兼容未处理。
4. **桌面端**：仅验证了只读模式（4 个 L0 工具）；全工具模式（`task_create`/`task_dispatch`）未在桌面会话开启；`task_list`/`task_get`/`project_get_memory` 未由模型实际调用。
5. **T06**：真实断线恢复未验证。
6. **多电脑 / 并发 / 多用户**：未涉及（阶段 5 议题）。

## 三、风险与前提（产品化前必须正视）

- **软件条款与账号政策未评估**：通过随包 CLI / 桌面账号驱动 DeepSeek Harness、Codex 的自动化方式是否被各软件条款允许，本次未做合规评估。
- **额度与成本**：`task_dispatch` 会真实发起 DeepSeek/Codex 模型请求并消耗账号额度；桌面全工具模式下任何能调用 MCP 的会话都可触发。
- **提示注入**：任务列表、事件、结果文本可被桌面会话读取，任务提示词内容来自外部时需防注入。
- **工程债（原型痕迹）**：本机绝对路径写死、`node:sqlite` 实验 API、单机单用户、无 UI/打包/安装器/更新机制、无 Git 仓库。
- **宿主版本敏感**：依赖 ChatGPT 桌面附带的 `codex.exe` 版本与 `config.toml` 结构，升级可能破坏兼容。

## 四、尚未确定的产品问题（这才是下一步）

1. **目标用户**：只给自己用，还是给别人用？
2. **核心场景**：一句话概括「谁在什么界面说什么话，系统做什么，什么算完成」。
3. **形态**：是否需要独立 UI？已实测的形态是「ChatGPT/Codex 桌面即前端 + 本地 MCP + SQLite 后端」——若成立，v0.1 不需要独立前端，也就暂时不必选前端框架。
4. **边界**：哪些任务允许自动派单，哪些必须人工审批；哪些软件先接。
5. **成功标准**：v0.1 要证明什么、做到什么程度算成。

## 五、建议

- **现在不写产品代码、不建 Git 仓库、不选前端/后端语言**。技术可行性已验证，继续写只会产生需要维护的原型资产。
- **下一步先做产品定义**：写 3–5 个用户故事 + 一页 PRD（目标用户、核心场景、完成标准、边界），再决定是否启动 v0.1。
- **若启动 v0.1**：建议先做无独立 UI 的 headless 形态（桌面即前端 + 本地 MCP + SQLite）；后端倾向 Node/TypeScript（已有可运行原型，零依赖 SQLite，不必重写）；届时再新建正式仓库，并把 `mvp-core` 的思路清理后迁移（去硬编码路径、换稳定 SQLite 驱动、补测试与文档）。

## 六、资产与证据索引

| 位置 | 内容 |
|---|---|
| `outputs/Agent-Adapter-Lab-T01-T06验收回写报告-v2.md` | 阶段 1 验收对账 |
| `outputs/Agent-Adapter-Lab-阶段2-MVP最小闭环实施记录.md`、`Agent-Adapter-Lab-阶段2-MVP-B-MCP入口实施记录.md` | 阶段 2 MVP-A/B/C 实施记录 |
| `outputs/Agent-Adapter-Lab-CodexHost隔离验证记录.md`、`Agent-Adapter-Lab-方案C只读接入记录.md` | Codex Host 隔离验证与只读接入（含桌面会话实测） |
| `outputs/mvp-core/`（已冻结，见 `STATUS.md`） | 验证性参考实现：状态机、存储、调度、MCP Server、离线测试、真实任务库与证据 |
| `outputs/{deepseek-acp-adapter,codex-cli-adapter,workbuddy-status-adapter,codex-host-mcp-adapter,adapter-envelope}/` | 阶段 1 适配器与统一信封 |

## 七、对真实环境的改动与回滚

唯一改动：`C:\Users\54628\.codex\config.toml` 末尾追加 6 行只读 MCP 配置（`[mcp_servers.agent-adapter-lab]`，`args` 含 `--read-only`），备份 `config.toml.bak-20261223-213502`。
建议：**暂时保留**（只读、无模型请求、无写库，可随时演示；不想要时删掉这 6 行即可恢复原状）。
