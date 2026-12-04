#!/usr/bin/env python3
"""Shared cross-harness SessionStart hook entrypoint for Agentic Tools Connector.

Delegates to skills/external-tools-manager/scripts/session_start_hook.py without
module-name collision, supporting Antigravity (plugin root cwd) and Claude Code
(${CLAUDE_PLUGIN_ROOT}) identically.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def main() -> int:
    plugin_root = Path(__file__).resolve().parent.parent
    etm_scripts = plugin_root / "skills" / "external-tools-manager" / "scripts"
    target = etm_scripts / "session_start_hook.py"

    if str(etm_scripts) not in sys.path:
        sys.path.insert(0, str(etm_scripts))

    spec = importlib.util.spec_from_file_location("_etm_session_start_hook", str(target))
    if spec is None or spec.loader is None:
        sys.stdout.write("{}\n")
        return 0
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return int(mod.main())


if __name__ == "__main__":
    raise SystemExit(main())
