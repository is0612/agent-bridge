# PRD v0.1（草案）：agent-bridge 跨软件 AI 协作工作台

状态：草案，待项目所有者评审 · 日期：2026-12-24 · 来源：口头三问回答整理 + `docs/lab/` 实验结论

## 1. 一句话

把 ChatGPT 桌面当「AI 主管」，把任务直接派给本机能控制电脑的 AI 软件执行、自动收回结果交主管初审，人只做最终拍板——消灭「ChatGPT 写任务书 → 手工复制到本机 AI → 做完再复制回 ChatGPT」的来回搬运。

## 2. 背景与问题

项目所有者当前的工作流：

1. 在 ChatGPT（免费桌面版）里聊出要做的事，拿到一份**任务书**；
2. 手动复制任务书 → 粘贴到本机的 AI 软件（如 DeepSeek Harness、Codex CLI 等，具备**完全访问 / 完全权限**，能直接控制电脑）；
3. 本地 AI 执行完，再把结果复制回 ChatGPT，让 ChatGPT 审阅；
4. 不满意再回到第 1 步。

问题：**全靠人工复制粘贴搬运**，任务一多就乱；任务状态、执行过程、结果与证据散落在多个软件和聊天记录里，没有统一的任务记录与验收轨迹；ChatGPT 自己只能做轻量操作（如 Git），重活必须靠本机 AI，而两边不通。

现有「多模型工作台」多为单平台内换 API key 调不同模型，满足不了这个场景——这里要的是**跨软件**（不同桌面 AI 软件各自的能力与登录态），而不是换模型。

## 2.1 相邻产品：CC Switch 不是同一条赛道（可互补）

查了 CC Switch（ccswitch.io / ccswitch.ai，MIT 开源的 Tauri 桌面应用）的文档（v4.x）：

- **它做什么**：给 10+ 个 AI 编程工具（Claude Code、Claude Desktop、Codex、Gemini CLI、OpenCode、OpenClaw、Hermes、Pi，新版文档也把 DeepSeek Harness、WorkBuddy 等列为「共存」管理对象）做**供应商/模型配置管理**——一键切换 API 供应商（key、端点、模型）、本地路由与协议转换、故障转移/熔断、聚合多家模型到一个 `/model` 列表、MCP/Prompts/Skills 同步、会话浏览、Token 用量统计、备份云同步。
- **它不是什么**：不拆任务书、不替你把一条任务派给另一个软件、不跟踪任务状态/证据、不做主管初审或人拍板。它改变的是「**同一个 CLI 连哪家模型/供应商**」；用户仍然只在一个工具里聊天。
- **和我们的区别**：我们是**任务层**——从 ChatGPT 桌面（主管）把任务派给本机执行软件，管状态机、证据、初审、拍板、返工；CC Switch 是**模型接入/配置层**——替你解决 API 供应商切换与路由。
- **关系：互补，非竞争**。例如要让 Codex 用 GLM，可以靠 CC Switch 切到 GLM 的供应商配置（凭据/模型），工作台则只负责把任务派给 Codex 并验收；工作台也可以借鉴它的「聚合模型列表」思路，做成「可用执行方/模型目录」。
- **结论**：若我们只做「多平台配置切换 / 多模型聚合」会正面撞 CC Switch，没必要也没戏；护城河必须是**任务级闭环与跨软件交接**（AI 主管派单 + 状态/证据 + 初审 + 人拍板），并且别重造 CC Switch 已做好的供应商/密钥基建。

### 2.1.1 能不能「连 CC Switch」/「用 WorkBuddy 积分让 Codex 跑」？

- **官方接口层面：CC Switch 本身不能把 Codex 的账记到 WorkBuddy 积分上**。CC Switch 只把 Codex / Claude Code 的模型请求转给它配置的模型 API 端点（OpenAI Chat/Responses、Anthropic Messages 等，凭 URL + API Key），它不生产 token；WorkBuddy **官方 Open API** 没有对外暴露「OpenAI/Anthropic 兼容、按积分结算」的模型端点（只有本地助理消息、云端任务、ACP、产物、兑换码）。
- **但社区有「WorkBuddy 反向代理」让这件事今天可行**（2026-12-24 看到 CC Switch 截图并调研）：开源项目 `workbuddy2api`（`codebuddy2openai`）、`workbuddy-api-proxy`、`workbuddy2api-panel` 等——读取已登录 WorkBuddy 桌面端的登录态（如 `%LOCALAPPDATA%\CodeBuddyExtension\Data\Public\auth\*.info`）或走 OAuth，把请求转发到腾讯后端，在本地暴露 OpenAI 兼容 `/v1/chat/completions`、`/v1/responses`（Codex）、`/v1/messages`（Claude Code）与 `/v1/models`。截图里的组合：反代监听 `127.0.0.1:7864` → CC Switch 的 Codex 供应商「WorkBuddy反向代理」，API 地址 `http://127.0.0.1:7864/v1`，模型映射 `GLM 5.3 Flash → cn:glm-5.3-flash`、`DeepSeek V4.1 Flash → cn:deepseek-v4.1-flash` → Codex 选这些模型时消耗 WorkBuddy 积分。
- **该反代是非官方逆向，风险自担、不进核心依赖**：依赖桌面端登录态与私有上游接口，客户端更新/风控可能随时失效（账号风险、条款合规未评估）；上游内容审核/上下文会被处理（项目自带 `--desensitize` 脱敏，Codex 请求做投影压缩）；要谨慎对待读取登录态凭据的第三方程序（别用来源不明二进制、别监听 `0.0.0.0`、凭据别入仓库）。标注为「实验/可选通道」，官方 Open API + 令牌路线仍是主路。
- **想「用 WorkBuddy 积分干活」的两条路**：A. 把任务派给 WorkBuddy 当执行方（官方 Open API，积分在 WorkBuddy 内结算；但无项目分组/模型参数，见 §8.1）；B. 让 Codex 等本机 Agent 走社区反代（积分按 WorkBuddy 桌面订阅抵扣、模型可选 GLM/DeepSeek、Codex 的工具与沙箱照用）。工作台只按任务路由到对应执行方/通道，不需要直接控制 CC Switch。
- **工作台能「连」CC Switch 吗**：官方文档没有 CLI / HTTP 管理 API，CC Switch 只有 GUI、本地路由代理（`127.0.0.1:15721`，只面向被接管应用的模型流量）和本地 SQLite（`~/.cc-switch/`）；工作台**不程序化驱动**它。可做的是「共处」：CC Switch 负责把执行器的模型接入配好（如给 Codex 配 GLM 的 Key/路由），工作台负责派单与验收，二者靠执行器自身配置衔接；CC Switch 的「MCP 同步」也可顺带把本工作台的 MCP 配置分发到各 CLI，但不是核心依赖。
- 想做「按任务指定模型」：优先用执行器自身支持的字段（DeepSeek ACP `session/set_config_option` 已实测；Codex `-m`/provider 配置）；WorkBuddy 走 Open API 时没有模型参数，只能写进文本，未验证。

## 3. 目标用户（v0.1）

- 第一版只服务项目所有者本人；
- 画像：同时使用 ChatGPT（主管/规划）与本机 AI 软件（执行/控电脑）的重度用户，愿意让 AI 干活但不想手工搬运。

## 4. 角色

| 角色 | 是谁 | 职责 |
|---|---|---|
| 人（用户） | 项目所有者 | 在聊天框提需求；可指定执行方；**最终拍板通过 / 不通过**；对高风险任务审批 |
| AI 主管 | ChatGPT 桌面会话（经本地 MCP 调工作台） | 理解需求、拆任务/写任务书、**分配执行方**、审阅执行结果（初审）、决定提交拍板或打回返工 |
| 执行 Agent | 本机 AI 软件（如 DeepSeek Harness、Codex CLI；具备控制电脑能力） | 按任务书执行、产出结果与过程证据 |
| 工作台 | 本机常驻服务（agent-bridge） | 记录任务与状态、派单给执行 Agent、回收结果与证据、推进流程、记录审批与验收 |

## 5. 核心流程

正常流：

```
人（聊天框）说需求
  → AI 主管拆单 / 生成任务书，决定派给谁（或按人指定的执行方）
  → 工作台记录任务（状态机）→ 派给执行 Agent
  → 执行 Agent 在本机执行（完全访问），产出结果 + 证据
  → 工作台回收结果 → AI 主管初审
  → 主管认为可交付 → 提交给人拍板
  → 人【通过】→ 完成 / 交付
    人【不通过】→ 附意见打回 → 返工（重新派单或主管改任务书）
```

异常：执行超时 / 失败 / 结果不确定（`UNKNOWN_DELIVERY`）→ 不自动重试，交人或主管确认。

## 6. 形态与界面（v0.1 建议，待定）

- **入口是 AI 主管的聊天框**：人在 ChatGPT 桌面里说需求，也可以直接说「这单给 Codex / 给 DeepSeek」。
- **工作台视图**（任务台，不是聊天框）：
  - 任务列表：编号、任务简述、执行方、状态（排队 / 执行中 / 主管初审 / 待拍板 / 返工 / 完成）、时间；
  - 任务详情：任务书原文、事件流、证据（输入 / 原始输出 / 结果文件）、主管初审意见、人的拍板记录；
  - 待拍板清单：只列「主管已初审通过、等人拍板」的任务。
- 待定：v0.1 是否先不做独立页面（**聊天框 + MCP + 命令行看任务**），还是从第一天就做一个本地网页任务台。

## 7. 用户故事

- **US-1 一句话派单**：作为使用者，我在 ChatGPT 聊天框里描述要做的事，主管 AI 生成任务书并**直接**派给本机 AI 软件，不再手工复制。
- **US-2 指定执行方**：作为使用者，我可以在聊天框里说「这单给 XX 做」，主管按我的指定分配；不说时由主管自己决定。
- **US-3 结果自动回流**：作为使用者，本机 AI 执行完的结果与证据自动回到主管 AI，让它审阅；我不再手动复制结果回去。
- **US-4 主管初审 + 人拍板**：作为使用者，主管 AI 先审一遍结果，我只看它整理好的结论，拍板【通过】或【不通过】；不通过时带回我的意见返工。
- **US-5 看得见过程与证据**：作为使用者，任意任务都能看到派给了哪个软件、跑了多久、改了什么/输出了什么（证据），涉及完全权限的任务必要时由我审批。

## 8. v0.1 范围（建议）

**做**：本机单机；AI 主管 = ChatGPT 桌面（MCP 接入）；1–2 个本机执行 Agent（先接已具备适配基础的 DeepSeek Harness / Codex CLI）；任务状态机 + 结果回流 + 证据落盘 + 主管初审 + 人拍板；任务列表查看。

**不做**：多用户、云同步、多电脑；自动购买 API / 计费；复杂蜂巢式多智能体。

### 8.1 补充：WorkBuddy 也能当执行方（官方 Open API，2026-12-24 查文档；待令牌实测）

之前实验只做了 WorkBuddy 的「只读在线状态」占位（当时任务书只要求只读，且本机无令牌 → `unknown / missing_token`）。查官方 Open API 文档后发现还有可写接口，**WorkBuddy 桌面助理可以作为执行方接入，不需要爬界面**：

| 能力 | 接口 | Scope |
|---|---|---|
| 查 PC 本地助理是否在线 | `GET /openapi/v2/localassistant` | `user.localassistant.readable` |
| **发消息给本地助理，触发其执行任务** | `POST /openapi/v2/localassistant/message`（`{content, msg_type:"text"}`） | `user.localassistant.invokable` |
| **读消息历史 / 增量轮询回复** | `GET /openapi/v2/localassistant/message`（`limit/offset` 或 `message_id` 增量） | `user.localassistant.readable` |
| 回答助理的 AskQuestion / 工具审批 | 同上 POST，`msg_type: "permission_response"` | `user.localassistant.invokable` |

另有一条与本地桌面助理不同的链路：云端任务 `POST/GET /openapi/v2/tasks` + ACP/SSE 通道 + 会话产物（云端沙箱，不控制本机电脑）。

接入前提：在 WorkBuddy 开放平台建应用拿 `client_id` / `client_secret` → OAuth 2.1 用户授权 → 拿带上面 scope 的 token（可用环境变量 `WORKBUDDY_ACCESS_TOKEN` 注入）。

注意：`permission_response` 能让程序替用户回答工具审批——必须只做「转给你审批」，不能自动放行。

**能力边界（仅看文档，未带令牌实测）**：`POST /localassistant/message` 的请求体只列出 `content`（文本）与 `msg_type` 两个字段，**没有**选择项目分组 / 工作空间 / 模型的结构化参数；消息历史也是用户级的单一消息流。也就是说：
- 「去某个项目分组里做」只能写进任务书文本里当自然语言指令，WorkBuddy 是否照做、能否定位到该分组，未验证，不能当硬能力；
- 「用 GLM 模型做」同样只能写进文本；WorkBuddy 客户端通常有自己的模型设置/会话选择，API 是否受文本影响未知。需要**精确指定模型**时，DeepSeek Harness ACP 有会话级 `session/set_config_option`（已实测）更可靠。
- 待拿到 `invokable` 令牌后，用 2 个小实验确认：① 发「在项目 X 下…」看它是否落到 X 与结果是否相关；② 发「本次用 GLM 回答」看回复里/记录里是否有模型信息、是否真的换了模型。
- 工作台的应对：任务书里由主管自动附上项目上下文（路径、项目名、相关文件），把「是否支持指定模型/项目分组」做成执行方的能力声明，不依赖 WorkBuddy 猜。

### 8.2 候选执行方与接入通道（截至 2026-12-24）

> 能改本地文件 ≠ 能被工作台自动派单。桌面 App 的 Agent 能力是**人机界面**里的；工作台要的是**可编程调用**（程序发任务、拿结构化结果、可验收）。

| 候选 | 当前状态 | 接入方式 | 备注 |
|---|---|---|---|
| Codex CLI | 已实测（`codex-cli`） | 命令行 `codex exec --json` | 用 ChatGPT 桌面随包 `codex.exe 0.180.0-alpha.5`；CC Switch 可管其供应商 |
| DeepSeek Harness | 已实测（`deepseek-acp`） | ACP（`dsh.cmd --profile acp`），`session/set_config_option` 可指定模型 | 走 `deepseek-account` 路由 |
| Gemini 桌面 App（Agent 模式） | 已有：可选「文件夹」读写本地文件、任务模式、共享屏幕；Pro 账号（截图为证） | **无**官方本地 Open API / CLI 可让外部程序发起任务 | 只能人用；若要自动化只能 GUI 电脑操作（慢、脆），不作 v0.1 主路 |
| Antigravity CLI（`agy`） | 未装/登录卡在网络（`daily-cloudcode-pa.googleapis.com` EOF，代理不稳） | `agy -p "..."` 非交互；安装 `irm https://antigravity.google/cli/install.ps1 \| iex` | 个人 Google 账号免费方案可用；Google 已把个人 Gemini CLI 迁到 `agy`（旧 `gemini` CLI 仅企业/付费 API） |
| Gemini API key 路线 | 未测 | Gemini API（AI Studio key）+ `gemini-api` CLI 或自写 adapter | 按量付费、最稳，不依赖桌面订阅 |

工作台策略：执行方适配器做成可插拔，每个执行方声明 `supportsHeadless`、`supportsModelSelection`、`supportsComputerControl` 等能力；v0.1 只接可无头调用的（Codex、DeepSeek，Gemini 待 `agy` 或 API key）。

**v0.1 范围决定（2026-12-24）**：**只接 Codex CLI + DeepSeek Harness 两个执行方**；Gemini（桌面 App / `agy` / API key）与 WorkBuddy 均暂缓，不进 v0.1。后续可按同一适配器接口再加。
- Codex：用 ChatGPT 桌面附带的 `codex.exe`（0.180.0-alpha.5），走用户在 CC Switch 配好的供应商/账号；无头 `codex exec --json`，权限用任务级 sandbox/审批策略。
- DeepSeek Harness：`dsh.cmd --profile acp`，模型路由用会话级 `session/set_config_option`（如 `["deepseek-account","deepseek-flash"]`）。
- 两者都已在 lab 真实验证过（`T-MVP-20261223-CODEX-001`、`T-MVP-20261223-DS-001`）。

## 9. 约束与风险

- **完全权限执行器**必须配人工闸门：高风险任务（删除、写工作区、推送 Git、部署、数据库变更等）需明确审批；过程留证据可追溯。
- **凭证安全**：令牌只从环境变量/受信任环境注入，不写入任务库、日志与仓库；不自建服务器上传用户数据。
- **稳定性**：依赖本机 AI 软件的版本与登录态（实验已发现独立版 Codex CLI 与桌面附带版参数不兼容、DeepSeek 默认路由缺 API Key 等问题）；需适配层与降级提示。
- **条款合规**：通过客户端/订阅账号驱动第三方软件是否被其条款允许，尚未评估，需在动手前确认。
- **成本**：每次派单会消耗对应软件的模型额度；完全权限任务出错代价高，需清晰确认。

## 10. 待定问题（Review 时逐条定）

1. 主管 AI 的拆单/路由规则：按任务类型自动选执行方？还是默认由人指定 / 只在人没指定时自动选？
2. 主管初审的「合格」标准：由主管 AI 自己判断，还是先给你一份可编辑的验收清单？
3. 哪些任务算高风险需要人审批（完全访问任务的默认策略）？
4. v0.1 界面：先「聊天框 + MCP + CLI」跑通，还是直接做本地网页任务台？
5. 先接哪个执行 Agent：DeepSeek Harness、Codex CLI，还是 WorkBuddy（后者需先申请 Open API 应用与令牌）？（已定：v0.1 只接 Codex CLI + DeepSeek Harness，WorkBuddy / Gemini 暂缓，见 §8.2）
6. 执行结果的形态：文件？代码 diff？文字报告？截图？需要统一成什么信封？
7. 技术栈（前端/后端/数据库）与仓库结构；是否复用 `docs/lab/` 原型的思路重写。（已定：Go 后端 + React/TS/Vite 前端 + SQLite + Tauri 壳后加，见 §12）

## 11. 术语

| 术语 | 含义 |
|---|---|
| AI 主管 | ChatGPT 桌面会话，负责拆任务、派单、初审 |
| 执行 Agent / 执行方 | 本机能控制电脑的 AI 软件 |
| 任务书 | 主管生成、交给执行 Agent 的输入（目标、要求、验收标准） |
| 拍板 | 人对主管初审结论做最终通过 / 不通过 |
| 返工 | 不通过后带意见重新执行 |
| 证据 | 任务输入、原始输出、结果、事件流、校验和等可追溯记录 |

## 12. 技术栈与多端路线（2026-12-24 决定）

| 层 | 选型 | 说明 |
|---|---|---|
| 后端 | **Go** + 纯 Go SQLite（`modernc.org/sqlite`，免 C 编译） | 单二进制、内存小、毫秒启动，适合本机常驻 daemon；不做 Java / Node 后端 |
| 本地 API | HTTP + WebSocket，绑定 `127.0.0.1` + 启动 token（将来配对手机需显式授权） | 业务逻辑全在 Go 后端；**壳只做容器/管道** |
| MCP 入口 | 同一 Go 二进制的 `mcp` 子命令（stdio） | 供 ChatGPT 桌面（主管）调用；与 UI 共用同一任务库 |
| 前端 | **React + TypeScript + Vite**（**不用 Vue3**） | 响应式任务台；先浏览器访问 |
| 桌面壳（后加） | Tauri 2（Rust 壳）+ Go sidecar | Rust 只管窗口/托盘/打包/sidecar 生命周期；本机当前缺 Rust、MSVC Build Tools，且 C 盘只剩约 5 GB，装之前要清空间或装 D 盘 |
| 鸿蒙版（以后） | ArkTS + ArkUI 原生壳（或 Web 组件）走同一 HTTP API | 定位是**拍板端/任务台**（看任务、审批、通过/不通过、通知），**不做执行方**（鸿蒙没有 Codex CLI / DeepSeek Harness，国际 AI 无鸿蒙版） |
| 鸿蒙无 App 过渡 | 手机浏览器打开 PC 上的响应式网页（同 Wi-Fi） | 不开发鸿蒙 App 也能先“手机拍板” |
| 鸿蒙智能体（可选） | 小艺开放平台 Agent/Skill（端 A2A / MCP，API 24+ 的 `AgentExtensionAbility`） | 后续探索：在“小艺”里看任务/审批 |

**硬约束**

- 不把业务逻辑写进 Tauri/Rust 或鸿蒙壳；新端只做 API 客户端。
- **Tauri 不能直接做鸿蒙版**（无 HarmonyOS target）；鸿蒙端是独立壳。
- v0.1 开工顺序：Go 后端 headless（SQLite 状态机 + `codex-cli` / `deepseek-acp` 适配器 + MCP + CLI）→ 浏览器 React 任务台 → Tauri 壳 → 鸿蒙端。
