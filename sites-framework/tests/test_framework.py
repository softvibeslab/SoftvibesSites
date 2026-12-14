"""Behavior and adversarial checks for the portable core; no external services."""
from __future__ import annotations

from copy import deepcopy
import csv
import hashlib
from html.parser import HTMLParser
import io
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import framework as fw  # noqa: E402
import install_agent as installer  # noqa: E402


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.elements = []

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


class CoreTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="sites-core-test-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name).resolve()
        self.project = fw.read_json(ROOT / "examples/studio/project.json")
        self.sources = fw.read_json(ROOT / "examples/studio/sources.json")

    def make_project(self, project=None, sources=None, rows=None):
        target = self.base / "project"
        target.mkdir(exist_ok=True)
        fw.write_json(target / "project.json", self.project if project is None else project)
        fw.write_json(target / "sources.json", self.sources if sources is None else sources)
        with (target / "content.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fw.CONTENT_FIELDS)
            writer.writeheader()
            writer.writerows(rows or [])
        return target

    def content_row(self, **changes):
        row = {name: "" for name in fw.CONTENT_FIELDS}
        row.update(id="piece-1", topic="Tema ficticio", status="draft")
        row.update(changes)
        return row

    def test_three_demos_initialize_render_and_validate(self):
        names = ("studio", "real-estate", "bakery")
        brands = []
        for name in names:
            with self.subTest(name=name):
                target = fw.init_project(ROOT / "examples" / name / "project.json", self.base / name)
                project, sources, rows = fw.load_project(target)
                self.assertTrue(project["demo"])
                self.assertGreater(len(rows), 0)
                self.assertGreater(len(sources["sources"]), 0)
                site = fw.render_project(target)
                rendered = (site / "index.html").read_text(encoding="utf-8")
                self.assertIn(project["brand"]["name"], rendered)
                self.assertIn("noindex,nofollow", rendered)
                self.assertIn("Canal comercial pendiente", rendered)
                self.assertTrue((site / "analisis/index.html").is_file())
                self.assertTrue((site / "assets/site.js").is_file())
                brands.append(project["brand"]["name"])
        self.assertEqual(len(set(brands)), 3)

    def test_init_never_overwrites_existing_directory(self):
        target = self.base / "existing"
        target.mkdir()
        marker = target / "note.txt"
        marker.write_text("preserve", encoding="utf-8")
        with self.assertRaises(fw.FrameworkError):
            fw.init_project(ROOT / "examples/studio/project.json", target)
        self.assertEqual(marker.read_text(), "preserve")
        self.assertFalse((target / "project.json").exists())

    def test_invalid_sources_leave_no_partial_project(self):
        config = self.make_project(sources={"schema_version": "1.0", "sources": [{"id": "incomplete"}]})
        target = self.base / "bad-output"
        with self.assertRaises(fw.FrameworkError):
            fw.init_project(config / "project.json", target)
        self.assertFalse(target.exists())
        self.assertEqual(list(self.base.glob(".sites-init-*")), [])

    def test_unknown_fields_are_rejected_at_both_levels(self):
        for field in ("root", "brand", "contact"):
            project = deepcopy(self.project)
            target = project if field == "root" else project[field]
            target["unrecognized"] = "should reject"
            with self.subTest(field=field):
                self.assertTrue(fw.check_project(project, self.sources))

    def test_unsafe_domain_theme_and_contact_are_rejected(self):
        domains = ["javascript:alert(1)", "data:text/html,test", "https://u:p@example.com", "https://example.com?q=1", "https://example.com/#x"]
        for domain in domains:
            with self.subTest(domain=domain):
                project = deepcopy(self.project)
                project["domain"] = domain
                self.assertTrue(fw.check_project(project, self.sources))
        for accent in ["red", "#123", "#123456;}", "</style>"]:
            with self.subTest(accent=accent):
                project = deepcopy(self.project)
                project["brand"]["accent"] = accent
                self.assertTrue(fw.check_project(project, self.sources))
        project = deepcopy(self.project)
        project["contact"]["whatsapp"] = "javascript:1"
        self.assertTrue(fw.check_project(project, self.sources))

    def test_malformed_url_returns_validation_errors(self):
        project = deepcopy(self.project)
        project["domain"] = "https://[invalid"
        self.assertTrue(fw.check_project(project, self.sources))
        sources = deepcopy(self.sources)
        sources["sources"][0]["url"] = "https://[invalid"
        self.assertTrue(fw.check_project(self.project, sources))
        project = deepcopy(self.project)
        project["demo"] = False
        project["domain"] = "not-a-url"
        self.assertTrue(fw.check_project(project, self.sources))

    def test_source_references_and_observed_claims_require_evidence(self):
        project = deepcopy(self.project)
        project["findings"][0]["source_ids"] = ["missing-source"]
        self.assertTrue(fw.check_project(project, self.sources))
        project["findings"][0]["source_ids"] = []
        project["findings"][0]["status"] = "observed"
        self.assertTrue(fw.check_project(project, self.sources))
        project["findings"][0]["source_ids"] = [self.sources["sources"][0]["id"]]
        self.assertEqual(fw.check_project(project, self.sources), [])

    def test_duplicate_ids_and_invalid_prices_are_rejected(self):
        project = deepcopy(self.project)
        project["offers"][1]["id"] = project["offers"][0]["id"]
        self.assertTrue(fw.check_project(project, self.sources))
        for price in (-1, True, float("inf"), float("nan")):
            with self.subTest(price=price):
                project = deepcopy(self.project)
                project["offers"][0]["price"] = price
                self.assertTrue(fw.check_project(project, self.sources))

    def test_xss_text_and_attributes_are_escaped(self):
        payload = '<img src=x onerror="alert(1)"> & "quote"'
        project = deepcopy(self.project)
        project["brand"]["name"] = payload
        project["brand"]["tagline"] = payload
        project["offers"][0]["title"] = payload
        project["offers"][0]["description"] = payload
        project["faq"][0]["answer"] = payload
        project["findings"][0]["detail"] = payload
        sources = deepcopy(self.sources)
        sources["sources"][0]["title"] = payload
        target = self.make_project(project=project, sources=sources)
        site = fw.render_project(target)
        for name in ("index.html", "analisis/index.html"):
            text = (site / name).read_text(encoding="utf-8")
            self.assertNotIn(payload, text)
            self.assertIn("&lt;img", text)
            parser = Tags()
            parser.feed(text)
            self.assertFalse(any(tag == "img" or any(k.startswith("on") for k in attrs) for tag, attrs in parser.elements))

    def test_render_refuses_symlink_output_without_modifying_target(self):
        target = self.make_project()
        outside = self.base / "outside"
        outside.mkdir()
        (target / "site").symlink_to(outside, target_is_directory=True)
        with self.assertRaises(fw.FrameworkError):
            fw.render_project(target)
        self.assertEqual(list(outside.iterdir()), [])

    def test_csv_formula_inputs_are_neutralized(self):
        values = ["=1+1", " +SUM(1,2)", "-1+2", "@SUM(1)", "\t=1+1", "\n=2+2"]
        rows = [self.content_row(id=f"piece-{i}", topic=value) for i, value in enumerate(values)]
        target = self.make_project(rows=rows)
        output = fw.export_matrix(target, "csv")
        with output.open(encoding="utf-8-sig", newline="") as stream:
            actual = list(csv.DictReader(stream))
        self.assertEqual([row["topic"] for row in actual], ["'" + value for value in values])
        self.assertEqual([row["topic"] for row in fw.load_project(target)[2]], values)

    def test_xlsx_uses_inline_strings_and_valid_xml(self):
        value = '=HYPERLINK("https://example.com","Texto & <etiqueta>")'
        target = self.make_project(rows=[self.content_row(topic=value)])
        output = fw.export_matrix(target, "xlsx")
        namespace = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        with zipfile.ZipFile(output) as archive:
            for name in archive.namelist():
                ET.fromstring(archive.read(name))
            sheet = ET.fromstring(archive.read("xl/worksheets/sheet1.xml"))
        self.assertEqual(sheet.findall(".//s:f", namespace), [])
        cells = sheet.findall(".//s:c", namespace)
        self.assertTrue(all(cell.attrib.get("t") == "inlineStr" for cell in cells))
        self.assertIn(value, [text.text for text in sheet.findall(".//s:t", namespace)])

    def test_html_matrix_escapes_content(self):
        payload = '<script>alert("x")</script>'
        target = self.make_project(rows=[self.content_row(topic=payload)])
        text = fw.export_matrix(target, "html").read_text(encoding="utf-8")
        self.assertNotIn(payload, text)
        self.assertIn("&lt;script&gt;", text)

    def test_content_rejects_unknown_source_duplicate_id_and_bad_date(self):
        for rows in [
            [self.content_row(source_ids="missing")],
            [self.content_row(), self.content_row()],
            [self.content_row(publish_date="2026-02-30")],
        ]:
            with self.subTest(rows=rows):
                target = self.make_project(rows=rows)
                with self.assertRaises(fw.FrameworkError):
                    fw.load_project(target)

    def test_content_schema_length_is_enforced(self):
        target = self.make_project(rows=[self.content_row(topic="a" * 8001)])
        with self.assertRaises(fw.FrameworkError):
            fw.load_project(target)

    def test_export_refuses_symlink(self):
        target = self.make_project()
        outside = self.base / "outside"
        outside.mkdir()
        (target / "exports").symlink_to(outside, target_is_directory=True)
        with self.assertRaises(fw.FrameworkError):
            fw.export_matrix(target, "csv")
        self.assertEqual(list(outside.iterdir()), [])

    def package_fixture(self):
        root = self.base / "distribution"
        fixture = {"README.md": "Neutral package\n", "AGENTS.md": "Instructions\n", "SOUL.md": "Neutral role\n", "VERSION": "1.0.0\n", "scripts/framework.py": "print('fixture')\n", "skills/operar-framework/SKILL.md": "Neutral skill\n"}
        for name, text in fixture.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        private = root / "private"
        private.mkdir()
        (private / "excluded.txt").write_text("fictitious private content", encoding="utf-8")
        return root

    def test_package_is_deterministic_and_manifest_covers_files(self):
        root = self.package_fixture()
        first = fw.pack(self.base / "release-a", root=root)
        second = fw.pack(self.base / "release-b", root=root)
        self.assertEqual(first.read_bytes(), second.read_bytes())
        result = fw.verify_package(first)
        self.assertTrue(result["ok"])
        self.assertEqual(result["sha256"], hashlib.sha256(first.read_bytes()).hexdigest())
        with zipfile.ZipFile(first) as archive:
            self.assertFalse(any("private" in name for name in archive.namelist()))
            manifest = json.loads(archive.read("sites-framework-1.0.0/manifest.json"))
            self.assertEqual(len(manifest["files"]) + 1, len(archive.namelist()))

    def test_modified_payload_fails_integrity(self):
        source = fw.pack(self.base / "release", root=self.package_fixture())
        tampered = self.base / "tampered.zip"
        with zipfile.ZipFile(source) as original, zipfile.ZipFile(tampered, "w") as changed:
            for info in original.infolist():
                payload = original.read(info.filename)
                changed.writestr(info, b"changed" if info.filename.endswith("/README.md") else payload)
        with self.assertRaises(fw.FrameworkError):
            fw.verify_package(tampered)

    def crafted_zip(self, entries, symlink=False):
        path = self.base / "crafted.zip"
        records = [{"path": name, "size": len(payload), "sha256": hashlib.sha256(payload).hexdigest()} for name, payload in entries]
        manifest = {"schema_version": "1.0", "name": "fixture", "version": "1.0.0", "files": records}
        with zipfile.ZipFile(path, "w") as archive:
            for name, payload in entries:
                info = zipfile.ZipInfo("bundle/" + name)
                if symlink:
                    info.create_system = 3
                    info.external_attr = (stat.S_IFLNK | 0o777) << 16
                archive.writestr(info, payload)
            archive.writestr("bundle/manifest.json", json.dumps(manifest))
        return path

    def test_zip_traversal_and_symlink_are_rejected(self):
        for name in ("../escape.txt", "folder/../../escape.txt", "folder\\escape.txt"):
            with self.subTest(name=name):
                with self.assertRaises(fw.FrameworkError):
                    fw.verify_package(self.crafted_zip([(name, b"payload")]))
        with self.assertRaises(fw.FrameworkError):
            fw.verify_package(self.crafted_zip([("link", b"../../outside")], symlink=True))

    def test_zip_noncanonical_paths_cannot_alias_during_extraction(self):
        for alias in ("./same.txt", "dir//same.txt", "dir/./same.txt"):
            normal = str(Path(alias))
            with self.subTest(alias=alias):
                archive = self.crafted_zip([(normal, b"first"), (alias, b"second")])
                with self.assertRaises(fw.FrameworkError):
                    fw.verify_package(archive)

    def test_zip_case_aliases_are_rejected_for_portable_extraction(self):
        archive = self.crafted_zip([("Same.txt", b"first"), ("same.txt", b"second")])
        with self.assertRaises(fw.FrameworkError):
            fw.verify_package(archive)

    def test_distribution_rejects_symlinks(self):
        root = self.package_fixture()
        (root / "scripts/link.py").symlink_to(root / "README.md")
        with self.assertRaises(fw.FrameworkError):
            fw.distribution_files(root)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "FIFO requires POSIX")
    def test_distribution_rejects_nonregular_files_without_reading(self):
        root = self.package_fixture()
        os.mkfifo(root / "scripts/pipe.py")
        with self.assertRaises(fw.FrameworkError):
            fw.distribution_files(root)

    def test_real_installer_uses_shared_distribution_allowlist(self):
        for agent in ("hermes", "codex", "claude"):
            with self.subTest(agent=agent):
                plan = installer.plan_install(agent, self.base / agent, root=ROOT)
                self.assertFalse(plan.target.exists())
                installer.install_plan(plan)
                self.assertTrue((plan.target / "scripts/framework.py").is_file())
                self.assertTrue((plan.target / "examples/studio/project.json").is_file())
                self.assertTrue((plan.target / "skills/operar-framework/SKILL.md").is_file())
                self.assertFalse((plan.target / "private").exists())
                self.assertFalse(list(plan.target.rglob("__pycache__")))
                for document in (plan.target / "skills").rglob("SKILL.md"):
                    for link in re.findall(r"\[[^\]]*\]\(([^)]+)\)", document.read_text(encoding="utf-8")):
                        if not link.startswith(("http:", "https:", "#")):
                            target = (document.parent / link.split("#")[0]).resolve()
                            self.assertTrue(target.is_file(), f"{document.name}: {link}")
                            self.assertTrue(target.is_relative_to(plan.target))

    def test_clean_extracted_package_runs_without_original_cwd(self):
        package = fw.pack(self.base / "release-full", root=ROOT)
        result = fw.verify_package(package)
        extracted_parent = self.base / "extracted"
        with zipfile.ZipFile(package) as archive:
            archive.extractall(extracted_parent)
        bundle = extracted_parent / result["root"]
        cwd = self.base / "unrelated-cwd"
        cwd.mkdir()
        environment = os.environ.copy()
        environment.pop("PYTHONPATH", None)
        command = [sys.executable, str(bundle / "scripts/framework.py")]
        def run(*args):
            completed = subprocess.run(command + list(map(str, args)), cwd=cwd, env=environment, capture_output=True, text=True, timeout=30)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            return json.loads(completed.stdout)
        self.assertTrue(run("doctor")["core_ready"])
        run("list")
        target = self.base / "clean-project"
        run("init", "--config", bundle / "examples/studio/project.json", "--output", target)
        self.assertTrue(run("validate", target)["ok"])
        run("render", target)
        for fmt in ("csv", "xlsx", "html"):
            self.assertTrue(Path(run("matrix", target, "--format", fmt)["exported"]).is_file())


if __name__ == "__main__":
    unittest.main()
