#!/usr/bin/env python3
# Autor: [CODEX] | Utworzony: 2026-10-26
"""Regression contracts for source preservation, metadata, privacy and Windows checks."""
import contextlib
import io
import json
import os
from pathlib import Path
import re
import runpy
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
MANIFEST = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))


def frontmatter(path):
    text = path.read_text(encoding="utf-8-sig")
    return yaml.safe_load(text.split("---", 2)[1])


class EditionTests(unittest.TestCase):
    def test_skill_versions_and_plugin_metadata(self):
        self.assertEqual(len(MANIFEST["source_versions"]), 33)
        for name, version in MANIFEST["source_versions"].items():
            with self.subTest(skill=name):
                meta = frontmatter(SKILLS / name / "SKILL.md")
                self.assertEqual(str(meta["version"]), version)
                plugin = json.loads((SKILLS / name / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
                for field in ["name", "version", "description"]:
                    self.assertEqual(str(meta[field]), plugin[field])

    def test_jurisdiction_packages_are_available(self):
        manifest = (SKILLS / "prawo-polskie-v2/JURYSDYKCJA.md").read_text(encoding="utf-8")
        self.assertIn("prawo-polskie-moduly-v1/krajowe/", manifest)
        self.assertTrue((SKILLS / "prawo-polskie-moduly-v1/SKILL.md").is_file())
        self.assertTrue((SKILLS / "jurysdykcje/rwanda/prawo-rwandyjskie/JURYSDYKCJA.md").is_file())
        self.assertIn("JUR:<klucz>", (SKILLS / "shared/CODEX-ADAPTER.md").read_text(encoding="utf-8"))

    def test_codex_ui_metadata_supported(self):
        for name in MANIFEST["source_versions"]:
            with self.subTest(skill=name):
                meta = yaml.safe_load((SKILLS / name / "agents/openai.yaml").read_text(encoding="utf-8"))
                self.assertTrue(meta["interface"]["display_name"])
                self.assertIn("codex", meta["policy"]["products"])
                self.assertLessEqual(set(meta["policy"]["products"]), {"chatgpt", "codex", "atlas"})

    @unittest.skipUnless(os.environ.get("LEX_MACHINA_ORIGINAL_SOURCE"), "official checkout only needed for source comparison")
    def test_original_frontmatter_preserved(self):
        source = Path(os.environ["LEX_MACHINA_ORIGINAL_SOURCE"])
        for name in MANIFEST["source_versions"]:
            with self.subTest(skill=name):
                self.assertEqual(frontmatter(source / name / "SKILL.md"),
                                 frontmatter(SKILLS / name / "SKILL.md"))

    def test_widget_retains_manual_flow_and_no_ai_endpoint(self):
        widget = (SKILLS / "analizator-dowodow-v3/assets/widget-kreator.html").read_text(encoding="utf-8")
        self.assertIn("function submit()", widget)
        self.assertIn("function go(", widget)
        if "async function autoFill(){" in widget:
            function = widget.split("async function autoFill(){", 1)[1]
            self.assertLess(function.index("return;"), function.index("fetch("))
        else:
            self.assertIn("function autoFill(){", widget)
            self.assertNotIn("fetch(", widget)
        endpoint = "https://" + "api.anthropic.com"
        self.assertNotIn(endpoint, widget)

    def test_krs_fixture_contains_only_invalid_synthetic_pesels(self):
        paths = list(SKILLS.glob("*/mcp-servers/krs-example/fixtures/krs_odpisy.json"))
        self.assertEqual(len(paths), 1)
        text = paths[0].read_text(encoding="utf-8")
        identifiers = re.findall(r"(?<!\d)\d{11}(?!\d)", text)
        self.assertTrue(identifiers)
        self.assertEqual(set(identifiers), {"90010100000"})

    def test_windows_registration_check_still_rejects_missing_files(self):
        module = runpy.run_path(str(SKILLS / "audyt-systemu-v4/scripts/check_frontmatter_rejestracja.py"))
        with tempfile.TemporaryDirectory(prefix="lm-registry-test-") as temporary:
            base = Path(temporary)
            owner = base / "example"
            (owner / "references/nested").mkdir(parents=True)
            (owner / "references/nested/item.md").write_text("test", encoding="utf-8")
            (owner / "SKILL.md").write_text("---\nname: example\nreferences:\n  - references/nested/\n---\n", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(module["sprawdz_skill"](str(base), "example"), 0)
            (owner / "SKILL.md").write_text("---\nname: example\nreferences:\n  - references/missing.md\n---\n", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertGreater(module["sprawdz_skill"](str(base), "example"), 0)


if __name__ == "__main__":
    unittest.main()
