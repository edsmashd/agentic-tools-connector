"""Integration tests for the Agentic Tools Connector dual-harness plugin bundle."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent


class AgenticToolsConnectorBundleTests(unittest.TestCase):
    def test_manifests_and_bundled_skills_valid(self) -> None:
        # 1. Antigravity plugin.json allowed fields only
        ag_plugin = json.loads((PLUGIN_ROOT / "plugin.json").read_text(encoding="utf-8"))
        allowed_fields = {
            "name", "displayName", "version", "description", "author",
            "homepage", "repository", "suggestedPrompts", "logo", "disabled",
        }
        self.assertTrue(set(ag_plugin.keys()).issubset(allowed_fields))
        self.assertEqual(ag_plugin["name"], "agentic-tools-connector")
        self.assertEqual(len(ag_plugin["suggestedPrompts"]), 3)

        # 2. Antigravity hooks.json
        ag_hooks = json.loads((PLUGIN_ROOT / "hooks.json").read_text(encoding="utf-8"))
        self.assertIn("agentic-tools-connector", ag_hooks)
        ss_list = ag_hooks["agentic-tools-connector"]["SessionStart"]
        self.assertEqual(len(ss_list), 1)
        self.assertEqual(ss_list[0]["type"], "command")

        # 3. Claude Code .claude-plugin manifests
        cl_plugin = json.loads((PLUGIN_ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        cl_mkt = json.loads((PLUGIN_ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(cl_plugin["name"], "agentic-tools-connector")
        self.assertEqual(cl_mkt["plugins"][0]["name"], "agentic-tools-connector")

        # 4. Claude Code hooks/hooks.json
        cl_hooks = json.loads((PLUGIN_ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        cl_cmd = cl_hooks["hooks"]["SessionStart"][0]["hooks"][0]["command"]
        self.assertIn("${CLAUDE_PLUGIN_ROOT}", cl_cmd)

        # 5. Bundled skills exist and have valid frontmatter + no nested .claude-plugin/.git
        for sname in ("external-tools-manager", "consolidate-skillz"):
            sdir = PLUGIN_ROOT / "skills" / sname
            self.assertTrue((sdir / "SKILL.md").is_file(), f"Missing {sname}/SKILL.md")
            self.assertFalse((sdir / ".git").exists(), f"Nested .git in {sname}")
            self.assertFalse((sdir / ".claude-plugin").exists(), f"Nested .claude-plugin in {sname}")

        # 6. Always-on Skill Disclosure rule exists and stays lean (< 1500 bytes)
        rule_path = PLUGIN_ROOT / "rules" / "AGENTS.md"
        self.assertTrue(rule_path.is_file(), "Missing rules/AGENTS.md")
        rule_text = rule_path.read_text(encoding="utf-8")
        self.assertLessEqual(len(rule_text.encode("utf-8")), 1500)
        self.assertIn("Skill Check", rule_text)
        self.assertIn("Avoided", rule_text)

    def test_dual_harness_session_start_hooks_execute_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            home = tmp_path / "ext_home"
            ws = tmp_path / "workspace"
            ws_skill = ws / ".agents" / "skills" / "demo-local-skill"
            ws_skill.mkdir(parents=True, exist_ok=True)
            (ws_skill / "SKILL.md").write_text(
                "---\nname: demo-local-skill\ndescription: Demo workspace skill.\n---\n# Demo\n",
                encoding="utf-8",
            )

            env = dict(os.environ)
            env["EXTERNAL_TOOLS_HOME"] = str(home)
            env["CLAUDE_PLUGIN_ROOT"] = str(PLUGIN_ROOT)

            tools_ctl = PLUGIN_ROOT / "skills" / "external-tools-manager" / "scripts" / "tools_ctl.py"
            boot = subprocess.run(
                [sys.executable, str(tools_ctl), "init"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=env,
                check=False,
            )
            self.assertEqual(boot.returncode, 0, boot.stderr)

            # Execute Antigravity root hooks.json command from PLUGIN_ROOT
            ag_hooks = json.loads((PLUGIN_ROOT / "hooks.json").read_text(encoding="utf-8"))
            ag_cmd = ag_hooks["agentic-tools-connector"]["SessionStart"][0]["command"]
            ag_proc = subprocess.run(
                ag_cmd,
                shell=True,
                cwd=str(PLUGIN_ROOT),
                input=json.dumps(
                    {
                        "hookEventName": "SessionStart",
                        "conversationId": "bundle-test",
                        "workspacePaths": [str(ws)],
                    }
                ),
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=env,
                check=False,
            )
            self.assertEqual(ag_proc.returncode, 0, ag_proc.stderr)
            ag_out = json.loads(ag_proc.stdout)
            ag_msg = ag_out["injectSteps"][0]["systemMessage"]["systemMessage"]
            self.assertIn("Unified Capability & Skill Session Map", ag_msg)
            self.assertIn("demo-local-skill", ag_msg)

            # Execute Claude Code hooks/hooks.json command substituting ${CLAUDE_PLUGIN_ROOT}
            cl_hooks = json.loads((PLUGIN_ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8"))
            cl_cmd = cl_hooks["hooks"]["SessionStart"][0]["hooks"][0]["command"]
            cl_cmd_resolved = cl_cmd.replace("${CLAUDE_PLUGIN_ROOT}", str(PLUGIN_ROOT))
            cl_proc = subprocess.run(
                cl_cmd_resolved,
                shell=True,
                cwd=str(PLUGIN_ROOT),
                input=json.dumps(
                    {
                        "hook_event_name": "SessionStart",
                        "session_id": "claude-bundle-test",
                        "cwd": str(ws),
                    }
                ),
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=env,
                check=False,
            )
            self.assertEqual(cl_proc.returncode, 0, cl_proc.stderr)
            cl_out = json.loads(cl_proc.stdout)
            cl_msg = cl_out["hookSpecificOutput"]["additionalContext"]
            self.assertIn("Unified Capability & Skill Session Map", cl_msg)
            self.assertIn("demo-local-skill", cl_msg)


if __name__ == "__main__":
    unittest.main()
