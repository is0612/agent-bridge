# 跨软件多 AI 协作平台：阶段 1 实测更新与阶段 2 MVP 实施授权方案

**基线文档**：《总体技术可行性报告 v0.1》  
**当前总体阶段**：阶段 1（Agent Adapter Lab）接近收尾，**待项目所有者授权后进入阶段 2（MVP）**  
**本文件性质**：阶段 1 实测对账 + 阶段 2 最小实施方案与授权清单（未开始 MVP 正式代码实施）

---

## 一、阶段编号对齐（消除双口径混淆）

| 总体报告 v0.1 阶段 | 对应实验室内部进度 | 当前状态 |
|---|---|---|
| 阶段 0：技术预研 | v0.1 可行性报告 | 已完成 |
| **阶段 1：Agent Adapter Lab** | 阶段二本机验证 + 阶段三 4 个最小适配器 + 阶段四统一结果信封 `1.0.0` 与离线回归 | **基本收尾（T01–T04 留有待补测项）** |
| **阶段 2：MVP** | 中央调度中心 + SQLite 状态机 + MCP 入口 + 桌面工作台 | **待授权启动** |
| 阶段 3：跨软件协作 | WorkBuddy 完整控制与其他软件接入 | 未开始 |
| 阶段 4：自动化管理 | 自动派单、审核、修订、验收与额度调度 | 未开始 |
| 阶段 5：多电脑扩展 | 多电脑 Agent Host | 未开始 |

---

## 二、对照 v0.1 验收标准（T01–T06）的最新对账

| 编号 | 验收项 | 当前状态 | 已有证据（实测 / 模拟） | 缺口 / 下一步 |
|---|---|---|---|---|
| **T01** | ChatGPT MCP | 部分验证 | 随包 Codex Host（`26.1218.5643.0`）在隔离 `CODEX_HOME` 完成 STDIO MCP `2025-06-18` 握手并调用 `fixed_text` 一次（`verification.jsonl`，`passed: true`，退出码 `0`） | 桌面界面 MCP 配置可见性、当前账号模式加载、从桌面对话读状态/建任务 |
| **T02** | DeepSeek ACP | 部分验证 | `dsh.cmd --profile acp` 实测 `initialize`（协议版本 `1`，退出码 `0`）；离线模拟覆盖正常握手、版本不匹配、初始化超时 | 会话创建（`session/new`）、恢复、任务提交、事件流、取消、多会话隔离 |
| **T03** | Codex CLI | 基础链路已通 | `codex exec --json` 只读实测返回 4 条有效 JSONL 事件（退出码 `0`）；离线模拟覆盖成功、非零退出、异常 JSONL、超时 | 真实任务取消、重试与失败行为 |
| **T04** | WorkBuddy | 仅离线原型 | `workbuddy-status-adapter` 交付并完成 10/10 离线模拟（严格区分 `online` / `offline` / `unknown`）；阶段二无凭证 GET 返回 HTTP `401`（`invalid_token`） | 缺少含 `user.localassistant.readable` 的 OAuth 2.1 Bearer 令牌；且未验证**发消息并完整提取回复** |
| **T05** | 任务闭环 | 未验证 | 已交付统一结果信封 `outputs/adapter-envelope/envelope.mjs`（`1.0.0`）与一键离线回归（`10/10` 通过） | 尚无 SQLite 状态机、MCP 入口与 `GPT → 工作台 → Agent → GPT 验收` 端到端闭环 |
| **T06** | 异常恢复 | 模拟部分覆盖 | 离线回归覆盖超时（`124`）、非零退出、非法 JSONL、协议版本不匹配、缺凭证、HTTP `401`/`403`/`500`、缺失或非布尔 `data.online` | 真实断线恢复、唯一 `task_id` 幂等防重复派单、`UNKNOWN_DELIVERY` 人工确认 |

---

## 三、阶段 2 MVP 最小实施设计（遵循 A1–A8 原则）

### 3.1 实施顺序（严格按 v0.1 第十一章）

1. **MVP-A（离线内核）**：本地 SQLite 任务库 + 状态机 + 证据落盘 + 审计日志 + 权限检查。
2. **MVP-B（MCP 接口）**：本地 STDIO MCP Server，暴露受控工具供主管（GPT）读写状态、创建任务、查询结果、发起验收与审批。
3. **MVP-C（首个闭环）**：`GPT → 本地工作台 → DeepSeek Harness（ACP）→ 执行结果 → GPT 验收`。
4. **MVP-D（第二执行方）**：接入已验证的 `codex-cli-adapter`（默认只读，工作区写入需任务授权）。
5. **MVP-E（WorkBuddy 状态位接入）**：接入 `workbuddy-status-adapter`（缺令牌时只报告 `unknown`，不阻塞调度；完整消息控制留待阶段 3）。
6. **暂不做**：多电脑分布式、复杂蜂巢、自动购买 API、云端数据库、自动部署、无限制桌面控制。

### 3.2 SQLite 最小表结构（对应 v0.1 第七、八章）

| 表名 | 用途 | 关键字段 |
|---|---|---|
| `projects` | 项目记忆与约束 | `project_id`, `name`, `goal`, `approved_decisions_json`, `constraints_json`, `updated_at` |
| `tasks` | 任务记录与幂等主键 | `task_id`（PK/幂等键）, `project_id`, `created_by`, `assigned_agent`, `permission_level`（`L0`–`L3`）, `status`, `input_ref`, `result_ref`, `review_result`, `created_at`, `updated_at` |
| `task_events` | 状态迁移与执行事件流 | `event_id`, `task_id`, `from_status`, `to_status`, `actor`, `evidence_type`（`live`/`mock`）, `envelope_json`, `created_at` |
| `evidence` | 执行证据索引（正文落本地文件） | `evidence_id`, `task_id`, `kind`（`task`/`report`/`log`/`attachment`）, `file_path`, `sha256`, `created_at` |
| `handoffs` | 主管/代理交接记录 | `handoff_id`, `project_id`, `current_lead`, `acting_delegate`, `summary_json`, `created_at` |
| `approvals` | L2/L3 人工审批审计 | `approval_id`, `task_id`, `level`, `action_summary`, `status`（`pending`/`approved`/`rejected`）, `decided_at` |

### 3.3 状态机护栏（硬规则）

- 主路径：`PREPARING → QUEUED → DISPATCHED → ACCEPTED → RUNNING → VERIFYING → DELIVERED → REVIEWING → COMPLETED`（返工走 `REVIEWING → REWORK → QUEUED`）。
- 异常态：`FAILED`、`TIMEOUT`、`CANCELLED`、`WAITING_APPROVAL`、`UNKNOWN_DELIVERY`。
- **三条铁律**：
  1. `DISPATCHED` 不等于 `ACCEPTED` / `RUNNING`。
  2. `DELIVERED`（执行成功）不等于 `COMPLETED`（验收通过）。
  3. 处于 `UNKNOWN_DELIVERY` 且有副作用的任务，**禁止自动重试**，必须人工确认或幂等核对。

### 3.4 本地 MCP 工具面（对应 v0.1 第四、九章）

| 工具名 | 权限级 | 说明 |
|---|---|---|
| `platform_get_status` | `L0` | 返回各适配器健康/在线状态（明确区分 `online` / `offline` / `unknown`） |
| `project_get_memory` | `L0` | 读取项目目标、约束与已批准决策 |
| `task_list` / `task_get` | `L0` | 查询任务状态、事件流与证据索引 |
| `task_create` | `L1` | 按幂等键创建任务（初始进入 `PREPARING` 或 `QUEUED`） |
| `task_dispatch` | `L1` / `L2` | 派发给指定适配器；涉及工作区写入须先确认 `L2` 授权 |
| `task_record_review` | `L1` | 主管记录验收意见（`COMPLETED` 或 `REWORK`） |
| `approval_request` | `L3` | 对删除、Git 提交/推送、部署、数据库变更发起人工审批，阻塞于 `WAITING_APPROVAL` |

所有 MCP / ACP 服务仅监听本地 STDIO 或本机回环地址，**不暴露到公网**，且禁止在任务记录和日志中写入任何令牌凭据。

---

## 四、项目所有者授权确认清单（请逐项确认）

在开始阶段 2 代码实施前，请确认以下开关：

- [ ] **是否授权进入阶段 2 MVP-A / MVP-B（纯本地 SQLite + 状态机 + STDIO MCP Server，不发起模型请求）？**
- [ ] **是否授权开展 T02 补测**：对 DeepSeek Harness ACP 运行一次真实 `session/new` → 固定文本任务 → `session/close`？
- [ ] **是否授权开展 T03 补测**：对 Codex CLI 运行一次只读模式下的取消/失败退出测试？
- [ ] **WorkBuddy（T04）策略**：暂保持 `unknown` 待令牌到位后再测一次只读 GET，还是近期会提供含 `user.localassistant.readable` 的测试令牌？
- [ ] **MVP-C 正式目录**：继续放在当前独立目录 `C:\Users\54628\Documents\Codex\2026-12-23\agent-adapter-lab-ai-1-deepseek\outputs\` 下新建子目录（如 `mvp-core/`），还是另建新项目目录？
