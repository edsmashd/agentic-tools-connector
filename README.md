# Agentic Tools Connector

**One unified, dual-harness plugin** licensed under the MIT + NO CLAUDE License (MITNC-1.0) that installs once into **Antigravity**, **Claude Code**, **Codex**, or **Cursor** and gives your agents three connected capabilities without prompt bloat or manual setup:

1. **[External Tools Manager](https://github.com/edsmashd/external-tools-manager)** (`skills/external-tools-manager`): Two-Zone machine-local vault (`vault/secrets.env` strictly outside all Git repos), 36+ local PC/Mac software probes (Blender, UE5, FFmpeg, OBS, Ollama, LM Studio, ComfyUI, Docker, `gh`, Pandoc), MCP/directory/sign-in registry, 13 read-only billing adapters, 7-day burn rate & runway tracking, and spend attribution.
2. **Native `SessionStart` Memory Hook** (`hooks.json` + `hooks/hooks.json` + `scripts/session_start_hook.py`): Checks file timestamps in under 20ms, dynamically overlays workspace `.agents/skills/` in memory, enforces a strict pre-injection secret scan, and pins a compact ~3.8 KB `SESSION_MAP.md` into Turn 0 of every new chat.
3. **[Consolidate Skillz](https://github.com/edsmashd/consolidate-skillz)** (`skills/consolidate-skillz`): 7-step compiler, Poteto-style `AGENTS.md` / `CLAUDE.md` repo-context auditor, cross-model tuner (Claude, Gemini, Codex), deterministic linter, and blinded 3-condition ablation harness for refactoring bloated or overlapping skills.

**Zero third-party Python dependencies. Pure Python 3.8+ standard library. Cross-platform (Windows, macOS, Linux). Licensed under the MIT + NO CLAUDE License (MITNC-1.0) — see [LICENSE](./LICENSE).**

---

## Easiest Install: Paste One Prompt to Your Agent

Don't configure anything by hand. Paste the prompt from [INSTALL_PROMPT.md](./INSTALL_PROMPT.md) into Antigravity, Claude Code, Codex, or Cursor:

```text
Install `agentic-tools-connector` from https://github.com/edsmashd/agentic-tools-connector on my machine:
1. Install it as a native plugin for my harness (Antigravity: clone to `~/.gemini/config/plugins/agentic-tools-connector`; Claude Code: `claude plugin marketplace add edsmashd/agentic-tools-connector` && `claude plugin install agentic-tools-connector@agentic-tools-connector-marketplace`).
2. Check for any older duplicate copies of `external-tools-manager`, `consolidate-skillz`, or `external-tools-session-map` and ask me to archive them cleanly so nothing double-fires.
3. Run `python <plugin_path>/skills/external-tools-manager/scripts/tools_ctl.py bootstrap --probe-local-services --format json` and `validate`, then run `scan-skills --save --audit-overlaps` and summarize my `SESSION_MAP.md` and any overlapping skills.
```

---

## One-Line Harness Installs

### Antigravity (Native Global Plugin)
```bash
git clone https://github.com/edsmashd/agentic-tools-connector.git ~/.gemini/config/plugins/agentic-tools-connector
```
Antigravity loads `plugin.json`, root `hooks.json`, and `skills/*/` automatically on the next turn.

### Claude Code (Marketplace Plugin)
```bash
claude plugin marketplace add edsmashd/agentic-tools-connector
claude plugin install agentic-tools-connector@agentic-tools-connector-marketplace
```
Claude Code reads `.claude-plugin/marketplace.json`, `.claude-plugin/plugin.json`, `hooks/hooks.json`, and `skills/*/` automatically.

### Codex / Cursor / Universal Agent Skills
```bash
git clone https://github.com/edsmashd/agentic-tools-connector.git ~/.agentic-tools-connector
ln -s ~/.agentic-tools-connector/skills/external-tools-manager ~/.agents/skills/external-tools-manager
ln -s ~/.agentic-tools-connector/skills/consolidate-skillz ~/.agents/skills/consolidate-skillz
```

---

## Why One Plugin Bundle Instead of One Giant Merged `SKILL.md`

- **Sharp skill triggers:** `external-tools-manager` and `consolidate-skillz` stay separate, focused skills inside `skills/` so neither bloats the other's frontmatter or misfires on unrelated tasks.
- **Native lifecycle hooks included:** `hooks.json` (Antigravity) and `hooks/hooks.json` (Claude Code) ship right inside the plugin, so installing the plugin automatically wires `SESSION_MAP.md` into Turn 0.
- **Closed maintenance loop:**
  1. `external-tools-manager` (`scan-skills --audit-overlaps`) detects overlapping skills or bloated skill stacks and recommends `consolidate-skillz`.
  2. `consolidate-skillz` decompiles, moves enforceable rules into code/CI, proves via blinded ablation, and cleans up superseded files.
  3. On the next chat start, the plugin's `SessionStart` hook detects updated `SKILL.md` timestamps in under 20ms and refreshes `SESSION_MAP.md`.

---

## Repository Layout

```text
agentic-tools-connector/
├── plugin.json                        # Antigravity plugin manifest
├── hooks.json                         # Antigravity SessionStart hook
├── .claude-plugin/
│   ├── plugin.json                    # Claude Code plugin manifest
│   └── marketplace.json               # Claude Code marketplace catalog
├── hooks/
│   └── hooks.json                     # Claude Code SessionStart hook (${CLAUDE_PLUGIN_ROOT})
├── skills/
│   ├── external-tools-manager/        # Runtime tools, vault, billing, directories, accounts, index
│   └── consolidate-skillz/            # Build-time skill & repo compiler + blinded ablation
├── scripts/
│   ├── session_start_hook.py          # Shared cross-harness SessionStart entrypoint
│   └── sync_upstream.py               # Sync vendored skills from upstream repos
├── tests/
│   └── test_plugin_bundle.py          # Manifest, hook execution & schema verification
├── UPSTREAM_VERSIONS.json             # Pinned upstream commit SHAs
├── INSTALL_PROMPT.md                  # Copy-paste agentic setup prompt
└── LICENSE                            # MITNC-1.0
```

---

## Syncing Upstream Skill Updates & Running Tests

Refresh both bundled skills from their upstream MIT repositories:
```bash
python scripts/sync_upstream.py
```

Run all test suites (plugin bundle + `external-tools-manager` + `consolidate-skillz`):
```bash
python -m unittest discover -s tests -v
python -m unittest discover -s skills/external-tools-manager/tests -v
python skills/consolidate-skillz/tests/test_tools.py
```

## License

Licensed under the MIT + NO CLAUDE License (MITNC-1.0) — see [LICENSE](./LICENSE).
