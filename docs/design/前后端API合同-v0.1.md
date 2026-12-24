# 前后端 API 合同 v0.1

2026-12-24 · 【未验】设计样例 · [总体架构](总体架构设计-v0.1.md) · [权限](权限与安全设计-v0.1.md) · [状态机](任务状态机与调度合同-v0.1.md)

## 边界与传输

建议 React 用 HTTP JSON 发命令与读快照，使用带 Authorization 的 fetch 流解析 SSE。单向状态通知不需维持双向 RPC。WebSocket 待高频交互出现再评估，仍需补发、鉴权与背压。Tauri IPC 仅交付启动握手、原生文件选择和所有者确认，业务规则只在 Go。纯 IPC 会使 GPT 桥和无界面测试另建入口。

Go 绑定 `127.0.0.1` 随机端口，校验精确 Host、允许的壳 Origin、短时受众令牌、项目和角色。禁止通配 CORS、凭据 Cookie、查询串令牌和远程页面。非浏览器桥使用独立配对身份，缺 Origin 不授予 UI 权限。端口与临时凭据经私有通道交给壳，前端只在内存持有低权会话。令牌失效关闭事件流并重新握手。WebView2 的 CSP、混合内容、允许来源与回环请求需 Windows 实测，失败时改由窄 IPC 转发固定操作，不开放任意 URL 或命令。

`/v1` 为传输主版本。UTF-8、snake_case、UTC RFC3339，ID 为不透明字符串，长序号用十进制字符串。服务端生成 `X-Request-ID`，校验或生成 `X-Trace-ID`，贯通桥、尝试和审计。所有 POST 必带 `Idempotency-Key`，修改已有聚合需 `If-Match` 强版本标签。先鉴权，再查相同主体与操作的回执，最后比较版本。相同键和相同目标、规范内容、前置版本返回原响应，异内容 409，缺版本 428，版本陈旧 412。网络失败仅可原键查询或重提同一命令，禁止 UI 直接重发执行信封。

## 资源面

以下 `P` 代表 `/v1/projects/{project_id}`，`T` 代表 `P/tasks/{task_id}`。花括号为路径变量，竖线列出独立操作。列表默认 30，最大 100。每个未明确开放的写动作默认拒绝。

|方法与路径|调用方与关键字段|成功结果|
|---|---|---|
|GET /v1/projects，POST /v1/projects|所有者，目录选择句柄、名称|项目列表或 201 项目|
|GET P，POST P/pause，POST P/resume|项目成员读，所有者控制|项目版本、调度锁及原因|
|GET P/agents，POST P/agents，POST P/agents/{id}/check，POST P/agents/{id}/disable|所有者绑定或禁用，账号引用、构建|能力快照、时间、健康或 202 检测中|
|GET P/budgets，POST P/budgets|所有者设置周期、单位、上限|已用、未知、预留、可用|
|POST P/tasks，GET P/tasks，GET T|GPT 建单，授权成员按状态、Agent 查询|201 任务，列表或详情含 ETag|
|POST T/enqueue，POST T/rework|主管或有效代理，修订依据、输入引用|202 排队或待审批，无直接发送保证|
|POST T/cancel，POST T/reconcile|所有者或授权主管，原因、对账证据引用|202 取消请求或只读核对，不接受强制成功参数|
|GET T/cancel-cases，POST T/cancel-cases/{id}/decision|仅所有者，attempt_id、case_version、evidence_hash、verdict、reason、原生确认票据|按[取消裁定](任务状态机与调度合同-v0.1.md)返回案件与任务新版本，不提供验收选项|
|GET T/attempts，GET T/events，GET T/artifacts|项目范围只读，可过滤 attempt_id|有序历史、证据清单|
|GET P/review-inbox，POST T/review-start|授权审核主体，after、wait_ms ≤ 20000，尝试与摘要|只读等候返回未处理包或空列表，另行开始审核|
|POST T/reviews，POST T/acceptance|审核者逐项意见或 GPT 汇总，验收仅 GPT|201 Review 和任务新版本，分歧时仍为 REVIEWING|
|GET P/approvals，POST P/approvals/{id}/decision|所有者，决定、范围摘要、原生确认票据|审批记录，禁止 MCP 代理操作|
|GET P/memory，POST P/memory，POST P/decisions|授权主体提候选，所有者确认生效版本|来源、修订、有效期|
|GET P/handoffs，POST P/handoffs|所有者委托或 GPT 认证交回，计划与期限|授权代次与交接记录|
|POST P/inputs，GET P/artifacts/{id}/content|授权上传与下载|201 输入引用或二进制响应|
|GET P/events，GET P/events/stream|项目观察者，after|补拉事件或 SSE|

GPT `task_submit` 依次调用建单与入队，用稳定派生子键，中断后按原键补齐。`task_get` 读详情，`review_wait` 拉取收件箱，`review_submit` 用独立子键启动审核并提交意见，`acceptance_submit` 单独验收。未处理收件箱按状态查询，不能仅按新事件过滤，防止取到包后断线永久漏审。UI 不提供修改 state 的通用接口。

### P1-01、P1-03 · v0.1 修订 1

【设计】审核上下文由受信连接绑定，review-start 和后续提交按[四层验证](总体架构设计-v0.1.md)复查，客户端传入的模型名、角色和线程号不授予身份。曾发生在途取消竞态时，验收需显式携带 `decision_event` 并校验与最新清单、裁定后新审核的关系。OPEN 时返回 409 `CANCEL_RACE_OPEN`。取消在 VERIFYING 时仅所有者可登记竞态。裁定请求沿用幂等键及任务 If-Match，案件版本或证据过期返回 412，非法裁定返回 409，无权返回 403。只读核对、执行管道和 MCP 均无裁定权。

## 示例

示例省略真实凭据，短 ID 和摘要仅用于说明。建单成功持久化 DRAFT。清单编号在一次任务内稳定。

```http
POST /v1/projects/p1/tasks HTTP/1.1
Authorization: Bearer <ui-or-bridge-session>
Idempotency-Key: plan1-item7-create
X-Trace-ID: r7
Content-Type: application/json

{"business_key":"plan1/7","plan_id":"d1","goal":"检查字段","input_refs":["i1"],"scope":"readonly","criteria":[{"id":"c1","text":"标注行号"}],"priority":2,"deadline":"2026-12-25T10:00:00Z","pin_agent_id":"ds1"}
```

```http
HTTP/1.1 201 Created
ETag: "1"
X-Request-ID: req1
Content-Type: application/json

{"data":{"id":"t7","state":"DRAFT","version":1,"event_seq":"1"},"trace_id":"r7"}
```

已取得 REVIEWING 版本 8 后，独立 GPT 提交逐项意见并汇总。若另有必审意见未到，服务端保留审核状态。验收必须使用新的请求键与版本。

```http
POST /v1/projects/p1/tasks/t7/reviews HTTP/1.1
Authorization: Bearer <review-session>
Idempotency-Key: t7-a2-review
If-Match: "8"
Content-Type: application/json

{"attempt_id":"a2","manifest_hash":"m2","kind":"INDEPENDENT","findings":[{"criterion":"c1","verdict":"PASS","evidence":["f8"],"reason":"第 8 行与输入一致"}],"verdict":"PASS","consolidate":true}
```

```json
{"data":{"review_id":"rv2","state":"PENDING_ACCEPTANCE","version":9},"trace_id":"r8"}
```

`POST T/acceptance` 使用 `If-Match: "9"`，请求体 `{"attempt_id":"a2","manifest_hash":"m2","review_ids":["rv2"],"verdict":"PASS","reason":"清单逐项满足"}`，成功返回 `201` 和 `{"data":{"state":"ACCEPTED","version":10},"trace_id":"r9"}`。拒绝需理由并进入 REWORK。旧版本示例为 HTTP 412。

```json
{"error":{"code":"STALE_VERSION","message":"任务已变化，请刷新后核对","retryable":false,"details":{"current_version":10}},"request_id":"req8","trace_id":"r9"}
```

400 格式、401 身份、403 权限、404 不可见、409 非法转换或键冲突、410 游标过期、413 超限、422 条件缺失、429 限流、503 存储忙。错误不得含原始供应商响应、路径或密钥。重试提示只对当前 HTTP 操作有效。

## 游标、实时与附件

- `GET P/tasks?state=RUNNING&limit=30&cursor=...` 按 `(created_ms,id)` 逆序键集分页，游标绑定项目、筛选、实例代次及末键。响应含 `data.items,next_cursor,snapshot_offset`，无下一页时游标为 null。状态筛选是实时视图，变化后刷新受影响页。首屏和事件高水位取自同一读事务。
- SSE 从 `after=snapshot_offset` 之后按持久 offset 递增读取，示例为 `id: 105`、`event: task.changed`、`data: {"task_id":"t7","seq":"12","version":9,"state":"PENDING_ACCEPTANCE"}`，各占一行，空行结束。按最后已应用 offset 续读，重复丢弃。项目间 offset 可跳号，仅单任务 seq 缺口触发补拉。推送只作唤醒，持久日志持续补查，慢消费者断开重连，410 重建快照。非任务资源变更后重新查询，首版可定时刷新。
- 输入用 multipart 单文件流，建议首版 UTF-8 纯文本 ≤ 5 MiB，JSON 命令 ≤ 256 KiB。校验内容、长度和摘要，隔离暂存后返回 `input_id,bytes,digest`。重提按文件摘要比对。下载按对象重新鉴权，返回长度、摘要与安全附件名，禁止任意路径或远程 URL。取消上传回收暂存，缺件锁定交付，UI 校验失败不预览。

合同测试覆盖断流补读、重提与不同载荷、两窗口竞争、越权跨项目、超限附件、过期确认票据和事件先于响应到达。状态取服务端最高有效版本，禁止乐观显示验收成功。
