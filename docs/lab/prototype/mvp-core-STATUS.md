# STATUS: FROZEN — validation reference implementation

- **Status**: FROZEN as of 2026-12-23 22:10 (+08).
- **What this is**: a validation reference implementation ("spike") proving the technical chain of the cross-software multi-AI collaboration platform:
  SQLite task state machine + unified envelope dispatch + DeepSeek ACP / Codex CLI executors + local STDIO MCP server (read-only and full modes).
- **What this is NOT**: product code. Product form, UI, tech stack and Git repository are undecided; do not iterate this directory until a product decision is made.
- **Evidence**: see `outputs/Agent-Adapter-Lab-可行性结论-v1.md` and `verification/`.
- **Prototype traces to clean before any product work**: hardcoded machine paths, `node:sqlite` experimental API, single-machine/single-user, no UI/packaging/installer, fixed-token test prompts, data under `data/`.
- **External footprint**: one reversible block `[mcp_servers.agent-adapter-lab]` (args include `--read-only`) at the end of `~/.codex/config.toml`; remove those 6 lines to revert.
