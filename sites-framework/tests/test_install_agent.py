"""Portable installer behavior, using temporary fake profiles only."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from install_agent import InstallError, install_plan, plan_install  # noqa: E402


def local_links(root: Path) -> list[str]:
    failures = []
    for document in root.rglob("*.md"):
        for link in re.findall(r"\[[^\]]*\]\(([^)]+)\)", document.read_text(encoding="utf-8")):
            if link.startswith(("http:", "https:", "#", "mailto:")):
                continue
            target = (document.parent / link.split("#")[0]).resolve()
            if not target.exists() or not target.is_relative_to(root.resolve()):
                failures.append(f"{document.relative_to(root)}: {link}")
    return failures


class InstallerTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="sites-installer-test-")
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name).resolve()
        self.source = self.base / "source"
        contents = {
            "README.md": "[Arquitectura](docs/ARCHITECTURE.md)\n",
            "AGENTS.md": "[Operar](skills/operar-framework/SKILL.md)\n",
            "VERSION": "1.0.0\n",
            "SOUL.md": "[Operar](skills/operar-framework/SKILL.md)\n",
            "distribution.yaml": "name: sites-framework\nversion: 1.0.0\n",
            "docs/ARCHITECTURE.md": "Contrato ficticio.\n",
            "skills/operar-framework/SKILL.md": "---\nname: operar-framework\ndescription: Ejemplo ficticio\n---\n[Workflow](../../workflows/flow.md)\n",
            "workflows/flow.md": "[Patrón](../knowledge/pattern.md)\n",
            "knowledge/pattern.md": "Patrón ficticio.\n",
            "scripts/framework.py": "print('fake framework')\n",
            "schemas/project.json": "{}\n",
            "starters/static/template.html": "<h1>Ficticio</h1>\n",
            "templates/brief.md": "Brief vacío.\n",
        }
        for relative, text in contents.items():
            target = self.source / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        self.allowed = tuple(contents)
        private = self.source / "private" / "excluded.txt"
        private.parent.mkdir()
        private.write_text("Ficticio: no distribuir", encoding="utf-8")

    def files(self, root: Path) -> list[Path]:
        return [root / name for name in self.allowed]

    def plan(self, agent="codex", destination=None, **kwargs):
        return plan_install(
            agent,
            destination or self.base / "profiles" / "skills",
            root=self.source,
            file_lister=kwargs.pop("file_lister", self.files),
            **kwargs,
        )

    def test_dry_run_creates_nothing_and_reports_target(self):
        plan = self.plan()
        self.assertEqual(plan.target, self.base / "profiles" / "skills" / "sites-framework")
        self.assertEqual(plan.summary()["mode"], "dry-run")
        self.assertFalse((self.base / "profiles").exists())
        self.assertGreater(plan.summary()["files_count"], 0)

    def test_codex_and_claude_bundles_keep_relative_context(self):
        for agent in ("codex", "claude"):
            with self.subTest(agent=agent):
                plan = self.plan(agent, self.base / agent)
                install_plan(plan)
                self.assertTrue((plan.target / "SKILL.md").is_file())
                self.assertTrue((plan.target / "agents/openai.yaml").is_file())
                self.assertTrue((plan.target / "scripts/framework.py").is_file())
                self.assertTrue((plan.target / "starters/static/template.html").is_file())
                self.assertFalse((plan.target / "private").exists())
                self.assertEqual(local_links(plan.target), [])
                record = json.loads((plan.target / "INSTALLATION.json").read_text())
                self.assertEqual(record["agent"], agent)
                self.assertEqual(record["runtime_setup"], "not_configured")
                self.assertNotIn(str(self.source), json.dumps(record))

    def test_hermes_uses_exact_new_profile_root(self):
        destination = self.base / "fake-hermes-profile"
        plan = self.plan("hermes", destination)
        install_plan(plan)
        self.assertEqual(plan.target, destination)
        self.assertTrue((destination / "SOUL.md").exists())
        self.assertTrue((destination / "distribution.yaml").exists())
        self.assertFalse((destination / "SKILL.md").exists())
        self.assertFalse((destination / "sites-framework").exists())
        self.assertEqual(local_links(destination), [])

    def test_existing_destination_is_never_overwritten(self):
        destination = self.base / "existing"
        destination.mkdir()
        marker = destination / "user-file.txt"
        marker.write_text("keep", encoding="utf-8")
        with self.assertRaisesRegex(InstallError, "ya existe"):
            self.plan("hermes", destination)
        self.assertEqual(marker.read_text(), "keep")

    def test_existing_codex_container_is_allowed_but_bundle_is_not(self):
        container = self.base / "skills"
        container.mkdir()
        unrelated = container / "unrelated-skill"
        unrelated.mkdir()
        plan = self.plan("codex", container)
        install_plan(plan)
        self.assertTrue(unrelated.exists())
        with self.assertRaisesRegex(InstallError, "ya existe"):
            self.plan("codex", container)

    def test_destination_created_after_preview_is_not_overwritten(self):
        plan = self.plan()
        plan.target.mkdir(parents=True)
        marker = plan.target / "user-file.txt"
        marker.write_text("keep", encoding="utf-8")
        with self.assertRaisesRegex(InstallError, "ya existe"):
            install_plan(plan)
        self.assertEqual(marker.read_text(), "keep")

    def test_source_file_symlink_is_rejected_before_writing(self):
        path = self.source / "README.md"
        path.unlink()
        path.symlink_to(self.source / "AGENTS.md")
        with self.assertRaisesRegex(InstallError, "enlace simbólico"):
            self.plan()
        self.assertFalse((self.base / "profiles").exists())

    def test_source_directory_symlink_is_rejected(self):
        moved = self.source / "skills-real"
        (self.source / "skills").rename(moved)
        (self.source / "skills").symlink_to(moved, target_is_directory=True)
        with self.assertRaisesRegex(InstallError, "enlace simbólico"):
            self.plan()

    def test_destination_symlink_and_dangling_symlink_are_rejected(self):
        real = self.base / "real"
        real.mkdir()
        link = self.base / "link"
        link.symlink_to(real, target_is_directory=True)
        with self.assertRaisesRegex(InstallError, "enlace simbólico"):
            self.plan("codex", link)
        dangling = self.base / "dangling"
        dangling.symlink_to(self.base / "does-not-exist", target_is_directory=True)
        with self.assertRaisesRegex(InstallError, "enlace simbólico"):
            self.plan("hermes", dangling)

    def test_source_changed_to_symlink_after_preview_is_rejected(self):
        plan = self.plan()
        source = self.source / "README.md"
        source.unlink()
        source.symlink_to(self.source / "AGENTS.md")
        with self.assertRaisesRegex(InstallError, "enlace simbólico"):
            install_plan(plan)
        self.assertFalse(plan.target.exists())

    def test_source_and_target_cannot_overlap(self):
        with self.assertRaisesRegex(InstallError, "árboles independientes"):
            self.plan("codex", self.source / "installed")

    def test_allowlist_cannot_escape_source(self):
        outside = self.base / "outside.txt"
        outside.write_text("not part of package", encoding="utf-8")
        with self.assertRaisesRegex(InstallError, "fuera de la distribución"):
            self.plan(file_lister=lambda root: self.files(root) + [outside])

    def test_missing_core_file_fails_without_writes(self):
        with self.assertRaisesRegex(InstallError, "incompleta"):
            self.plan(file_lister=lambda root: [root / "README.md"])
        self.assertFalse((self.base / "profiles").exists())

    def test_manifest_owns_context_but_not_runtime_workspace(self):
        text = (ROOT / "distribution.yaml").read_text(encoding="utf-8")
        owned = set(re.findall(r"^  - (.+)$", text, re.MULTILINE))
        expected = {
            "scripts", "schemas", "templates", "workflows", "knowledge", "registry",
            "starters", "modules", "examples", "skills", "docs", "README.md",
            "AGENTS.md", "VERSION", "SOUL.md", ".gitignore", "framework.config.example.json",
        }
        self.assertTrue(expected <= owned)
        self.assertFalse(owned & {"workspace", "memories", "sessions", ".env", "private", "release"})


if __name__ == "__main__":
    unittest.main()
