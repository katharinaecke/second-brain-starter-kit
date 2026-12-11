"""Behavior tests: build isolated vaults and introduce meaningful failures."""

from datetime import date, timedelta
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import quote
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True  # keep scripts/ free of __pycache__
sys.path.insert(0, str(ROOT / "scripts"))
import check_brain
import setup_brain


def snapshot(root):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob("*") if p.is_file()}


def note(title="Erkenntnis", reviewed=None, body="Eine wiederverwendbare Erkenntnis."):
    today = date.today().isoformat()
    reviewed_line = "letzte-bereinigung: " + (reviewed or today) + "\n"
    return ("---\ntags: [wissen]\nthemengebiet: allgemein\ntype: Konzept\n"
            "description: Eine erfundene Erkenntnis für den Test.\nsichtbarkeit: intern\n"
            "erstellt: " + today + "\n" + reviewed_line + "---\n\n# " + title + "\n\n" + body + "\n")


class BrainTests(unittest.TestCase):
    def setUp(self):
        # CI runners have no Git identity; the scripts commit, so give them a test one.
        identity = patch.dict(os.environ, {
            "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
            "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.invalid"})
        identity.start()
        self.addCleanup(identity.stop)
        self.temporary = tempfile.TemporaryDirectory(prefix="brain-kit-test-")
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name).resolve()
        self.target = self.base / "Mein Brain"

    def build(self, **kwargs):
        return setup_brain.build(self.target, "Erfundenes Wissen zur Organisation", **kwargs)

    def cli(self, script, *args, **kwargs):
        return subprocess.run([sys.executable, str(script), *map(str, args)],
                              capture_output=True, text=True, encoding="utf-8", **kwargs)

    def add_note(self, content=None, filename="Erkenntnis.md", folder="Wissen", body=None,
                 maps="MOCs", register=True):
        path = self.target / folder / filename
        text = content if content is not None else note(body=body) if body is not None else note()
        path.write_text(text, encoding="utf-8")
        if register:
            # Rule: every knowledge note hangs in the map of its themengebiet.
            topic_map = self.target / maps / "Allgemein.md"
            link = os.path.relpath(path, topic_map.parent).replace(os.sep, "/")
            with topic_map.open("a", encoding="utf-8") as handle:
                handle.write("\n- [" + path.stem + "](" + quote(link) + ") — Testeintrag.\n")
        return path

    def test_fresh_personal_brain_has_valid_entrypoints_and_no_remote(self):
        self.build()
        report = check_brain.inspect_brain(self.target)
        self.assertEqual(report["issues"], [])
        self.assertEqual(report["notes"], 1)
        self.assertEqual(report["review_candidates"], [])
        self.assertTrue((self.target / ".git").is_dir())
        remotes = subprocess.run(["git", "-C", str(self.target), "remote"], capture_output=True, text=True)
        self.assertEqual(remotes.stdout.strip(), "")
        self.assertFalse((self.target / ".claude/settings.json").exists())
        self.assertFalse((self.target / "README.md").exists())
        self.assertFalse((self.target / ".agents/skills/brain-setup").exists())
        self.assertEqual(set(p.name for p in (self.target / ".agents/skills").iterdir()),
                         set(check_brain.CORE_SKILLS))

    def test_team_and_custom_nested_folders(self):
        self.build(context="team", knowledge="Fachwissen", projects="Stand/Themen", maps="Landkarten")
        config = json.loads((self.target / "brain.json").read_text(encoding="utf-8"))
        self.assertEqual(config["context"], "team")
        self.assertIn("gemeinsam", (self.target / ".agents/knowledge/profil.md").read_text(encoding="utf-8"))
        self.add_note(folder="Fachwissen", maps="Landkarten")
        self.assertEqual(check_brain.inspect_brain(self.target)["issues"], [])
        self.assertFalse((self.target / "Wissen").exists())

    def test_existing_empty_target_is_supported(self):
        self.target.mkdir()
        self.build()
        self.assertTrue((self.target / "brain.json").is_file())

    def test_existing_brain_is_never_overwritten(self):
        self.build()
        self.add_note()
        before = snapshot(self.target)
        with self.assertRaisesRegex(ValueError, "leer"):
            self.build(context="team")
        self.assertEqual(snapshot(self.target), before)

    def test_existing_arbitrary_file_is_preserved(self):
        self.target.mkdir()
        (self.target / "important.txt").write_text("KEEP", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.build()
        self.assertEqual(snapshot(self.target).keys(), {"important.txt"})

    def test_target_file_is_preserved(self):
        self.target.write_text("KEEP", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.build()
        self.assertEqual(self.target.read_text(), "KEEP")

    def test_target_inside_kit_is_rejected(self):
        target = ROOT / "not-created-by-test"
        with self.assertRaisesRegex(ValueError, "außerhalb"):
            setup_brain.build(target, "Test")
        self.assertFalse(target.exists())

    def test_unsafe_or_overlapping_folders_leave_no_target(self):
        for folder in ("../outside", "/absolute", "C:/absolute", ".agents", "Wissen/../other",
                       "CON", "test.", "Wissen\\sub", ""):
            with self.subTest(folder=folder), self.assertRaises(ValueError):
                self.build(knowledge=folder)
            self.assertFalse(self.target.exists())
        for folders in (("Wissen", "wissen"), ("Inhalt", "Inhalt/Stand")):
            with self.subTest(folders=folders), self.assertRaises(ValueError):
                self.build(knowledge=folders[0], projects=folders[1])
        self.assertFalse(self.target.exists())

    def test_failed_validation_cleans_only_own_staging(self):
        sentinel = self.base / "preserve.txt"
        sentinel.write_text("KEEP", encoding="utf-8")
        with patch.object(setup_brain, "inspect_brain", return_value={"issues": [{"code": "test"}]}):
            with self.assertRaises(ValueError):
                self.build()
        self.assertEqual(list(self.base.iterdir()), [sentinel])

    def test_cli_handles_spaces_and_literal_shell_text(self):
        purpose = 'Test mit "Zitat", $HOME und $(kein_befehl)'
        result = self.cli(ROOT / "scripts/setup_brain.py", "--target", self.target,
                          "--purpose", purpose)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(purpose, (self.target / ".agents/knowledge/profil.md").read_text(encoding="utf-8"))
        result = self.cli(self.target / "Skripte/brain-check.py", "--json", cwd=self.base)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["issues"], [])

    def test_check_is_read_only(self):
        self.build()
        self.add_note()
        before = snapshot(self.target)
        check_brain.inspect_brain(self.target)
        self.assertEqual(snapshot(self.target), before)

    def test_missing_config_is_error_not_clean_brain(self):
        self.target.mkdir()
        result = self.cli(ROOT / "scripts/check_brain.py", "--root", self.target, "--json")
        self.assertEqual(result.returncode, 2)
        self.assertIn("error", json.loads(result.stdout))

    def test_invalid_configs_are_errors(self):
        self.build()
        path = self.target / "brain.json"
        original = json.loads(path.read_text(encoding="utf-8"))
        for bad in ([], {**original, "schema_version": 99}, {**original, "context": "unknown"},
                    {**original, "folders": None}, {**original, "default_visibility": "all"}):
            with self.subTest(config=bad):
                path.write_text(json.dumps(bad), encoding="utf-8")
                with self.assertRaises(ValueError):
                    check_brain.inspect_brain(self.target)

    def test_wrong_config_value_types_return_structured_error(self):
        self.build()
        path = self.target / "brain.json"
        original = json.loads(path.read_text(encoding="utf-8"))
        for field, value in (("context", []), ("default_visibility", {}),
                             ("schema_version", True), ("schema_version", 1.0)):
            with self.subTest(field=field, value=value):
                path.write_text(json.dumps({**original, field: value}), encoding="utf-8")
                result = self.cli(self.target / "Skripte/brain-check.py", "--json")
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn("error", json.loads(result.stdout))
                self.assertNotIn("Traceback", result.stderr)

    def test_unreadable_entrypoints_are_reported_without_crash(self):
        self.build()
        for name in ("AGENTS.md", "CLAUDE.md"):
            with self.subTest(name=name):
                path = self.target / name
                original = path.read_bytes()
                path.write_bytes(b"\xff\xfeinvalid")
                result = self.cli(self.target / "Skripte/brain-check.py", "--json")
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertTrue(json.loads(result.stdout)["issues"])
                self.assertNotIn("Traceback", result.stderr)
                path.write_bytes(original)

    def test_missing_agents_entrypoint_is_explicitly_reported(self):
        self.build()
        (self.target / "AGENTS.md").unlink()
        issues = check_brain.inspect_brain(self.target)["issues"]
        self.assertTrue(any(x["code"] == "entrypoint" and x["path"] == "AGENTS.md"
                            for x in issues))

    def test_malformed_local_link_is_a_finding_not_a_check_crash(self):
        self.build()
        self.add_note(body="[Defekt](kaputt%00.md)")
        result = self.cli(self.target / "Skripte/brain-check.py", "--json")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertTrue(any(x["code"] == "link" for x in json.loads(result.stdout)["issues"]))

    def test_complete_note_lifecycle_through_copied_check(self):
        self.build()
        path = self.add_note(body="Entscheidung und Grund gemeinsam übergeben.")
        self.assertIn("Erkenntnis.md", (self.target / "MOCs/Allgemein.md").read_text(encoding="utf-8"))
        # An update stays in the existing note and appears on the linked topic map.
        path.write_text(note(body="Entscheidung, Grund und offene Frage gemeinsam übergeben."), encoding="utf-8")
        topic_map = self.target / "MOCs/Allgemein.md"
        result = self.cli(self.target / "Skripte/brain-check.py", "--json", cwd=self.base)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["notes"], 2)
        self.assertEqual(len(list((self.target / "Wissen").glob("*.md"))), 1)
        # A later check must notice damage and return to clean after the actual fix.
        original = topic_map.read_text(encoding="utf-8")
        topic_map.write_text(original.replace("../Wissen/Erkenntnis.md", "../Wissen/fehlt.md"), encoding="utf-8")
        result = self.cli(self.target / "Skripte/brain-check.py", "--json")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(any(x["code"] == "link" for x in json.loads(result.stdout)["issues"]))
        topic_map.write_text(original, encoding="utf-8")
        result = self.cli(self.target / "Skripte/brain-check.py", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_deleted_folder_is_detected(self):
        self.build()
        shutil.rmtree(self.target / "Wissen")
        self.assertIn("folder", {x["code"] for x in check_brain.inspect_brain(self.target)["issues"]})

    def test_skill_name_and_pointer_are_checked(self):
        self.build()
        source = self.target / ".agents/skills/brain-input/SKILL.md"
        source.write_text(source.read_text(encoding="utf-8").replace("name: brain-input\n", ""), encoding="utf-8")
        pointer = self.target / ".claude/skills/brain-bereinigen/SKILL.md"
        pointer.unlink()
        issues = check_brain.inspect_brain(self.target)["issues"]
        self.assertTrue(any(x["path"].endswith("brain-input/SKILL.md") and "name" in x["message"] for x in issues))
        self.assertTrue(any(x["path"].endswith("brain-bereinigen/SKILL.md") and x["code"] == "skill" for x in issues))

    def test_pointer_to_wrong_existing_skill_is_detected(self):
        self.build()
        pointer = self.target / ".claude/skills/brain-bereinigen/SKILL.md"
        pointer.write_text(pointer.read_text(encoding="utf-8").replace("skills/brain-bereinigen/", "skills/brain-input/"), encoding="utf-8")
        self.assertTrue(any("Anleitung unter .agents/skills" in x["message"]
                            for x in check_brain.inspect_brain(self.target)["issues"]))

    def test_missing_entrypoint_import_is_detected(self):
        self.build()
        (self.target / "CLAUDE.md").write_text("kein Import\n", encoding="utf-8")
        self.assertIn("entrypoint", {x["code"] for x in check_brain.inspect_brain(self.target)["issues"]})

    def test_real_broken_link_detected_but_code_examples_ignored(self):
        self.build()
        self.add_note(body="[Fehlt](fehlt.md)\n\n`[Beispiel](code.md)`\n\n```md\n[Auch Beispiel](code2.md)\n```")
        links = [x for x in check_brain.inspect_brain(self.target)["issues"] if x["code"] == "link"]
        self.assertEqual(len(links), 1)
        self.assertIn("fehlt.md", links[0]["message"])

    def test_links_with_spaces_unicode_anchor_and_external_urls(self):
        self.build()
        self.add_note(filename="Ziel ä.md")
        self.add_note(body="[Ziel](<Ziel ä.md#abschnitt>) und [Ziel](Ziel%20%C3%A4.md)\n"
                           "[Quelle](https://example.org/a?q=x) und [Hier](#erkenntnis)")
        self.assertEqual(check_brain.inspect_brain(self.target)["issues"], [])

    def test_filenames_with_spaces_are_a_hint(self):
        self.build()
        self.add_note(filename="Alter Titel (Import).md")
        report = check_brain.inspect_brain(self.target)
        self.assertEqual([h["path"] for h in report["hints"] if h["code"] == "filename"],
                         ["Wissen/Alter Titel (Import).md"])

    def test_link_case_mismatch_detected_on_all_systems(self):
        self.build()
        self.add_note(filename="Ziel.md")
        self.add_note(body="[Ziel](ziel.md)", register=False)
        issues = check_brain.inspect_brain(self.target)["issues"]
        self.assertTrue(any(x["code"] in {"link", "link_case"} for x in issues))

    def test_missing_fields_and_future_dates_detected(self):
        self.build()
        text = note().replace("description: Eine erfundene Erkenntnis für den Test.\n", "description: # leer\n")
        text = text.replace("sichtbarkeit: intern", "sichtbarkeit: # leer")
        text = text.replace("letzte-bereinigung: " + date.today().isoformat(), "letzte-bereinigung: 2999-01-01")
        self.add_note(text)
        issues = check_brain.inspect_brain(self.target)["issues"]
        self.assertTrue(any("description" in x["message"] for x in issues))
        self.assertTrue(any("sichtbarkeit" in x["message"] for x in issues))
        self.assertTrue(any("Datum ungültig" in x["message"] for x in issues))

    def test_review_queue_is_missing_then_oldest_then_name(self):
        self.build()
        older = (date.today() - timedelta(days=90)).isoformat()
        old = (date.today() - timedelta(days=30)).isoformat()
        self.add_note(note(reviewed=old), filename="B.md")
        self.add_note(note(reviewed=older), filename="A.md")
        self.add_note(note().replace("letzte-bereinigung: " + date.today().isoformat() + "\n", ""), filename="C.md")
        candidates = check_brain.inspect_brain(self.target)["review_candidates"]
        self.assertEqual([x["path"] for x in candidates], ["Wissen/C.md", "Wissen/A.md", "Wissen/B.md"])

    def test_colon_inside_yaml_comment_is_not_reported(self):
        self.assertEqual(check_brain.unquoted_colons(
            "---\ndescription:  # Hinweis: ein Satz\ntags: [a]  # Beispiel: [x, y]\n---\n"), [])
        self.assertEqual(check_brain.unquoted_colons(
            "---\ndescription: A: B  # Kommentar\n---\n"), ["description"])

    def test_non_utf8_file_is_reported_without_crash(self):
        self.build()
        (self.target / "Wissen/alt.md").write_bytes(b"\xff\xfeinvalid")
        self.assertIn("encoding", {x["code"] for x in check_brain.inspect_brain(self.target)["issues"]})

    def test_unquoted_colon_in_frontmatter_is_reported(self):
        self.build()
        self.add_note(note().replace("description: Eine", "description: Merke: eine"))
        messages = [i["message"] for i in check_brain.inspect_brain(self.target)["issues"]]
        self.assertIn("Wert mit ': ' in Anführungszeichen setzen: description", messages)
        self.add_note(note().replace("description: Eine erfundene Erkenntnis für den Test.",
                                     'description: "Merke: eine Erkenntnis."'), filename="Zwei.md")
        issues = check_brain.inspect_brain(self.target)["issues"]
        self.assertEqual([i["path"] for i in issues], ["Wissen/Erkenntnis.md"])

    def test_block_list_tags_are_accepted(self):
        self.build()
        self.add_note(note().replace("tags: [wissen]", "tags:\n  - wissen\n  - test"))
        self.assertEqual(check_brain.inspect_brain(self.target)["issues"], [])

    def test_broken_skill_utf8_is_reported(self):
        self.build()
        (self.target / ".agents/skills/brain-input/SKILL.md").write_bytes(b"\xff")
        self.assertTrue(check_brain.inspect_brain(self.target)["issues"])

    def test_cp1252_console_can_report_unicode_filenames(self):
        self.build()
        self.add_note(filename="Erkenntnis-\U0001f4da.md", body="[Fehlt](missing.md)", register=False)
        env = {**os.environ, "PYTHONIOENCODING": "cp1252"}
        result = subprocess.run([sys.executable, str(self.target / "Skripte/brain-check.py")],
                                capture_output=True, env=env)
        self.assertEqual(result.returncode, 1, result.stderr)

    def test_symlink_target_is_rejected(self):
        real = self.base / "Real"
        real.mkdir()
        try:
            self.target.symlink_to(real, target_is_directory=True)
        except OSError:
            self.skipTest("Symlinks ohne zusätzliche Rechte nicht verfügbar")
        with self.assertRaises(ValueError):
            self.build()
        self.assertEqual(list(real.iterdir()), [])

    def test_check_rejects_linked_content_without_reading_it(self):
        self.build()
        external = self.base / "external.md"
        external.write_text("PRIVATE", encoding="utf-8")
        linked = self.target / "Wissen/linked.md"
        try:
            linked.symlink_to(external)
        except OSError:
            self.skipTest("Symlinks ohne zusätzliche Rechte nicht verfügbar")
        report = check_brain.inspect_brain(self.target)
        self.assertIn("filesystem", {x["code"] for x in report["issues"]})
        self.assertNotIn("PRIVATE", json.dumps(report))

    def test_themes_create_one_map_each_and_are_closed(self):
        self.build(themes="ki,organisation")
        self.assertIn("KI.md", [p.name for p in (self.target / "MOCs").iterdir()])
        self.assertEqual([setup_brain.map_name(t) for t in ("it-sicherheit", "2fa", "ux", "recht")],
                         ["IT-Sicherheit", "2FA", "UX", "Recht"])
        self.assertTrue((self.target / "MOCs/Organisation.md").is_file())
        text = note().replace("themengebiet: allgemein", "themengebiet: kochen")
        self.add_note(text, register=False)
        messages = [x["message"] for x in check_brain.inspect_brain(self.target)["issues"]]
        self.assertTrue(any("nicht in brain.json" in m for m in messages))
        with self.assertRaises(ValueError):
            setup_brain.parse_themes("KI")

    def test_theme_list_in_agents_must_match_config(self):
        self.build(themes="ki,organisation")
        config = json.loads((self.target / "brain.json").read_text(encoding="utf-8"))
        config["themengebiete"].append("recht")
        (self.target / "brain.json").write_text(json.dumps(config), encoding="utf-8")
        (self.target / "MOCs/Recht.md").write_text(
            (self.target / "MOCs/Organisation.md").read_text(encoding="utf-8")
            .replace("organisation", "recht"), encoding="utf-8")
        messages = [x["message"] for x in check_brain.inspect_brain(self.target)["issues"]]
        self.assertIn("Themengebiet aus brain.json fehlt in der Liste: recht", messages)
        (self.target / "MOCs/Recht.md").unlink()
        agents = self.target / "AGENTS.md"
        agents.write_text(agents.read_text(encoding="utf-8").replace("`ki`", "`ki`, `recht`, `kochen`"),
                          encoding="utf-8")
        messages = [x["message"] for x in check_brain.inspect_brain(self.target)["issues"]]
        self.assertIn("Keine Themenlandkarte für Themengebiet aus brain.json: recht", messages)
        self.assertIn("Themengebiet aus AGENTS.md fehlt in themengebiete: kochen", messages)
        self.assertNotIn("Themengebiet aus brain.json fehlt in der Liste: recht", messages)

    def test_wikilinks_stray_notes_and_stale_pointers_are_reported(self):
        self.build()
        self.add_note(body="Siehe [[Andere Notiz]] und `[[im Code]]`.")
        (self.target / "Unbenannt.md").write_text("Notiz", encoding="utf-8")
        pointer = self.target / ".claude/skills/brain-optimieren/SKILL.md"
        pointer.write_text(pointer.read_text(encoding="utf-8").replace("description: ", "description: Alt. ", 1),
                           encoding="utf-8")
        report = check_brain.inspect_brain(self.target)
        codes = [x["code"] for x in report["issues"]]
        self.assertEqual(codes.count("wikilink"), 1)
        self.assertIn("description weicht von der Anleitung ab: Zeiger gleichziehen.",
                      [x["message"] for x in report["issues"]])
        self.assertEqual([h["path"] for h in report["hints"] if h["code"] == "stray"], ["Unbenannt.md"])

    def test_no_git_and_worktrees_are_rejected_together(self):
        with self.assertRaises(ValueError):
            self.build(worktrees=True, git=False)
        self.assertFalse(self.target.exists())

    def test_missing_git_identity_leaves_commit_to_the_agent(self):
        empty = self.base / "gitconfig"
        empty.write_text("", encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update({"GIT_CONFIG_GLOBAL": str(empty), "GIT_CONFIG_NOSYSTEM": "1"})
        with patch.dict(os.environ, env, clear=True):
            _, status = self.build()
        self.assertIn("keinen Namen", status)
        log = subprocess.run(["git", "-C", str(self.target), "log"], capture_output=True, text=True)
        self.assertNotEqual(log.returncode, 0)  # no commit with an invented identity

    def test_knowledge_note_missing_from_its_map_is_reported(self):
        self.build()
        self.add_note(register=False)
        self.assertIn("moc", {x["code"] for x in check_brain.inspect_brain(self.target)["issues"]})

    def test_checkboxes_and_links_in_backticks_are_reported(self):
        self.build()
        self.add_note(body="- [ ] noch erledigen\n\nSiehe `[Titel](Titel.md)`.\n\n```\n- [ ] Beispiel\n```")
        codes = [x["code"] for x in check_brain.inspect_brain(self.target)["issues"]]
        self.assertEqual(codes.count("todo"), 1)
        self.assertIn("link_backtick", codes)
        self.add_note(body="1. [ ] nummeriert\n+ [ ] mit Plus", filename="Zwei.md")
        codes = [x["code"] for x in check_brain.inspect_brain(self.target)["issues"]]
        self.assertEqual(codes.count("todo"), 2)

    def test_empty_tags_in_knowledge_note_are_reported(self):
        self.build()
        self.add_note(note().replace("tags: [wissen]", "tags: []"))
        messages = [x["message"] for x in check_brain.inspect_brain(self.target)["issues"]]
        self.assertIn("tags ist leer.", messages)

    def test_person_note_needs_confidential_visibility(self):
        self.build()
        person = ("---\ntags: [kontakt]\ntype: Person\ndescription: Erfundene Kollegin.\n"
                  "sichtbarkeit: intern\nletzte-bereinigung: " + date.today().isoformat() + "\n---\n\n# Erika\n")
        path = self.add_note(person, filename="Erika Beispiel.md", folder="Personen", register=False)
        self.assertTrue(any("vertraulich" in x["message"] for x in check_brain.inspect_brain(self.target)["issues"]))
        path.write_text(person.replace("sichtbarkeit: intern", "sichtbarkeit: vertraulich"), encoding="utf-8")
        self.assertEqual(check_brain.inspect_brain(self.target)["issues"], [])

    def test_created_field_is_optional_and_size_is_only_a_hint(self):
        self.build()
        self.add_note(note(body="x" * 10000).replace("erstellt: " + date.today().isoformat() + "\n", ""))
        report = check_brain.inspect_brain(self.target)
        self.assertEqual(report["issues"], [])
        self.assertEqual([h["code"] for h in report["hints"]], ["size"])

    def test_placeholders_are_rendered(self):
        self.build(tasks="Board Aufgaben", themes="ki")
        agents = (self.target / "AGENTS.md").read_text(encoding="utf-8")
        self.assertNotIn("{{", agents)
        self.assertIn("Board Aufgaben", agents)
        self.assertIn("`ki`", agents)
        self.assertNotIn("{{", (self.target / ".agents/rules/frontmatter.md").read_text(encoding="utf-8"))
        (self.target / "Wissen/Rest.md").write_text(note(body="{{wissen}}"), encoding="utf-8")
        self.assertIn("placeholder", {x["code"] for x in check_brain.inspect_brain(self.target)["issues"]})

    def test_empty_folders_survive_git(self):
        self.build()
        tracked = subprocess.run(["git", "-C", str(self.target), "ls-files"], capture_output=True, text=True).stdout
        for folder in ("Wissen", "Projekte", "Personen"):
            self.assertIn(folder + "/.gitkeep", tracked)

    def test_no_git_option(self):
        self.build(git=False)
        self.assertFalse((self.target / ".git").exists())

    def test_hook_mode_always_exits_zero(self):
        self.build()
        self.add_note(body="[Fehlt](fehlt.md)")
        result = subprocess.run([sys.executable, str(self.target / "Skripte/brain-check.py"), "--hook"],
                                capture_output=True, env={**os.environ, "PYTHONIOENCODING": "cp1252"})
        self.assertEqual(result.returncode, 0)
        # Hook output is UTF-8 even where the console encoding is cp1252 (Windows).
        self.assertIn("1 Befunde", result.stdout.decode("utf-8"))
        self.assertIn("fällig", result.stdout.decode("utf-8"))

    def anbinden(self, home, *args):
        return self.cli(self.target / "Skripte/brain-anbinden.py", "--home", home, *args)

    def test_anbinden_dry_run_apply_check_update_remove(self):
        self.build()
        home = self.base / "home"
        (home / ".claude/skills/brain-input").mkdir(parents=True)
        foreign = home / ".claude/skills/brain-input/SKILL.md"
        foreign.write_text("fremd", encoding="utf-8")
        (home / ".claude/CLAUDE.md").write_text("# Eigene Regeln\n", encoding="utf-8")
        result = self.anbinden(home, "--check")
        self.assertIn("Nicht global angebunden", result.stdout)
        result = self.anbinden(home)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Probelauf", result.stdout)
        self.assertFalse((home / ".claude/settings.json").exists())
        result = self.anbinden(home, "--apply", "--zugriff", "--ohne-auto-memory")
        # The foreign skill hides "ab ins Brain": everything else is bound, but not complete.
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("Unvollständig", result.stdout)
        self.assertEqual(foreign.read_text(encoding="utf-8"), "fremd")
        for name in check_brain.CORE_SKILLS:
            if name == "brain-input":
                continue  # foreign skill of the same name stays untouched
            pointer = (home / ".claude/skills" / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(self.target.as_posix() + "/.agents/skills/" + name, pointer)
            self.assertEqual(check_brain.metadata(pointer)["name"], name)
        self.assertFalse((home / ".claude/skills/brain-input/SKILL.md.vor-brain-anbindung").exists())
        claude_md = (home / ".claude/CLAUDE.md").read_text(encoding="utf-8")
        self.assertTrue(claude_md.startswith("# Eigene Regeln"))
        self.assertIn(self.target.as_posix(), claude_md)
        # The user's own file is backed up once before the first change.
        backup = home / ".claude/CLAUDE.md.vor-brain-anbindung"
        self.assertEqual(backup.read_text(encoding="utf-8"), "# Eigene Regeln\n")
        self.assertEqual([p.name for p in (home / ".claude").glob(".*brain-tmp")], [])
        settings = json.loads((home / ".claude/settings.json").read_text(encoding="utf-8"))
        self.assertEqual(settings["permissions"]["additionalDirectories"], [self.target.as_posix()])
        self.assertFalse(settings["autoMemoryEnabled"])
        result = self.anbinden(home, "--check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("unvollständig", result.stdout)
        foreign.unlink()  # the person resolves the conflict
        self.assertEqual(self.anbinden(home, "--apply").returncode, 0)
        self.assertEqual(self.anbinden(home, "--check").returncode, 0)
        # A changed description makes the binding stale until it is updated.
        source = self.target / ".agents/skills/brain-optimieren/SKILL.md"
        source.write_text(source.read_text(encoding="utf-8").replace("description: ", "description: Neu. ", 1), encoding="utf-8")
        self.assertEqual(self.anbinden(home, "--check").returncode, 1)
        self.assertEqual(self.anbinden(home, "--aktualisieren").returncode, 0)
        self.assertEqual(self.anbinden(home, "--check").returncode, 0)
        # Removing is a dry run unless --apply is given, and never combined with an update.
        self.assertNotEqual(self.anbinden(home, "--entfernen", "--aktualisieren").returncode, 0)
        self.assertIn("Probelauf", self.anbinden(home, "--entfernen").stdout)
        self.assertTrue((home / ".claude/skills/brain-optimieren/SKILL.md").exists())
        foreign.parent.mkdir(exist_ok=True)
        foreign.write_text("fremd", encoding="utf-8")
        result = self.anbinden(home, "--entfernen", "--apply", "--zugriff")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((home / ".claude/CLAUDE.md").read_text(encoding="utf-8"), "# Eigene Regeln\n")
        self.assertEqual(sorted(p.name for p in (home / ".claude/skills").iterdir()), ["brain-input"])
        self.assertEqual(backup.read_text(encoding="utf-8"), "# Eigene Regeln\n")
        self.assertEqual(foreign.read_text(encoding="utf-8"), "fremd")
        settings = json.loads((home / ".claude/settings.json").read_text(encoding="utf-8"))
        self.assertNotIn("permissions", settings)

    def test_remove_deletes_files_the_binding_created(self):
        self.build()
        home = self.base / "home"
        self.assertEqual(self.anbinden(home, "--apply", "--zugriff").returncode, 0)
        # Switching on worktrees rewrites settings.json: still no backup of our own file.
        config = json.loads((self.target / "brain.json").read_text(encoding="utf-8"))
        config["worktrees"] = True
        (self.target / "brain.json").write_text(json.dumps(config), encoding="utf-8")
        self.assertEqual(self.anbinden(home, "--aktualisieren", "--apply").returncode, 0)
        self.assertEqual(len(json.loads((home / ".claude/settings.json").read_text(encoding="utf-8"))
                             ["permissions"]["additionalDirectories"]), 2)
        self.assertFalse((home / ".claude/settings.json.vor-brain-anbindung").exists())
        result = self.anbinden(home, "--entfernen", "--apply", "--zugriff")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        # Nothing of the binding is left: no empty files, no backups. The folders stay,
        # they may have existed before.
        self.assertEqual(sorted(p.name for p in (home / ".claude").iterdir()), ["skills"])
        self.assertEqual(list((home / ".claude/skills").iterdir()), [])
        self.assertTrue((home / ".claude").is_dir())

    def test_remove_after_no_memory_leaves_only_that_setting_and_no_backup(self):
        self.build()
        home = self.base / "home"
        self.assertEqual(self.anbinden(home, "--apply", "--zugriff", "--ohne-auto-memory").returncode, 0)
        self.assertEqual(self.anbinden(home, "--entfernen", "--apply", "--zugriff").returncode, 0)
        settings = json.loads((home / ".claude/settings.json").read_text(encoding="utf-8"))
        self.assertEqual(settings, {"autoMemoryEnabled": False})  # documented: not reset
        self.assertFalse((home / ".claude/settings.json.vor-brain-anbindung").exists())

    def read_only(self, *paths):
        """chmod has no effect on Windows and for root: there the test cannot run."""
        if os.name == "nt" or (hasattr(os, "geteuid") and os.geteuid() == 0):
            self.skipTest("Schreibschutz per chmod hier nicht prüfbar")
        for path in paths:
            for item in [path, *path.rglob("*")]:
                item.chmod(item.stat().st_mode & ~0o222)
                self.addCleanup(item.chmod, item.stat().st_mode | 0o200)

    def test_read_only_config_writes_nothing_and_explains_sandbox(self):
        self.build()
        home = self.base / "home"
        self.assertEqual(self.anbinden(home, "--apply").returncode, 0)
        skill = self.target / ".agents/skills/brain-input/SKILL.md"
        skill.write_text(skill.read_text(encoding="utf-8").replace("description: ", "description: Neu. ", 1),
                         encoding="utf-8")
        before = {p: p.read_bytes() for p in (home / ".claude").rglob("*") if p.is_file()}
        self.read_only(home / ".claude")
        check = self.anbinden(home, "--check")
        self.assertEqual(check.returncode, 1)
        self.assertIn("Sandbox", check.stdout)
        result = self.anbinden(home, "--aktualisieren")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Nichts geschrieben", result.stderr)
        self.assertNotIn("Schreibe:", result.stdout)  # no output that looks like a write
        dry = self.anbinden(home, "--zugriff")
        self.assertEqual(dry.returncode, 0)
        self.assertIn("--apply würde abbrechen", dry.stdout)
        applied = self.anbinden(home, "--zugriff", "--apply")
        self.assertEqual(applied.returncode, 2)
        self.assertNotIn("Schreibe:", applied.stdout)
        self.assertEqual({p: p.read_bytes() for p in (home / ".claude").rglob("*") if p.is_file()}, before)

    def test_worktree_start_without_write_access_next_to_brain_changes_nothing(self):
        self.build(worktrees=True)
        (self.target / "Wissen/offen.md").write_text("offen", encoding="utf-8")
        self.read_only(self.base)
        result = self.cli(self.target / "Skripte/brain-worktree.py", "start", "s1")
        self.assertEqual(result.returncode, 2)
        self.assertIn("worktrees", result.stderr)
        status = subprocess.run(["git", "-C", str(self.target), "status", "--short"],
                                capture_output=True, text=True).stdout
        self.assertIn("?? Wissen/offen.md", status)  # nothing committed or stashed

    def test_second_brain_does_not_take_over_the_binding(self):
        self.build()
        home = self.base / "home"
        self.assertEqual(self.anbinden(home, "--apply").returncode, 0)
        other = self.base / "Zweites"
        setup_brain.build(other, "Zweites Brain zum Testen", themes="ki")
        before = (home / ".claude/CLAUDE.md").read_text(encoding="utf-8")
        result = self.cli(other / "Skripte/brain-anbinden.py", "--home", home, "--apply")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("Abschnitt gehört zum Brain unter", result.stdout)
        self.assertEqual((home / ".claude/CLAUDE.md").read_text(encoding="utf-8"), before)
        self.assertEqual(self.anbinden(home, "--check").returncode, 0)
        # Removing the other brain leaves the first one bound.
        self.assertEqual(self.cli(other / "Skripte/brain-anbinden.py", "--home", home,
                                  "--entfernen", "--apply").returncode, 0)
        self.assertEqual(self.anbinden(home, "--check").returncode, 0)

    def test_anbinden_grants_access_to_worktrees(self):
        self.build(worktrees=True)
        home = self.base / "home"
        self.assertEqual(self.anbinden(home, "--apply", "--zugriff").returncode, 0)
        dirs = json.loads((home / ".claude/settings.json").read_text(encoding="utf-8"))[
            "permissions"]["additionalDirectories"]
        self.assertEqual(dirs, [self.target.as_posix(),
                                (self.target.parent / (self.target.name + "-worktrees")).as_posix()])
        self.assertEqual(self.anbinden(home, "--entfernen", "--apply", "--zugriff").returncode, 0)
        # The binding created settings.json, so removing it leaves no file behind.
        self.assertFalse((home / ".claude/settings.json").exists())

    def test_check_notices_worktrees_switched_on_after_binding(self):
        # Bound with access first, worktrees switched on later: sessions in <Brain>-worktrees
        # would lack file access, so check must call the binding stale and update must fix it.
        self.build()
        home = self.base / "home"
        self.assertEqual(self.anbinden(home, "--apply", "--zugriff").returncode, 0)
        config_path = self.target / "brain.json"
        config = json.loads(config_path.read_text(encoding="utf-8"))
        config["worktrees"] = True
        config_path.write_text(json.dumps(config), encoding="utf-8")
        result = self.anbinden(home, "--check")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertEqual(self.anbinden(home, "--aktualisieren").returncode, 0)
        dirs = json.loads((home / ".claude/settings.json").read_text(encoding="utf-8"))[
            "permissions"]["additionalDirectories"]
        self.assertIn((self.target.parent / (self.target.name + "-worktrees")).as_posix(), dirs)
        self.assertEqual(self.anbinden(home, "--check").returncode, 0)

    def test_anbinden_skips_claude_md_that_is_not_utf8(self):
        # An old CLAUDE.md saved in a Windows code page must stay byte for byte, and the
        # rest of the binding must still happen instead of aborting with a codec error.
        self.build()
        home = self.base / "home"
        (home / ".claude").mkdir(parents=True)
        original = "# Eigene Regeln für mich\n".encode("cp1252")
        (home / ".claude/CLAUDE.md").write_bytes(original)
        result = self.anbinden(home, "--apply")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("UTF-8", result.stdout)
        self.assertIn("Unvollständig", result.stdout)
        self.assertEqual((home / ".claude/CLAUDE.md").read_bytes(), original)
        self.assertTrue((home / ".claude/skills/brain-input/SKILL.md").is_file())

    def test_anbinden_keeps_unreadable_settings(self):
        self.build()
        home = self.base / "home"
        (home / ".claude").mkdir(parents=True)
        (home / ".claude/settings.json").write_text("{kaputt", encoding="utf-8")
        result = self.anbinden(home, "--apply", "--zugriff")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("Unvollständig", result.stdout)
        self.assertEqual((home / ".claude/settings.json").read_text(encoding="utf-8"), "{kaputt")

    def test_anbinden_never_deletes_around_broken_markers(self):
        self.build()
        home = self.base / "home"
        (home / ".claude").mkdir(parents=True)
        claude_md = home / ".claude/CLAUDE.md"
        text = "Kopf\n<!-- second-brain:start -->\nalter Rest\n# NIE LOESCHEN\n"
        claude_md.write_text(text, encoding="utf-8")
        cp1252 = {**os.environ, "PYTHONIOENCODING": "cp1252"}  # like a Windows pipe
        for args in (("--apply",), ("--entfernen", "--apply")):
            result = self.cli(self.target / "Skripte/brain-anbinden.py", "--home", home, *args, env=cp1252)
            self.assertIn("Marken unvollständig", result.stdout)
            self.assertEqual(claude_md.read_text(encoding="utf-8"), text)

    def test_anbinden_keeps_bom_crlf_and_symlinks(self):
        self.build()
        home = self.base / "home"
        dotfiles = self.base / "dotfiles"
        (home / ".claude").mkdir(parents=True)
        dotfiles.mkdir()
        real = dotfiles / "CLAUDE.md"
        real.write_bytes(b"# Eigene Regeln\r\nZeile zwei\r\n")
        try:
            (home / ".claude/CLAUDE.md").symlink_to(real)
        except OSError:
            self.skipTest("Symlinks ohne zusätzliche Rechte nicht verfügbar")
        (home / ".claude/settings.json").write_bytes(b'\xef\xbb\xbf{"model": "x"}')
        result = self.anbinden(home, "--apply", "--zugriff")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((home / ".claude/CLAUDE.md").is_symlink())
        written = real.read_bytes()
        self.assertTrue(written.startswith(b"# Eigene Regeln\r\nZeile zwei\r\n"))
        self.assertNotIn(b"\n", written.replace(b"\r\n", b""))
        settings = json.loads((home / ".claude/settings.json").read_text(encoding="utf-8"))
        self.assertEqual(settings["model"], "x")
        self.assertEqual(settings["permissions"]["additionalDirectories"], [self.target.as_posix()])
        self.anbinden(home, "--entfernen", "--apply")
        self.assertEqual(real.read_bytes(), b"# Eigene Regeln\r\nZeile zwei\r\n")

    def test_anbinden_from_worktree_binds_main_copy_and_cleans_moved_brains(self):
        self.build(worktrees=True)
        home = self.base / "home"
        # A pointer left behind by a brain that no longer exists is replaced.
        stale = home / ".claude/skills/brain-bereinigen/SKILL.md"
        stale.parent.mkdir(parents=True)
        stale.write_text("<!-- second-brain-anbindung: " + (self.base / "Weg").as_posix() + " -->\n",
                         encoding="utf-8")
        worktree = Path(self.cli(self.target / "Skripte/brain-worktree.py", "start", "s1").stdout.strip())
        result = self.cli(worktree / "Skripte/brain-anbinden.py", "--home", home, "--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Hauptkopie", result.stdout)
        claude_md = (home / ".claude/CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("`" + self.target.as_posix() + "`", claude_md)
        self.assertNotIn("worktrees", claude_md)
        self.assertIn(self.target.as_posix(), stale.read_text(encoding="utf-8"))

    def test_anbinden_write_error_is_reported_not_crashed(self):
        self.build()
        home = self.base / "home"
        (home / ".claude/CLAUDE.md").mkdir(parents=True)  # a folder where a file belongs
        result = self.anbinden(home, "--apply")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Bereits geschrieben", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(list((home / ".claude").glob(".*brain-tmp")), [])

    def test_worktrees_merge_parallel_sessions(self):
        self.build(worktrees=True)
        script = self.target / "Skripte/brain-worktree.py"
        paths = []
        for slug in ("sitzung-a", "sitzung-b"):
            result = self.cli(script, "start", slug)
            self.assertEqual(result.returncode, 0, result.stderr)
            paths.append(Path(result.stdout.strip()))
        (paths[0] / "Wissen/A.md").write_text("A", encoding="utf-8")
        (paths[1] / "Wissen/B.md").write_text("B", encoding="utf-8")
        (self.target / "Projekte/Editor.md").write_text("vom Editor", encoding="utf-8")
        for slug in ("sitzung-a", "sitzung-b"):
            result = self.cli(script, "finish", slug, "-m", slug)
            self.assertEqual(result.returncode, 0, result.stderr)
        for name in ("Wissen/A.md", "Wissen/B.md", "Projekte/Editor.md"):
            self.assertTrue((self.target / name).is_file(), name)
        status = subprocess.run(["git", "-C", str(self.target), "status", "--porcelain"],
                                capture_output=True, text=True).stdout
        self.assertEqual(status, "")
        self.assertFalse(paths[0].exists())
        self.assertFalse(paths[0].parent.exists())  # no empty -worktrees folder left behind

    def git_out(self, *args):
        return subprocess.run(["git", "-C", str(self.target), *args], capture_output=True,
                              text=True, encoding="utf-8").stdout

    def test_hand_edit_conflict_stays_out_of_the_main_copy(self):
        # Without a remote: an uncommitted hand edit in the main copy that collides with the
        # session's change must surface as a conflict in the worktree, not leave the folder the
        # person edits in in an unfinished merge with conflict markers.
        self.build(worktrees=True)
        script = self.target / "Skripte/brain-worktree.py"
        path = Path(self.cli(script, "start", "sitzung").stdout.strip())
        (path / "Wissen/Gleich.md").write_text("Fassung der Session\n", encoding="utf-8")
        (self.target / "Wissen/Gleich.md").write_text("Fassung von Hand\n", encoding="utf-8")
        result = self.cli(script, "finish", "sitzung", "-m", "Session")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn(str(path), result.stderr)
        self.assertFalse((self.target / ".git/MERGE_HEAD").exists())
        self.assertEqual((self.target / "Wissen/Gleich.md").read_text(encoding="utf-8"),
                         "Fassung von Hand\n")
        self.assertEqual(self.git_out("status", "--porcelain"), "")
        # Resolve in the worktree as documented, then finish again.
        (path / "Wissen/Gleich.md").write_text("Fassung von Hand\nFassung der Session\n",
                                               encoding="utf-8")
        subprocess.run(["git", "-C", str(path), "commit", "-qam", "gelöst"], check=True)
        result = self.cli(script, "finish", "sitzung")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Fassung der Session", (self.target / "Wissen/Gleich.md").read_text(encoding="utf-8"))
        self.assertFalse(path.exists())

    def test_start_never_hands_out_the_same_worktree_twice(self):
        self.build(worktrees=True)
        script = self.target / "Skripte/brain-worktree.py"
        first = self.cli(script, "start", "brain-input-1211")
        self.assertEqual(first.returncode, 0, first.stderr)
        path = Path(first.stdout.strip())
        (path / "Wissen/Halb.md").write_text("halbfertig", encoding="utf-8")
        second = self.cli(script, "start", "brain-input-1211")
        self.assertEqual(second.returncode, 1)
        self.assertIn("gibt es schon", second.stderr)
        self.assertEqual(second.stdout, "")
        self.assertTrue((path / "Wissen/Halb.md").exists())

    def test_finish_refuses_a_folder_that_is_no_session_worktree(self):
        self.build(worktrees=True)
        script = self.target / "Skripte/brain-worktree.py"
        (self.target / "Wissen/Offen.md").write_text("von Hand", encoding="utf-8")
        head = self.git_out("rev-parse", "HEAD")
        result = self.cli(script, "finish", self.target / "Wissen", "-m", "falsch")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("Kein Session-Worktree", result.stderr)
        self.assertEqual(self.git_out("rev-parse", "HEAD"), head)

    def test_target_inside_kit_in_other_letter_case_is_rejected(self):
        variant = Path(str(ROOT).swapcase())
        if not variant.exists():
            self.skipTest("Dateisystem unterscheidet Groß-/Kleinschreibung")
        target = variant / "not-created-by-test"
        with self.assertRaisesRegex(ValueError, "außerhalb"):
            setup_brain.build(target, "Test")
        self.assertFalse((ROOT / "not-created-by-test").exists())

    def test_failing_git_reports_cause_and_next_step(self):
        # On a fresh Mac, git exists only as a stub until the command line tools are installed.
        if os.name == "nt":
            self.skipTest("Shell-Skript als Git-Ersatz nur unter macOS und Linux")
        fake = self.base / "fakebin"
        fake.mkdir()
        (fake / "git").write_text("#!/bin/sh\necho 'xcrun: error: invalid active developer path' >&2\n"
                                  "exit 1\n", encoding="utf-8")
        (fake / "git").chmod(0o755)
        with patch.dict(os.environ, {"PATH": str(fake) + os.pathsep + os.environ["PATH"]}):
            _, status = self.build()
        self.assertIn("xcrun", status)
        self.assertIn("git --version", status)

    def test_git_identity_from_environment_is_used(self):
        empty = self.base / "gitconfig"
        empty.write_text("", encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update({"GIT_CONFIG_GLOBAL": str(empty), "GIT_CONFIG_NOSYSTEM": "1",
                    "GIT_AUTHOR_NAME": "Erika", "GIT_AUTHOR_EMAIL": "erika@example.invalid",
                    "GIT_COMMITTER_NAME": "Erika", "GIT_COMMITTER_EMAIL": "erika@example.invalid"})
        with patch.dict(os.environ, env, clear=True):
            _, status = self.build()
        self.assertIn("mit erstem Commit", status)
        self.assertIn("Erika", self.git_out("log", "-1", "--format=%an"))

    def test_unquoted_colon_in_skill_description_is_reported(self):
        self.build()
        for path in (self.target / ".agents/skills/brain-bereinigen/SKILL.md",
                     self.target / ".claude/skills/brain-bereinigen/SKILL.md"):
            text = path.read_text(encoding="utf-8")
            path.write_text(text.replace("Auslösen bei", "Auslösen bei: "), encoding="utf-8")
        messages = [x["message"] for x in check_brain.inspect_brain(self.target)["issues"]]
        self.assertIn("Wert mit ': ' in Anführungszeichen setzen: description", messages)


if __name__ == "__main__":
    unittest.main()
