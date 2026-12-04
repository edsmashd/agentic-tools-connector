# Agentic Install Task Prompt

Copy and paste this prompt directly into **Antigravity**, **Claude Code**, **Codex**, or **Cursor** to install and bootstrap **Agentic Tools Connector** (`edsmashd/agentic-tools-connector`) in one pass with zero manual terminal homework:

```text
Install and set up the `agentic-tools-connector` plugin from https://github.com/edsmashd/agentic-tools-connector on my machine:

1. Detect my harness and install the single unified plugin once:
   - Antigravity: clone https://github.com/edsmashd/agentic-tools-connector.git into `~/.gemini/config/plugins/agentic-tools-connector`.
   - Claude Code: run `claude plugin marketplace add edsmashd/agentic-tools-connector` and `claude plugin install agentic-tools-connector@agentic-tools-connector-marketplace`.
   - Codex / Cursor / standalone skill runners: clone into a shared local folder and link `skills/external-tools-manager` and `skills/consolidate-skillz` into `~/.agents/skills/` (or `.cursor/skills/`).
2. Clean up duplicate loose copies (only after confirming with me if any exist): check for older standalone copies of `external-tools-manager`, `consolidate-skillz`, or `external-tools-session-map` in my skills/plugins folders so nothing shadows or double-fires, and archive them cleanly instead of deleting them outright.
3. Run the machine bootstrap behind the scenes (note: the plugin already ships the SessionStart hook natively for Antigravity and Claude Code, so only use `--install-hook` if running a standalone harness without native plugin hooks):
   `python "<plugin_path>/skills/external-tools-manager/scripts/tools_ctl.py" bootstrap --probe-local-services --format json`
4. Run `python "<plugin_path>/skills/external-tools-manager/scripts/tools_ctl.py" validate` and confirm `ok: true` with zero errors.
5. Run `python "<plugin_path>/skills/external-tools-manager/scripts/tools_ctl.py" scan-skills --save --audit-overlaps` and summarize:
   - My generated `SESSION_MAP.md` (size in bytes, skill domains, and free local PC/Mac tools discovered)
   - Any unregistered MCP servers or API key env var names spotted (never read or print secret values)
   - Any overlapping skills worth pruning with the bundled `consolidate-skillz` skill
6. Before finishing, ask me if I want to store existing API keys safely in `~/.external-tools-manager/vault/secrets.env` (never inside a Git repo), link billing wallets, or pin custom routing rules.
```
