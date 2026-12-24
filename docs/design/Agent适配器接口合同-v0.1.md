# Agent 适配器接口合同 v0.1

2026-12-24 · 【未验】设计，实测边界见下表 · [架构](总体架构设计-v0.1.md) · [安全](权限与安全设计-v0.1.md) · [调度](任务状态机与调度合同-v0.1.md)

## 注册与选择

适配器是版本化协议转换器，Agent 是项目内绑定的执行或审核身份，Session 是具体通信上下文。Go 注册中心按 kind、build、合同主版本解析受信启动清单。新增实现只交付隔离进程、清单、协议映射、固定样本和合同测试，在装配处登记。调度器只消费标准能力与事件。禁止读取中央库、自己排队或修改任务。未注册实现、主版本不兼容、重复键拒绝启动。

有效能力取静态清单、运行协商、针对该构建和账号的实测、当前安全策略四者交集。未知视为不满足硬条件。升级、换账号、策略变化、健康过期使缓存失效。只读状态探针不能入执行池。以下为模拟声明，不能用作 DSH 验证记录。

```json
{
  "contract":"1.0", "kind":"fixture", "build":"test-1", "protocol":"fixture/1",
  "roles":["executor"], "headless":true, "inputs":["text"], "outputs":["text"],
  "session":"ephemeral", "resume":false, "progress":"final_only", "cancel":"none",
  "lookup":false, "remote_dedupe":false, "correlation":"exclusive_process",
  "model_select":false, "workspace_select":false, "tool_gate":true,
  "isolation":"verified_readonly", "max_parallel":1, "max_input_bytes":16384
}
```

先过滤角色、健康、显式指定、输入大小、输出格式、关联可靠性、隔离、模型与工作区硬要求，再依 [PRD R04](../prd/PRD-v0.2.md) 排序。可选进度缺失显示“等待终值”，禁止伪造百分比。无恢复能力只允许在原进程取回结果；无取消能力且必须可中止的任务不匹配。无可靠关联、无独立隔离或缺强制工具控制时拒绝自动执行。不能因成本低而放松约束。

## 调用面

跨进程合同示例采用 UTF-8 JSON 消息，独立请求 ID、trace_id、绝对截止时间和上下文取消信号。方法名为内部约定，不要求上游提供同名接口。宿主负责超时和并发，一个会话同时最多一个未结尝试。

|方法|请求 → 返回|副作用与失败语义|
|---|---|---|
|Initialize|合同版本范围、配置引用 → 协商版本、实例 ID|每实例一次，重复同参返回原协商结果，不下发用户任务|
|HealthCheck|实例 ID、期限 → 健康、登录需求、检测时间|只读、不触发模型消费，未知不冒充健康|
|GetCapabilities|实例、账号别名 → 能力、证据来源、有效期|只读，运行时声明不能提升策略|
|CreateSession|任务、主体、隔离句柄、创建键 → 会话引用|禁止附带真实提示。只支持一次性调用时建本地逻辑句柄。上游创建不确定时核对或隔离|
|ResumeSession|原会话、尝试、游标 → 关联通道或 UNSUPPORTED|只附着，不重复提示。错主体、错任务立即拒绝|
|SendTask|下述信封 → 已接收、明确未发、终值或未知|每次尝试至多调用一次。写入管道成功不能推导远端接收|
|ReceiveEvents|尝试、游标 → 有序事件流、续读位点|可重复读取，进度可合并，终值和权限请求不可静默丢弃。无流时包装单个终值|
|CollectResult|执行引用、游标 → pending、终值、无从判断|只读，优先使用已收终值。不可通过再问一次模型补结果|
|CancelTask|尝试、取消键 → requested、stopped、unsupported、unknown|相同请求在桥内合并。仅确认停止并核清影响才允许取消终态|
|CloseSession|会话、原因 → closed 或残留报告|重复关闭安全。不可把关闭当取消确认，残留隔离|

## 执行与结果样例

ID、摘要均缩写。执行凭据由专属通道提供，信封不携带令牌、数据库路径或任意命令。

```json
{"contract":"1.0","trace_id":"r7","project_id":"p1","task_id":"t7","attempt_id":"a2","session_id":"s5","dispatch_key":"k2","plan_id":"d1","input_hash":"h1","input":{"goal":"检查字段","refs":["i1"],"criteria":["标注行号"]},"scope":"readonly","deadline":"2026-12-25T10:00:00Z"}
```

```json
{"task_id":"t7","attempt_id":"a2","dispatch_key":"k2","session_id":"s5","source_key":"s5:9","type":"final","remote_ref":"turn9","outcome":"ended","text":"第 8 行缺少 id","usage":{"unit":"calls","value":1},"objects":[]}
```

事件类型 `ack / started / progress / permission_request / final / failed / disconnected`。受控通道补齐上游未返回的关联字段，只有独占进程或可验证映射才能补。最终文本也要保存为 Artifact。核心核验结束信号、内容、关联、字节长度与摘要后生成清单。最终信封无权声明验收。读流背压超限停止接收新任务，终值缺失转核对。

错误含 `code, phase, delivery, remote_ref?, retry_after_ms?, safe_message`。delivery 为 `not_sent / acknowledged / unknown`，与 `AUTH_REQUIRED / RATE_LIMIT / INVALID_FRAME / VERSION_MISMATCH / TIMEOUT / POLICY_DENIED / UNSUPPORTED` 分开判断。没有可靠证据时按 unknown。可重试的探活不意味着可重试发送。

## 平台证据矩阵

|对象|证据与映射|禁止推断和下一道门|
|---|---|---|
|DSH ACP|【实】[协议 1 固定提示](../lab/evidence/deepseek-acp-adapter/verification-t02-fixed-prompt.json) 有配置、3 条更新、end_turn、关闭。[会话记录](../lab/evidence/deepseek-acp-adapter/verification-t02-session-only.json) 有 resume 声明但列表未找到新会话|【未验】恢复、隔离、取消、真实断线。按版本解析，[ACP 迁移说明](https://agentclientprotocol.com/protocol/v2/migration)【官】v2 的 prompt 应答不能当作完成|
|GPT / ChatGPT|【实】[Codex Desktop 状态调用](../lab/evidence/mvp-core/verification/desktop-session-platform-get-status.json)。【官】[MCP](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports) 定义传输|【未验】目标 ChatGPT 账号持久在线、写工具、自动续询、独立上下文、可信角色绑定。主管桥与执行适配器分权|
|Codex|【实】[CLI 超时记录](../lab/evidence/codex-cli-adapter/verification-t03-timeout.json) 与[实验汇总](../lab/reports/Agent-Adapter-Lab-可行性结论-v1.md) 记录随包版固定调用、清理及版本差异。【官】[Codex MCP](https://developers.openai.com/codex/mcp) 是工具接入|【未验】目标构建 JSONL 失败回合、明确取消及权限隔离。先核版本，工具宿主能力不等同 CLI 执行能力|
|WorkBuddy|【官】[Open API 本地助理](https://open.workbuddy.cn/docs/openapi) 有状态、发消息和按 message_id 增量取历史，分别需 readable、invokable 范围。【实】旧实验无令牌|【未验】本账号权限、并行消息归属、项目与模型选择。增量游标不保证因果关联。审批答复必须转人。云端 tasks 单独评估，不代替本地。客户端不得内嵌应用密钥，若无合规本地授权路径则暂缓|
|Gemini 与 GUI|【未验】桌面交互、官方 API、CLI 分开登记|不把屏幕可见能力当程序接口。仅在条款、隔离和稳定关联成立后再评估 Playwright/CDP、UI Automation、视觉辅助|

接入验收以同一套模拟夹具覆盖仅终值、重复片段、乱序、版本错、限流、失联、取消竞态、权限反向调用、残留进程。通过后才允许单独申请脱敏实机试验。以上不代表本轮运行过任何客户端。
