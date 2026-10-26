#!/usr/bin/env python3
# Autor: [CODEX] | Utworzony: 2026-10-26
"""Capture the complete inherited regression suite and retain its real result."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skills", required=True, type=Path)
    parser.add_argument("--log", required=True, type=Path)
    args = parser.parse_args()
    root = args.skills.resolve()
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
    completed = subprocess.run([sys.executable, "-B", "-X", "utf8",
                               str(root / "audyt-systemu-v4/scripts/run_regression_suite.py"),
                               "--repo-root", str(root)], env=env,
                              capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=900)
    output = completed.stdout + completed.stderr
    args.log.parent.mkdir(parents=True, exist_ok=True)
    args.log.write_bytes(output.encode("utf-8"))
    summary = output.rsplit("PODSUMOWANIE", 1)[-1]
    print(json.dumps({"returncode": completed.returncode, "summary": summary[-9000:],
                      "log": str(args.log.resolve())}, ensure_ascii=False, indent=2))
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
