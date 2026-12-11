#!/usr/bin/env python3
"""Create a new brain from this kit without changing existing content."""

import argparse
from datetime import date
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import sys

if sys.version_info < (3, 10):
    sys.exit("Python 3.10 oder neuer nötig, gefunden: " + sys.version.split()[0]
             + ". Neue Version: https://www.python.org/downloads/")

sys.dont_write_bytecode = True  # keep the kit folder unchanged, no __pycache__
from check_brain import utf8_output, SCHEMA_VERSION, THEME_RE, VERSION, inspect_brain, is_link, validate_config

KIT_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = {"check_brain.py": "brain-check.py", "brain_anbinden.py": "brain-anbinden.py",
           "brain_worktree.py": "brain-worktree.py"}
NO_TASKS = "kein angebundenes Aufgabensystem (Aufgaben im Chat nennen)"


def parse_themes(value):
    themes = [t.strip() for t in value.split(",") if t.strip()]
    if not themes or len(themes) > 20:
        raise ValueError("Zwischen 1 und 20 Themengebiete angeben, durch Komma getrennt.")
    for theme in themes:
        if not THEME_RE.fullmatch(theme):
            raise ValueError("Themengebiet nur aus Kleinbuchstaben a-z, Ziffern und Bindestrich, "
                             "Umlaute umschreiben (förderung -> foerderung): " + theme)
    if len(set(themes)) != len(themes):
        raise ValueError("Themengebiete doppelt angegeben.")
    return themes


def inside_kit(target):
    """Also catches a different letter case on macOS and Windows, where resolve() keeps it."""
    for folder in (target, *target.parents):
        try:
            if folder == KIT_ROOT or os.path.samefile(folder, KIT_ROOT):
                return True
        except OSError:
            continue  # not created yet
    return False


def map_name(theme):
    """ki -> KI, it-sicherheit -> IT-Sicherheit, 2fa -> 2FA, organisation -> Organisation."""
    return "-".join(part.upper() if len(part) <= 2 or any(c.isdigit() for c in part)
                    else part.capitalize() for part in theme.split("-"))


def render(stage, values):
    for path in stage.rglob("*.md"):
        if path.is_relative_to(stage / "Vorlagen"):
            continue
        text = path.read_text(encoding="utf-8")
        for key, value in values.items():
            text = text.replace("{{" + key + "}}", value)
        path.write_text(text, encoding="utf-8", newline="\n")


def init_git(target):
    """Local repository with a first commit. Never adds a remote."""
    def git(*args):
        return subprocess.run(["git", "-C", str(target), *args], capture_output=True, text=True)
    try:
        result = git("init", "-q")
        if result.returncode != 0:
            return ("Git-Repository konnte nicht angelegt werden: " + (result.stderr or result.stdout).strip()
                    + ". Das Brain ist angelegt. Git mit git --version prüfen (auf dem Mac bietet das die "
                    "Installation der Befehlszeilenwerkzeuge an), dann im Brain git init und einen ersten "
                    "Commit nachholen.")
    except OSError:
        return "Git ist nicht installiert. Das Brain funktioniert, aber ohne Versionsverlauf."
    git("symbolic-ref", "HEAD", "refs/heads/main")
    git("add", "-A")
    # useConfigOnly: no identity invented from login and host name; config or GIT_* variables count.
    result = git("-c", "user.useConfigOnly=true", "commit", "-q", "-m",
                 "Brain aus dem Starter Kit " + VERSION + " angelegt")
    if result.returncode != 0 and git("rev-parse", "-q", "--verify", "HEAD").returncode != 0 \
            and ("user.name" in result.stderr or "user.email" in result.stderr
                 or "identity" in result.stderr.lower()):
        return ("Git-Repository angelegt, aber noch ohne ersten Commit: Git kennt keinen Namen "
                "oder keine E-Mail für Commits. Beides nur für dieses Brain setzen "
                "(git -C <Brain> config user.name/user.email), dann committen.")
    if result.returncode != 0:
        return ("Git-Repository angelegt, erster Commit fehlgeschlagen (Git-Name und -E-Mail "
                "einrichten, dann committen): " + (result.stderr or result.stdout).strip())
    return "Lokales Git-Repository mit erstem Commit angelegt, kein Remote."


def build(target, purpose, context="personal", knowledge="Wissen", projects="Projekte", maps="MOCs",
          people="Personen", themes="allgemein", tasks=NO_TASKS, worktrees=False, git=True):
    target = Path(target).expanduser().absolute()
    if is_link(target):
        raise ValueError("Ziel ist ein symbolischer Verweis oder eine Junction. Wähle einen "
                         "normalen neuen Ordner, z. B. ~/MeinBrain.")
    target = target.resolve()
    if inside_kit(target) or KIT_ROOT.is_relative_to(target):
        raise ValueError("Ziel muss außerhalb des Kits liegen.")
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        raise ValueError("Ziel muss ein neuer oder leerer Ordner sein.")
    purpose = " ".join(purpose.split())
    if not purpose or len(purpose) > 2000:
        raise ValueError("Zweck muss zwischen 1 und 2000 Zeichen lang sein.")
    tasks = " ".join((tasks or NO_TASKS).split())
    if "{{" in purpose:
        raise ValueError("Zweck darf keine doppelten geschweiften Klammern enthalten.")
    if len(tasks) > 300 or "{{" in tasks:
        raise ValueError("Angabe zum Aufgabensystem zu lang oder ungültig.")
    if worktrees and not git:
        raise ValueError("--worktrees braucht Git und passt nicht zu --no-git.")
    theme_list = parse_themes(themes) if isinstance(themes, str) else list(themes)
    config = validate_config({
        "schema_version": SCHEMA_VERSION, "kit_version": VERSION, "context": context,
        "default_visibility": "intern",
        "folders": {"knowledge": knowledge, "projects": projects, "maps": maps, "people": people},
        "themengebiete": theme_list, "worktrees": bool(worktrees),
    })
    target.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".brain-setup-", dir=target.parent)).resolve()
    # Cleanup below is restricted to this newly allocated staging directory.
    if stage.parent != target.parent or not stage.name.startswith(".brain-setup-"):
        raise ValueError("Unerwarteter temporärer Pfad.")
    try:
        shutil.copytree(KIT_ROOT / "template", stage, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        (stage / "Skripte").mkdir()
        for source, name in SCRIPTS.items():
            shutil.copyfile(KIT_ROOT / "scripts" / source, stage / "Skripte" / name)
        (stage / "brain.json").write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n",
                                          encoding="utf-8", newline="\n")
        for folder in config["folders"].values():
            (stage / folder).mkdir(parents=True)
            # Git tracks no empty folders; worktrees and clones would miss them.
            (stage / folder / ".gitkeep").write_text("", encoding="utf-8")
        today = date.today().isoformat()
        profile = stage / ".agents" / "knowledge" / "profil.md"
        profile.parent.mkdir(parents=True, exist_ok=True)
        profile.write_text(
            "---\ntype: Referenz\ndescription: Zweck und Nutzung dieses Brains.\n"
            "sichtbarkeit: vertraulich\nletzte-bereinigung: " + today + "\n---\n\n"
            "# Nutzung dieses Brains\n\nZweck: " + purpose + "\n\nNutzung: "
            + ("gemeinsam im Team. Keine privaten Profile oder persönlichen Bewertungen."
               if context == "team" else "persönlich.")
            + "\n\nNur Angaben ergänzen, die die Arbeit mit dem Brain verbessern, etwa typische "
              "Aufgaben, Arbeitsumfeld oder bevorzugte Werkzeuge.\n",
            encoding="utf-8", newline="\n")
        for theme in theme_list:
            (stage / maps / (map_name(theme) + ".md")).write_text(
                "---\ntags: [moc]\nthemengebiet: " + theme + "\ntype: MOC\n"
                "description: Themenlandkarte für " + map_name(theme) + ".\nsichtbarkeit: intern\n"
                "letzte-bereinigung: " + today + "\n---\n\n# " + map_name(theme)
                + "\n\nHier stehen die Wissensnotizen dieses Themengebiets, jeweils mit einem "
                "Halbsatz, warum man sie öffnet.\n",
                encoding="utf-8", newline="\n")
        render(stage, {
            "wissen": knowledge, "projekte": projects, "mocs": maps, "personen": people,
            "themen": ", ".join("`" + t + "`" for t in theme_list), "aufgaben": tasks,
            "heute": today,
        })
        report = inspect_brain(stage)
        if report["issues"]:
            raise ValueError("Vorlage besteht den Check nicht: " + json.dumps(report["issues"], ensure_ascii=True))
        # rmdir refuses nonempty directories, including contents created concurrently.
        if target.exists():
            target.rmdir()
        stage.rename(target)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    git_status = init_git(target) if git else "Kein Git-Repository angelegt (--no-git)."
    return target, git_status


def main(argv=None):
    utf8_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--purpose", required=True)
    parser.add_argument("--context", choices=("personal", "team"), default="personal")
    parser.add_argument("--themes", default="allgemein",
                        help="Themengebiete, durch Komma getrennt, z. B. ki,organisation")
    parser.add_argument("--tasks", default=NO_TASKS,
                        help="Wo Aufgaben hingehören, z. B. 'Liste Aufgaben in meiner Aufgaben-App'")
    parser.add_argument("--worktrees", action="store_true",
                        help="Parallele Sessions arbeiten in eigenen Git-Worktrees")
    parser.add_argument("--no-git", action="store_true")
    parser.add_argument("--knowledge-folder", default="Wissen")
    parser.add_argument("--projects-folder", default="Projekte")
    parser.add_argument("--maps-folder", default="MOCs")
    parser.add_argument("--people-folder", default="Personen")
    args = parser.parse_args(argv)
    try:
        result, git_status = build(args.target, args.purpose, args.context, args.knowledge_folder,
                                   args.projects_folder, args.maps_folder, args.people_folder,
                                   args.themes, args.tasks, args.worktrees, not args.no_git)
    except (ValueError, OSError) as exc:
        print("Setup abgebrochen: " + str(exc), file=sys.stderr)
        return 2
    print("Brain angelegt: " + str(result))
    print("Mechanischer Check bestanden. Keine globale Konfiguration geändert.")
    print(git_status)
    return 0


if __name__ == "__main__":
    sys.exit(main())
