#!/usr/bin/env python3
# Autor: [CODEX] | Utworzony: 2026-10-26
"""Compare the installed source tree with the real author repository, not port tags."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from build_port import choose_source, git, source_versions

UPSTREAM = "https://github.com/michaleiatrak-star/Lex-Machina.git"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--channel", choices=["stable", "development"])
    parser.add_argument("--checkout", type=Path)
    parser.add_argument("--fail-on-update", action="store_true")
    args = parser.parse_args()
    installed = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
    args.channel = args.channel or installed.get("source_channel", "stable")
    if args.checkout:
        checkout = args.checkout.resolve()
    else:
        # Public sources only; retained temporary checkout is available for review.
        checkout = Path(tempfile.mkdtemp(prefix="lm-upstream-check-")) / "repo"
        subprocess.run(["git", "clone", "--quiet", "--depth", "1", "--branch", "main",
                        UPSTREAM, str(checkout)], check=True)
    source = choose_source(checkout, args.channel)
    available = git(checkout, "rev-parse", f"HEAD:{source.name}")
    installed_tree = installed.get("source_tree_sha")
    versions = source_versions(source)
    result = {
        "mode": "UPSTREAM_CHECK_ONLY", "upstream_repository": UPSTREAM,
        "channel": args.channel, "source_snapshot": source.name,
        "installed_source_commit": installed.get("source_commit", installed.get("upstream_commit")),
        "available_source_commit": git(checkout, "rev-parse", "HEAD"),
        "installed_source_tree_sha": installed_tree, "available_source_tree_sha": available,
        "source_update_available": installed_tree != available,
        "comparison_basis": "selected source directory Git tree; unrelated development commits do not trigger stable updates",
        "source_skill_count": len(versions), "router_version": versions.get("prawny-router-v3"),
        "active_installation_changed": False,
        "live_remote_fetch": args.checkout is None,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 3 if args.fail_on_update and result["source_update_available"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
