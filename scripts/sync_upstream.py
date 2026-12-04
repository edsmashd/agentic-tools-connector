#!/usr/bin/env python3
"""Sync bundled skills inside Agentic Tools Connector from upstream repositories.

Pure stdlib Python. Clones upstream repos (or reads local directories passed via
--etm-dir / --cs-dir), refreshes skills/external-tools-manager and
skills/consolidate-skillz without nested .git/.claude-plugin/.github/__pycache__,
and updates UPSTREAM_VERSIONS.json.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
import tempfile
from pathlib import Path


DEFAULT_ETM_REPO = "https://github.com/edsmashd/external-tools-manager.git"
DEFAULT_CS_REPO = "https://github.com/edsmashd/consolidate-skillz.git"


def _git_sha(repo_dir: Path) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo_dir), "rev-parse", "--short", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.stdout.strip() or "unknown"


def _copy_clean_tree(src: Path, dst: Path, items: list[str]) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True, exist_ok=True)
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".git", ".pytest_cache")
    for rel in items:
        s = src / rel
        if not s.exists():
            continue
        d = dst / rel
        if s.is_dir():
            shutil.copytree(s, d, ignore=ignore)
        else:
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(s, d)


def sync_all(
    plugin_root: Path,
    *,
    etm_dir: Path | None = None,
    cs_dir: Path | None = None,
    etm_repo: str = DEFAULT_ETM_REPO,
    cs_repo: str = DEFAULT_CS_REPO,
) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)

        if etm_dir is None:
            etm_src = tmp_path / "etm"
            subprocess.run(["git", "clone", "--depth", "1", etm_repo, str(etm_src)], check=True)
        else:
            etm_src = etm_dir.resolve()

        if cs_dir is None:
            cs_src = tmp_path / "cs"
            subprocess.run(["git", "clone", "--depth", "1", cs_repo, str(cs_src)], check=True)
        else:
            cs_src = cs_dir.resolve()

        etm_sha = _git_sha(etm_src) if (etm_src / ".git").exists() else "local"
        cs_sha = _git_sha(cs_src) if (cs_src / ".git").exists() else "local"

        _copy_clean_tree(
            etm_src,
            plugin_root / "skills" / "external-tools-manager",
            ["SKILL.md", "scripts", "references", "tests"],
        )
        _copy_clean_tree(
            cs_src,
            plugin_root / "skills" / "consolidate-skillz",
            ["SKILL.md", "CREDITS.md", "modules", "references", "scripts", "tests"],
        )

        meta = {
            "synced_at": dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z"),
            "upstream": {
                "external-tools-manager": {"repo": etm_repo.removesuffix(".git"), "commit": etm_sha},
                "consolidate-skillz": {"repo": cs_repo.removesuffix(".git"), "commit": cs_sha},
            },
        }
        (plugin_root / "UPSTREAM_VERSIONS.json").write_text(
            json.dumps(meta, indent=2) + "\n",
            encoding="utf-8",
        )
        return meta


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync bundled skills from upstream repos")
    parser.add_argument("--etm-dir", default=None, help="Local path to external-tools-manager repo")
    parser.add_argument("--cs-dir", default=None, help="Local path to consolidate-skillz repo")
    args = parser.parse_args()

    plugin_root = Path(__file__).resolve().parent.parent
    meta = sync_all(
        plugin_root,
        etm_dir=Path(args.etm_dir) if args.etm_dir else None,
        cs_dir=Path(args.cs_dir) if args.cs_dir else None,
    )
    print(json.dumps(meta, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
