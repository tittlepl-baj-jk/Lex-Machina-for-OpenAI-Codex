#!/usr/bin/env python3
# Autor: [CODEX] | Utworzony: 2026-10-26
"""Build the Codex edition from a pinned, untouched official checkout."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import yaml

ADAPTER = """# Integracja Lex Machina z Codex
<!-- Autor: [CODEX] | Utworzony: 2026-10-26 -->

Uzupełnienie techniczne oficjalnego UNIVERSAL-RUNTIME-ADAPTER.md. Metodologia,
routing i bramki merytoryczne pozostają takie jak w przypiętej wersji autora.

## Rozwiązywanie zasobów

Katalogiem skilli jest katalog nadrzędny tego `shared`. Dla logicznego
`<skill>/PLIK` odczytaj `<katalog skilli>/<skill>/PLIK`. Historyczne ścieżki
`/mnt/skills/user/` i `/mnt/skills/plugins/` są adresami logicznymi; nie wykonuj
odziedziczonych poleceń bash szukających tych katalogów na Windows.
W Codex preferuj ścieżkę skilla z katalogu dostępnych skilli. Używaj jednej
kopii każdego skilla w sesji. Wersję odczytuj z oryginalnego YAML w SKILL.md.
Nie odczytuj starego CODEX-SOURCE-FRONTMATTER.yaml: ta edycja zachowuje źródłowe
metadane bez przepisywania i nie wymaga hotfixu T38.

`view JUR:<klucz>` rozwiąż według aktywnej jurysdykcji przez jej plik
`JURYSDYKCJA.md`, jak opisuje UNIVERSAL-RUNTIME-ADAPTER.md §1B. Polska:
`prawo-polskie-v2/JURYSDYKCJA.md`; moduły mogą należeć także do
`prawo-polskie-moduly-v1`. Pakiety innych krajów znajdują się pod
`jurysdykcje/<kraj>/`; nie zastępuj brakującego modułu prawem innego kraju.

## Operacje i artefakty

`view` oznacza świeży odczyt pliku; web_search/web_fetch odpowiadają narzędziom
internetowym hosta. show_widget wykorzystuje dostępny widok lub raport tekstowy.
create_file i present_files korzystają z dostępnych narzędzi i klikalnych ścieżek.
Historyczny skill `/mnt/skills/public/docx/SKILL.md` zastępuje dostępny w Codex
skill dokumentów. Brak narzędzia nie zwalnia z walidacji merytorycznej.

## Kreator HTML

Bezpośrednie wywołanie zewnętrznego API AI przez widget jest wyłączone w tej
edycji. Wypełnienie ręczne i analiza przez bieżącą sesję Codex pozostają dostępne.
Nie dodawaj klucza API ani transmisji akt do widgetu. Reguły prywatności autora
oraz jawna decyzja użytkownika dla konkretnej transmisji pozostają obowiązujące.
"""


def canonical(path: Path) -> bytes:
    return path.read_bytes().replace(b"\r\n", b"\n")


def digest(path: Path) -> str:
    return hashlib.sha256(canonical(path)).hexdigest().upper()


def git(checkout: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(checkout), *args], text=True,
                                   encoding="utf-8").strip()


def choose_source(checkout: Path, channel: str) -> Path:
    if channel == "development":
        result = checkout / "Wersja rozwojowa rozpakowana"
    else:
        choices = []
        for path in checkout.glob("Wersja stabilna rozpakowana *"):
            try:
                date = datetime.strptime(path.name.rsplit(" ", 1)[1], "%d.%m.%Y")
            except ValueError:
                continue
            choices.append((date, path))
        if not choices:
            raise ValueError("Official checkout has no recognized stable source directory")
        result = max(choices)[1]
    if not result.is_dir():
        raise ValueError("Selected source directory does not exist")
    return result


def source_versions(source: Path) -> dict:
    result = {}
    for path in sorted(source.iterdir()):
        if not (path / "SKILL.md").is_file():
            continue
        text = (path / "SKILL.md").read_text(encoding="utf-8-sig")
        match = re.search(r'^version:\s*["\']?([0-9.]+)', text, re.M)
        result[path.name] = match.group(1) if match else "BRAK W ZRODLE"
    return result


def build(checkout: Path, output: Path, channel: str, date: str) -> dict:
    if output.exists():
        raise ValueError("Refusing to overwrite an existing candidate")
    if git(checkout, "status", "--porcelain"):
        raise ValueError("Official checkout must be clean before building")
    source = choose_source(checkout, channel)
    versions = source_versions(source)
    if len(versions) != 33 or "prawo-polskie-moduly-v1" not in versions:
        raise ValueError(f"Source shape changed: expected 33 skills including PL modules, found {len(versions)}")
    skills = output / "skills"
    skills.mkdir(parents=True)
    for name in versions:
        shutil.copytree(source / name, skills / name,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    jurisdiction = source / "jurysdykcje"
    if not (jurisdiction / "rwanda" / "prawo-rwandyjskie" / "JURYSDYKCJA.md").is_file():
        raise ValueError("Source jurisdiction package is missing")
    shutil.copytree(jurisdiction, skills / "jurysdykcje",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    changes = []
    for name in versions:
        path = skills / name / "SKILL.md"
        text = path.read_text(encoding="utf-8-sig")
        match = re.match(r"^---\n.*?\n---(?:\n|$)", text, re.S)
        if not match:
            raise ValueError(f"Invalid source frontmatter: {name}")
        # Stable archives omit Claude plugin manifests, but the inherited T38
        # checks them. Generate comparison metadata from the unchanged YAML.
        plugin = skills / name / ".claude-plugin" / "plugin.json"
        if not plugin.exists():
            metadata = yaml.safe_load(text[4:match.end()].rsplit("---", 1)[0])
            plugin.parent.mkdir(exist_ok=True)
            plugin.write_bytes((json.dumps({key: str(metadata[key]) for key in
                                ["name", "version", "description"]}, ensure_ascii=False,
                                indent=2) + "\n").encode("utf-8"))
            changes.append({"path": plugin.relative_to(output).as_posix(),
                            "change": "Plugin comparison metadata generated from original source YAML for T38"})
        link = "CODEX-ADAPTER.md" if name == "shared" else "../shared/CODEX-ADAPTER.md"
        note = ("\n<!-- Codex integration: source frontmatter preserved. -->\n"
                f"> Przed wykonaniem w Codex odczytaj `{link}`.\n\n")
        if name == "prawny-router-v3":
            text, count = re.subn(r"(?m)^(# Router Prawny v3 —[^\n]*)$",
                                  r"\1 <!-- Codex: ../shared/CODEX-ADAPTER.md -->", text, count=1)
            if count != 1:
                raise ValueError("Router heading not found; cannot safely insert Codex adapter reference")
        else:
            text = text[:match.end()] + note + text[match.end():].lstrip("\n")
        path.write_text(text, encoding="utf-8")
        changes.append({"path": f"skills/{name}/SKILL.md", "change": "Codex resource resolver note; original YAML preserved"})
    (skills / "shared" / "CODEX-ADAPTER.md").write_text(ADAPTER, encoding="utf-8")
    changes.append({"path": "skills/shared/CODEX-ADAPTER.md", "change": "Windows/Codex resource and artifact mapping"})

    for name in versions:
        path = skills / name / "agents" / "openai.yaml"
        if path.is_file():
            metadata = yaml.safe_load(path.read_text(encoding="utf-8"))
            products = metadata.get("policy", {}).get("products", [])
            if "api" in products:
                metadata["policy"]["products"] = [value for value in products if value != "api"]
                path.write_bytes(yaml.safe_dump(metadata, allow_unicode=True, sort_keys=False).encode("utf-8"))
                changes.append({"path": path.relative_to(output).as_posix(),
                                "change": "Remove unsupported api product so current Codex loads UI metadata and invocation policy"})

    runner = skills / "audyt-systemu-v4" / "scripts" / "run_regression_suite.py"
    text = runner.read_text(encoding="utf-8")
    old = "[sys.executable, str(path)] + args,"
    if old in text:
        text = text.replace(old, '[sys.executable, "-B", "-X", "utf8", str(path)] + args,', 1)
        if 'encoding="utf-8"' not in text:
            text = text.replace("        text=True,\n", '        text=True,\n        encoding="utf-8", errors="replace",\n', 1)
        runner.write_text(text, encoding="utf-8")
        changes.append({"path": runner.relative_to(output).as_posix(), "change": "Windows UTF-8 subprocess output; prevent Python cache"})

    for filename in ["check_frontmatter_rejestracja.py", "check_sieroty.py", "check_osiagalnosc_shared.py"]:
        path = skills / "audyt-systemu-v4" / "scripts" / filename
        text = path.read_text(encoding="utf-8")
        patterns = {
            "os.path.relpath(os.path.join(base, n), katalog)":
                'os.path.relpath(os.path.join(base, n), katalog).replace("\\\\", "/")',
            "rel = os.path.relpath(ap, base)":
                'rel = os.path.relpath(ap, base).replace("\\\\", "/")',
            "x in dp + '/'": 'x in dp.replace("\\\\", "/") + "/"',
        }
        changed = False
        for before, after in patterns.items():
            if before in text:
                text = text.replace(before, after)
                changed = True
        if changed:
            path.write_bytes(text.encode("utf-8"))
            changes.append({"path": path.relative_to(output).as_posix(),
                            "change": "Normalize Windows path separators before checking registrations, references and allowlists; no exclusions added"})

    common = skills / "audyt-systemu-v4" / "scripts" / "_lex_common.py"
    if common.exists():
        text = common.read_text(encoding="utf-8")
        before = "rel = os.path.relpath(ap, base)"
        if before in text:
            text = text.replace(before, before + '.replace(os.sep, "/")')
            text = text.replace("x in dp + '/'", 'x in dp.replace(os.sep, "/") + "/"')
            common.write_text(text, encoding="utf-8")
            changes.append({"path": common.relative_to(output).as_posix(),
                            "change": "Normalize reference graph paths on Windows without changing graph rules"})

    # Registry keys use forward slashes even when the host is Windows. Without
    # this, open findings are silently skipped by the offline content audit.
    content_audit = skills / "audyt-systemu-v4" / "scripts" / "kontrola_tresci.py"
    if content_audit.exists():
        text = content_audit.read_text(encoding="utf-8")
        replacements = {
            "str(p.resolve().relative_to(a.root.resolve()))": "p.resolve().relative_to(a.root.resolve()).as_posix()",
            "str(f.relative_to(root))": "f.relative_to(root).as_posix()",
        }
        for before, after in replacements.items():
            if before not in text:
                raise ValueError(f"Content audit path contract changed: {before}")
            text = text.replace(before, after)
        content_audit.write_text(text, encoding="utf-8")
        changes.append({"path": content_audit.relative_to(output).as_posix(),
                        "change": "Normalize registry paths on Windows so open content findings are not skipped"})

    endpoints = 0
    for path in sorted(skills.rglob("*")):
        if not path.is_file() or path.suffix not in {".html", ".jsx", ".js", ".py"}:
            continue
        data = canonical(path)
        endpoint = b"https://api.anthropic.com/v1/messages"
        if endpoint not in data:
            continue
        count = data.count(endpoint)
        data = data.replace(endpoint, b"codex-port-disabled://anthropic-api")
        if path.name == "widget-kreator.html" and b"async function autoFill(){" in data:
            data = data.replace(b"async function autoFill(){", (
                "async function autoFill(){\n"
                "  showMsg('error','W tej edycji użyj wypełnienia ręcznego lub bieżącej sesji Codex.');\n"
                "  return; // Codex: no direct external AI request.\n"
            ).encode("utf-8"), 1)
        path.write_bytes(data)
        endpoints += count
        changes.append({"path": path.relative_to(output).as_posix(), "change": "Direct third-party AI endpoint disabled; manual widget retained"})

    # Official connector examples contain real register extracts. Replace exposed
    # 11-digit personal identifiers with a deliberately invalid synthetic fixture.
    for relative in ["audyt-systemu-v4/mcp-servers/krs-example/fixtures/krs_odpisy.json",
                     "audyt-systemu-v4/mcp-servers/krs-example/test_normalizacja.mjs",
                     "prawo-polskie-v2/mcp-servers/krs-example/fixtures/krs_odpisy.json",
                     "prawo-polskie-v2/mcp-servers/krs-example/test_normalizacja.mjs"]:
        path = skills / relative
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        text, count = re.subn(r"(?<!\d)\d{11}(?!\d)", "90010100000", text)
        if count:
            if path.suffix == ".mjs":
                text = text.replace("PESEL:8**********", "PESEL:9**********")
                text = "// Codex: exposed personal identifiers replaced with synthetic invalid-checksum test values.\n" + text
            path.write_bytes(text.encode("utf-8"))
            changes.append({"path": path.relative_to(output).as_posix(),
                            "change": "Public KRS test example identifiers replaced with synthetic invalid-checksum values"})

    # Normalize text EOLs so CHECKSUMS also work after Git checkout on Linux.
    text_suffixes = {".md", ".py", ".sha256", ".json", ".yaml", ".yml", ".html",
                     ".js", ".jsx", ".mjs", ".txt", ".css", ".csv", ".svg", ".sh"}
    for path in skills.rglob("*"):
        if path.is_file() and (path.suffix.lower() in text_suffixes or path.name in {"LICENSE", "NOTICE"}):
            path.write_bytes(canonical(path))
    # The publisher owns transformed hashes; enumerate all included non-hidden files.
    for name in versions:
        folder = skills / name
        checksums = folder / "CHECKSUMS.sha256"
        if checksums.exists():
            included = [p for p in folder.rglob("*") if p.is_file() and p != checksums
                        and not any(part.startswith(".") or part in {"archive", "__pycache__"}
                                    for part in p.relative_to(folder).parts)
                        and p.suffix not in {".pyc", ".zip"}]
            rows = [digest(p).lower() + "  ./" + p.relative_to(folder).as_posix() for p in sorted(included)]
            checksums.write_bytes(("\n".join(rows) + "\n").encode("utf-8"))

    commit = git(checkout, "rev-parse", "HEAD")
    files = sorted(p for p in skills.rglob("*") if p.is_file())
    manifest = {
        "project": "Lex Machina for OpenAI Codex", "port_status": "unofficial-maintained-codex-edition",
        "port_maintainer": "Jacek Kurzawa (Jack BAI EMM System)", "license": "GPL-3.0-only",
        "source": "https://github.com/michaleiatrak-star/Lex-Machina", "source_commit": commit,
        "source_snapshot": source.name, "source_channel": channel,
        "source_tree_sha": git(checkout, "rev-parse", f"HEAD:{source.name}"),
        "source_router_sha256": digest(source / "prawny-router-v3" / "SKILL.md"),
        "port_updated": date, "active_skill_count": len(versions),
        "source_versions": versions, "anthropic_endpoint_replacements": endpoints,
        "changes": changes, "frontmatter_preserved": True,
        "files": [{"path": p.relative_to(output).as_posix(), "sha256": digest(p),
                   "size": len(canonical(p))} for p in files],
    }
    (output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    template = Path(__file__).resolve().parents[1]
    for name in ["LICENSE", "README.md", "NOTICE.md", "AUTHORS.md", "UPSTREAM.md", "CHANGELOG.md",
                 "CONTRIBUTING.md", "RELEASE_CHECKLIST.md", "SECURITY.md", "CODEX-DIFFERENCES.md", "VALIDATION.md", "requirements-build.txt"]:
        if (template / name).is_file():
            if name == "VALIDATION.md" and commit not in (template / name).read_text(encoding="utf-8"):
                (output / name).write_text("# Validation pending\n\nSource: `" + commit +
                    "`\n\nNOT_RUN: this candidate requires fresh validation. Previous release results do not apply.\n", encoding="utf-8")
            else:
                shutil.copy2(template / name, output / name)
    shutil.copytree(template / "scripts", output / "scripts",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    if (template / ".github").is_dir():
        shutil.copytree(template / ".github", output / ".github")
    if git(checkout, "status", "--porcelain"):
        raise ValueError("Build unexpectedly changed the official checkout")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--channel", choices=["stable", "development"], default="stable")
    parser.add_argument("--date", default=datetime.now().strftime("%Y-%m-%d"))
    args = parser.parse_args()
    manifest = build(args.checkout.resolve(), args.output.resolve(), args.channel, args.date)
    print(json.dumps({k: manifest[k] for k in ["source_commit", "source_snapshot", "source_channel", "source_tree_sha", "active_skill_count", "anthropic_endpoint_replacements"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
