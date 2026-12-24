# agent-adapter-lab 实验归档

这里是 2026-12-23 的 `Agent Adapter Lab` 实验（阶段 1 可行性验证 + 阶段 2 最小原型）的文档与证据副本，供 `agent-bridge` 在做产品定义与重写时查阅。

- 原型 `mvp-core` 已**冻结**（验证性参考实现，不是产品代码），其代码**没有**复制进本仓库；如需查看，在原实验目录 `C:\Users\54628\Documents\Codex\2026-12-23\agent-adapter-lab-ai-1-deepseek\outputs\`。
- 所有报告按原文件名保留，路径引用仍沿用实验目录的表述（`outputs/...`）。
- 唯一动过真实环境的地方：`~/.codex/config.toml` 末尾 6 行只读 MCP 配置（`--read-only`），删掉即回滚。

## 报告（`reports/`）

| 文件 | 一句话 |
|---|---|
| `Agent-Adapter-Lab-可行性结论-v1.md` | **先看这份**：可行性结论、已验证 T01–T06、缺口、风险、5 个待定产品问题 |
| `Agent-Adapter-Lab-T01-T06验收回写报告-v2.md` | 阶段 1 验收对账（T01–T06 实测 / 模拟 / 文档 / 待验证） |
| `Agent-Adapter-Lab-第二阶段本机验证报告.md` | 阶段 2 本机验证原始报告 |
| `Agent-Adapter-Lab-第三阶段汇总报告.md` | 阶段 3 四个最小适配器总览 |
| `Agent-Adapter-Lab-阶段2-MVP实施授权方案.md` | 阶段 2 实方案（表结构、状态机护栏、MCP 工具面） |
| `Agent-Adapter-Lab-阶段2-MVP最小闭环实施记录.md` | MVP-A/B/C 实施与离线测试、真实任务 |
| `Agent-Adapter-Lab-阶段2-MVP-B-MCP入口实施记录.md` | 本地 STDIO MCP Server（8 工具） |
| `Agent-Adapter-Lab-CodexHost隔离验证记录.md` | 隔离 CODEX_HOME 验证随包 Codex Host 拉起 MCP Server |
| `Agent-Adapter-Lab-方案C只读接入记录.md` | 真实 Codex 配置只读接入、桌面会话调用成功 |
| `Agent-Adapter-Lab-AI交接任务书*.md` | 历次交接说明（过程文档） |

## 原型说明（`prototype/`）

- `mvp-core-README.md`、`mvp-core-STATUS.md`：冻结的 `mvp-core` 验证性参考实现说明（状态机、6 表、三条铁律、MCP、测试结果、冻结声明）。

## 证据（`evidence/`）

| 路径 | 对应 |
|---|---|
| `mvp-core/verification/desktop-session-platform-get-status.json` | 22:04:54 桌面会话调用 `platform_get_status` 成功（含日志佐证） |
| `mvp-core/verification/codex-host-isolated-receipt.jsonl` | 隔离 Host 发现 8 工具并成功调用（全工具模式） |
| `mvp-core/verification/codex-host-isolated-readonly-receipt.jsonl` | 隔离 Host 只读模式 4 工具、写工具被拒 |
| `mvp-core/verification/codex-mcp-list-copied-config.json` | 真实配置副本 + 追加块被 `codex mcp list` 正常解析 |
| `deepseek-acp-adapter/verification-t02-*.json` | T02 ACP 生命周期与固定提示实测 |
| `codex-cli-adapter/verification-t03-timeout.json` | T03 真实超时（退出码 124）与进程清理 |
| `codex-host-mcp-adapter/verification.jsonl` | T01 随包 Codex Host STDIO MCP 实测回执 |
