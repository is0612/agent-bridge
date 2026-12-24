# Agent Adapter Lab 第二阶段本机验证报告

## 验证概况

本阶段验证了 Codex CLI 的一次非交互模型请求、DeepSeek Harness 的 ACP 握手，以及 ChatGPT Windows 桌面版附带的 Codex Host 的本地 STDIO MCP 调用。WorkBuddy 官方只读端点可达，但当前验证环境缺少可用授权，未能查询 PC 助理在线状态。

所有测试均在独立调查目录进行。未修改现有配置、访问忆灵空间仓库或执行真实开发任务。

| 软件与验证版本 | 实测结果 | 退出码或状态 |
|---|---|---|
| Codex CLI `0.180.0-alpha.5` | `codex exec --json` 返回指定文本，标准输出为 4 条有效 JSONL 事件 | CLI 退出码 `0` |
| DeepSeek Harness `0.3.0-rc.4` | ACP `initialize` 返回协议版本 `1` 和能力声明 | ACP 进程退出码 `0` |
| ChatGPT Windows `26.1218.5643.0`，仅验证随包 Codex Host | 本地 STDIO MCP 完成启动、握手、工具发现及一次固定文本调用 | 补测 Host 退出码 `0` |
| WorkBuddy 桌面版，上阶段运行版本 `5.13.1` | 官方本地助理端点可达；未授权请求返回 `401`，未返回在线状态 | API `HTTP 401`；未启动 WorkBuddy 进程进行此项测试，应用退出码不适用 |

## 1. Codex CLI

**已实际验证。** 在只读沙箱和临时会话中运行 `codex exec --json`，发送一条固定文本指令。程序耗时 7.95 秒，退出码为 `0`。返回文本与 `AGENT_ADAPTER_LAB_CODEX_OK` 完全一致。标准输出无非 JSON 行，未观察到工具调用事件。标准错误有诊断输出，采集时仅保留诊断类别。

实际 JSONL 事件如下，线程 ID 已省略。

```jsonl
{"type":"thread.started","thread_id":"[omitted]"}
{"type":"turn.started"}
{"type":"item.completed","item":{"id":"item_0","type":"agent_message","text":"AGENT_ADAPTER_LAB_CODEX_OK"}}
{"type":"turn.completed","usage":{"input_tokens":10262,"cached_input_tokens":7552,"cache_write_input_tokens":0,"output_tokens":13,"reasoning_output_tokens":0}}
```

**尚未验证。** 超时、取消、失败退出与重试，以及更长任务的工具事件和实际账单。

## 2. DeepSeek Harness

**已实际验证。** 通过随安装包提供的 `dsh.cmd` 运行 `--profile acp`，仅发送一条 `initialize` 请求。2.61 秒收到响应。关闭标准输入后，进程自行退出，退出码为 `0`。标准输出无额外内容，标准错误为空。

```json
{
  "protocolVersion": 1,
  "agentInfo": {"name": "deepseek-harness-acp", "version": "0.0.1"},
  "agentCapabilities": {
    "mcpCapabilities": {"http": true},
    "promptCapabilities": {
      "image": false,
      "audio": false,
      "embeddedContext": false
    },
    "sessionCapabilities": {"close": {}, "list": {}, "resume": {}}
  }
}
```

**尚未验证。** 会话创建、列出、恢复和关闭的实际行为，以及模型认证、任务提交、响应流、取消和持久化。上表中的安装版本与握手响应中的 ACP 代理版本分别来自不同组件。

## 3. ChatGPT Windows 桌面版随包 Codex Host

**已实际验证。** 直接运行 Windows 桌面安装包附带的 `codex.exe app-server`，使用独立的临时 `CODEX_HOME` 和一个仅依赖 Node.js 内置模块的本地测试 Server。全程未发起模型请求。

| 步骤 | 实测结果 |
|---|---|
| 启动 | Host 确认使用隔离配置目录，并启动了测试 STDIO 子进程。 |
| 握手 | Server 收到 `initialize` 和 `notifications/initialized`，协商版本为 MCP `2025-06-18`。 |
| 工具发现 | Host 发现 `fixed_text`，读取到 Server 声明的 `tools` 能力。 |
| 固定文本调用 | 补测中只发送一次 `fixed_text` 调用。先记录 Host 收到的完整结果，再关闭连接。 |
| 退出 | Host 自行退出，退出码为 `0`。已删除临时配置，无残留测试进程。 |

Host 收到的工具结果如下。

```json
{"content":[{"type":"text","text":"AGENT_ADAPTER_LAB_MCP_STDIO_OK"}],"isError":false}
```

首次试验在 Server 侧观察到调用，采集进程未记录 Host 响应及正常退出码。本表采用补测中按顺序落盘的 Host 响应和退出记录。 [Codex App Server 文档](https://learn.chatgpt.com/docs/app-server)

**尚未验证。** 当前运行的 ChatGPT 桌面界面中的 MCP 设置可见性、现有账号与工作模式下的配置加载，以及从桌面对话触发同一工具的行为。验证范围限于桌面版附带的 Host。

## 4. WorkBuddy

**已实际验证。** 向官方端点 `GET https://www.workbuddy.cn/openapi/v2/localassistant` 发送一次未带凭证的只读请求。返回 `HTTP 401`，Bearer 认证错误为 `invalid_token`，响应没有 `data.online`。本机存在运行中的 WorkBuddy 进程，平台侧 PC 助理在线状态仍未知。

**授权缺口。** 当前验证环境未发现可用的 WorkBuddy Open API 凭证或已连接入口。查询在线状态需要第三方应用完成用户 OAuth 2.1 授权，取得包含 **`user.localassistant.readable`** 权限的有效 Bearer 访问令牌。账号是否已向其他应用授予该权限，本次无法确认。 [WorkBuddy Open API 文档](https://open.workbuddy.cn/docs/openapi)

**尚未验证。** 有效凭证下的授权校验、PC 助理绑定和 `data.online` 状态。未发送消息、创建任务或修改账号配置。
