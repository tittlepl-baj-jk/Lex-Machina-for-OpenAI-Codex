#!/usr/bin/env python3
# Autor: [CODEX] | Utworzony: 2026-10-26
"""Probe real Codex skill discovery in an isolated temporary repository, without inference."""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import queue
import re
import shutil
import subprocess
import tempfile
import threading
import time


def probe(binary: Path, skills: Path, destination: Path) -> dict:
    destination.mkdir(parents=True, exist_ok=False)
    repo = destination / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "--quiet", str(repo)], check=True)
    installed = repo / ".agents" / "skills"
    installed.mkdir(parents=True)
    expected = sorted(p.name for p in skills.iterdir() if (p / "SKILL.md").is_file())
    for name in expected:
        shutil.copytree(skills / name, installed / name,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    # A separate, real Codex configuration home for this child process only.
    child_environment = dict(os.environ)
    isolated_config = destination / "codex-config"
    isolated_config.mkdir()
    child_environment["CODEX_HOME"] = str(isolated_config)
    child_environment["PYTHONDONTWRITEBYTECODE"] = "1"
    process = subprocess.Popen(
        [str(binary), "app-server", "--listen", "stdio://"], cwd=repo,
        env=child_environment, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace",
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    messages: queue.Queue = queue.Queue()
    stderr = []
    def stdout_reader():
        for line in process.stdout:
            try:
                messages.put(json.loads(line))
            except ValueError:
                pass
    def stderr_reader():
        for line in process.stderr:
            stderr.append(line.rstrip())
    threading.Thread(target=stdout_reader, daemon=True).start()
    threading.Thread(target=stderr_reader, daemon=True).start()
    def send(value):
        process.stdin.write(json.dumps(value) + "\n")
        process.stdin.flush()
    def receive(request_id):
        deadline = time.monotonic() + 50
        while time.monotonic() < deadline:
            try:
                value = messages.get(timeout=1)
            except queue.Empty:
                if process.poll() is not None:
                    raise RuntimeError("Codex exited before RPC response")
                continue
            if value.get("id") == request_id:
                if "error" in value:
                    raise RuntimeError(json.dumps(value["error"], ensure_ascii=False))
                return value["result"]
        raise TimeoutError("Codex RPC response exceeded 50 seconds")
    try:
        send({"id": 1, "method": "initialize", "params": {
            "clientInfo": {"name": "lex-machina-discovery-test",
                           "title": "Lex Machina discovery test", "version": "1.0"}}})
        initialize = receive(1)
        send({"method": "initialized", "params": {}})
        send({"id": 2, "method": "skills/list", "params": {
            "cwds": [str(repo)], "forceReload": True}})
        response = receive(2)
        entries = response.get("data", [])
        observed = [s for item in entries for s in item.get("skills", [])
                    if Path(s["path"]).is_relative_to(installed)]
        errors = [e for item in entries for e in item.get("errors", [])
                  if str(installed).casefold() in str(e.get("path", "")).casefold()]
        names = sorted(s["name"].split(":")[-1] for s in observed)
        native_reads = []
        for index, relative in enumerate([
                "prawny-router-v3/SKILL.md", "shared/UNIVERSAL-RUNTIME-ADAPTER.md",
                "przesluchanie-swiadkow-v2-min90/SKILL.md", "shared/CODEX-ADAPTER.md"], 10):
            path = installed / relative
            if not path.is_file():
                continue
            send({"id": index, "method": "fs/readFile", "params": {"path": str(path)}})
            data = base64.b64decode(receive(index)["dataBase64"])
            native_reads.append({"path": str(path), "sha256": hashlib.sha256(data).hexdigest(),
                                 "matches_fixture": data == path.read_bytes(),
                                 "text": data.decode("utf-8-sig")})
        result = {"pass": names == expected and not errors,
                  "codex_binary": str(binary), "initialize": initialize,
                  "expected_count": len(expected), "discovered_count": len(observed),
                  "missing": sorted(set(expected) - set(names)), "errors": errors,
                  "source": str(skills), "isolated_project": str(repo),
                  "inference_performed": False,
                  "ui_metadata_count": sum(s.get("interface") is not None for s in observed),
                  "ui_metadata_pass": all(s.get("interface") is not None for s in observed),
                  "native_file_reads": native_reads,
                  "skills": [{"name": s["name"], "path": s["path"],
                              "enabled": s["enabled"]} for s in observed]}
        return result
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex", type=Path, required=True)
    parser.add_argument("--skills", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--smoke-model", help="Optional explicitly authorized model for an ephemeral, read-only routing test")
    args = parser.parse_args()
    # Retain the isolated fixture for inspection; no recursive deletion.
    destination = Path(tempfile.mkdtemp(prefix="lm-codex-probe-")) / "fixture"
    result = probe(args.codex.resolve(), args.skills.resolve(), destination)
    result["pass"] = result["pass"] and all(r["matches_fixture"] for r in result["native_file_reads"])
    if args.smoke_model:
        prompt = (
            "Wykonaj wyłącznie techniczny test routingu Lex Machina. "
            "Dane scenariusza są fikcyjne: użytkownik chce przygotować pytania do fikcyjnego świadka. "
            "Nie prowadź analizy prawnej ani researchu, nie przytaczaj przepisów, nie twórz pism ani pytań. "
            "Klient odczytał poniższe zasoby natywnym Codex fs/readFile i porównał je bajtowo z instalacją. "
            "Wykonaj routing według dostarczonej reguły [8]. Korzystaj wyłącznie z załączonych treści; "
            "nie wywołuj narzędzi ani powłoki. Zwróć sam JSON: router_version, primary, "
            "client_read_paths i missing_resources. Nie przypisuj sobie odczytu wykonanego przez klienta."
        )
        prompt += "\n\n" + "\n\n".join(f"SOURCE {r['path']}\n{r['text']}" for r in result["native_file_reads"])
        invocation = [str(args.codex.resolve()), "exec", "--ignore-user-config", "--ephemeral",
                      "--sandbox", "read-only", "--model", args.smoke_model,
                      "--json", "--cd", result["isolated_project"], "-"]
        completed = subprocess.run(invocation, capture_output=True, encoding="utf-8",
                                   input=prompt, errors="replace", timeout=240,
                                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        events = []
        for line in completed.stdout.splitlines():
            try:
                events.append(json.loads(line))
            except ValueError:
                pass
        last = [e.get("item", {}).get("text", "") for e in events
                if e.get("type") == "item.completed" and e.get("item", {}).get("type") == "agent_message"]
        result["smoke"] = {"returncode": completed.returncode, "model": args.smoke_model,
                           "answer": last[-1] if last else "",
                           "events": events, "stderr": completed.stderr[-4000:]}
        result["inference_performed"] = True
        answer = json.loads(last[-1].strip().removeprefix("```json").removesuffix("```").strip()) if last else {}
        expected_version = re.search(r'^version:\s*["\']?([0-9.]+)',
            (args.skills / "prawny-router-v3/SKILL.md").read_text(encoding="utf-8-sig"), re.M).group(1)
        result["smoke"]["routing_pass"] = (str(answer.get("router_version")) == expected_version and
            answer.get("primary") == "przesluchanie-swiadkow-v2-min90" and answer.get("missing_resources") == [])
        result["pass"] = result["pass"] and completed.returncode == 0 and result["smoke"]["routing_pass"]
    for native_read in result["native_file_reads"]:
        native_read.pop("text")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k not in {"skills", "initialize", "smoke"}},
                     ensure_ascii=False, indent=2))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
