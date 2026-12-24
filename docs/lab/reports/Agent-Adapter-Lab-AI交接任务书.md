# Agent Adapter Lab 交接任务书

## 给接手 AI

继续「跨软件多 AI 协作平台」的 Agent Adapter Lab。阶段二本机验证已结束，阶段三已完成 Codex CLI、DeepSeek Harness ACP、ChatGPT 随包 Codex Host 三个最小适配器。**下一项建议从 WorkBuddy 的官方只读状态适配器开始。** 先阅读下列交付文件，沿用现有实测结果，避免重复发起模型请求。

本机独立工作目录为：

```text
C:\Users\54628\Documents\Codex\2026-12-23\agent-adapter-lab-ai-1-deepseek
```

用户交付物在 `outputs/`，中间文件在 `work/`。如果只能看到上传的附件，就依据附件开展离线实现或测试，并将本机实测状态保留为待验证。

## 已完成与证据

| 对象 | 已完成的本机验证 | 尚未验证 |
|---|---|---|
| Codex CLI | 通过 STDIN 非交互调用，逐行解析 JSONL。真实固定文本验证返回 `AGENT_ADAPTER_LAB_PHASE3_CODEX_OK`、4 条有效事件，CLI 与适配器退出码均为 `0`。本地模拟验证了非零退出、异常 JSONL 和超时清理。 | 真实任务的取消、重试和失败行为。 |
| DeepSeek Harness ACP | 随包 `dsh.cmd` 可启动 STDIO ACP。阶段三真实验证只发了一次 `initialize`，返回协议版本 `1`，Harness 与适配器退出码均为 `0`。本地模拟覆盖了握手与退出超时。 | 会话创建、任务提交、响应流和持久化。 |
| ChatGPT Windows 桌面版 | **验证范围仅限桌面安装包附带的 Codex Host。** 隔离配置启动本地 STDIO MCP Server，协商 `2025-06-18`，发现并调用 `fixed_text` 一次。收到 `AGENT_ADAPTER_LAB_MCP_STDIO_OK` 后先写记录，再关闭 Host，退出码 `0`。临时配置已移除。 | 桌面界面的配置可见性、账号模式与从桌面对话发起工具调用。 |
| WorkBuddy | 本机桌面进程在运行。官方本地助理端点的一次无凭证 GET 返回 HTTP `401`，错误为 `invalid_token`，没有 `data.online`。阶段三适配器尚未实现。 | 当前会话缺少可用的 OAuth 2.1 Bearer 访问令牌，须包含 **`user.localassistant.readable`**。PC 助理平台在线状态未知，账号是否已向其他应用授予该权限也未知。 |

### 已交付文件

- [第二阶段本机验证报告](Agent-Adapter-Lab-第二阶段本机验证报告.md)
- [Codex CLI 适配器](codex-cli-adapter/codex-adapter.mjs)
- [DeepSeek ACP 适配器](deepseek-acp-adapter/acp-adapter.mjs)
- [Codex Host 适配器](codex-host-mcp-adapter/Invoke-CodexHostMcp.ps1) 与 [本地 MCP 测试 Server](codex-host-mcp-adapter/fixed-text-server.cjs)
- [Codex Host 实测记录](codex-host-mcp-adapter/verification.jsonl)

## 建议继续的任务

实现 **WorkBuddy 官方本地助理只读状态最小适配器**。沿用前面原型的独立目录做法，只封装 `GET https://www.workbuddy.cn/openapi/v2/localassistant`、超时、HTTP 状态和 `data.online` 判定。接口需要 `user.localassistant.readable`。 [WorkBuddy Open API 文档](https://open.workbuddy.cn/docs/openapi)

1. 先用本地模拟覆盖在线、离线、缺少凭证、HTTP `401`、HTTP `403`、超时及响应缺少 `data.online`。明确区分「离线」和「未知」。
2. 当前环境若已有经用户授权的有效凭证，只做一次官方在线状态 GET。缺少凭证或权限时，仍可交付离线验证过的原型，并记录缺口和线上待验证项。
3. 交付适配器文件、调用方式和验证结果。已有三个原型的真实测试结果可直接引用。必要的回归检查优先使用本地模拟。

## 延续的边界

- 保持在独立项目目录内。不要访问或修改忆灵空间仓库，不修改现有软件或账号配置，不推送 Git。
- 本项只查 WorkBuddy 在线状态。不要发送消息、创建任务、发起模型请求，或启动新的 OAuth 授权流程。
- 凭证仅通过受信任的运行环境注入。不要把令牌贴进聊天、任务书、代码或日志，也不要从桌面客户端的私有存储提取凭证。
- 交付时区分本机实测、模拟测试、官方文档和待验证项。若只有远端环境，保留本机测试待验证。
