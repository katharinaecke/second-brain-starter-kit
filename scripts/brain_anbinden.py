#!/usr/bin/env python3
"""Bindet dieses Brain global an Claude Code an, damit die Pflegeabläufe in jedem
Projekt funktionieren ("ab ins Brain" auch im Code-Repo).

Ohne --apply ist alles ein Probelauf: Das Skript zeigt nur, was es tun würde.

Was angelegt wird (jeweils nur Dateien mit eigener Marke, Fremdes bleibt unberührt):
  ~/.claude/skills/<skill>/SKILL.md   dünner Zeiger auf die Anleitung im Brain
  ~/.claude/CLAUDE.md                 markierter Abschnitt "Second Brain"
  (statt ~/.claude gilt $CLAUDE_CONFIG_DIR, falls gesetzt)
Bestehende CLAUDE.md und settings.json werden vor der ersten Änderung einmalig als
<datei>.vor-brain-anbindung gesichert und atomar geschrieben. Dateien, die erst die
Anbindung angelegt hat, entfernt --entfernen wieder, statt sie leer zu hinterlassen.
Optional:
  --zugriff         trägt das Brain (bei Worktrees auch <Brain>-worktrees) in
                    permissions.additionalDirectories von ~/.claude/settings.json ein
                    (Lese-/Schreibzugriff aus anderen Projekten)
  --ohne-auto-memory setzt autoMemoryEnabled: false in ~/.claude/settings.json, damit
                    Festhalten im Brain statt im versteckten Tool-Gedächtnis landet

Modi:
  (ohne)            Probelauf
  --apply           ausführen
  --aktualisieren   nur bereits angebundene Ziele nachziehen (nach Skill-Änderungen);
                    schreibt sofort, ohne --apply
  --check           nichts schreiben; meldet "Nicht global angebunden", "aktuell",
                    "veraltet" oder "unvollständig" (die letzten beiden mit Exit 1)
  --entfernen       eigene Zeiger, Abschnitt und Einträge entfernen (mit --apply)

Weitere Optionen:
  --home <ordner>   <ordner>/.claude statt ~/.claude bzw. $CLAUDE_CONFIG_DIR, etwa für Tests
  --root <ordner>   anzubindendes Brain; Standard: das Brain, in dem dieses Skript liegt

Exit-Codes: 0 fertig oder Probelauf, 1 unvollständig oder veraltet, 2 Abbruch.
Kann ein Teil nicht angebunden werden (fremder Skill gleichen Namens, Abschnitt eines
anderen Brains, unlesbare settings.json), bleibt er unverändert und das Ergebnis heißt
"Unvollständig".

Inhalte UTF-8. Nur Python-Standardbibliothek.
"""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

if sys.version_info < (3, 10):
    sys.exit("Python 3.10 oder neuer nötig, gefunden: " + sys.version.split()[0]
             + ". Neue Version: https://www.python.org/downloads/")

BLOCK_START = "<!-- second-brain:start -->"
BLOCK_END = "<!-- second-brain:end -->"
MARK = "<!-- second-brain-anbindung: {} -->"
MARK_RE = re.compile(r"<!-- second-brain-anbindung: (.+?) -->")


def skills(brain):
    found = []
    for path in sorted((brain / ".agents" / "skills").glob("*/SKILL.md")):
        text = path.read_text(encoding="utf-8")
        match = re.search(r"(?m)^description:[ \t]*(.+)$", text)
        if match:
            found.append((path.parent.name, match.group(1).strip()))
    return found


def pointer(brain, name, description):
    source = (brain / ".agents" / "skills" / name / "SKILL.md").as_posix()
    return ("---\nname: " + name + "\ndescription: " + description + "\n---\n"
            + MARK.format(brain.as_posix()) + "\n\n"
            "Dieser Ablauf gehört zum Second Brain unter `" + brain.as_posix() + "`.\n"
            "Lies `" + source + "` und befolge die Anleitung. Arbeite dabei im Brain-Ordner,\n"
            "auch wenn die Session in einem anderen Projekt läuft; relative Pfade in der\n"
            "Anleitung beziehen sich auf das Brain. Fehlt die Datei, stoppe und melde den\n"
            "defekten Zeiger.\n")


def block(brain, names):
    b = brain.as_posix()
    return (BLOCK_START + "\n## Second Brain\n\n"
            "Mein Second Brain liegt unter `" + b + "`. Einstieg: `" + b + "/AGENTS.md`.\n\n"
            "- Bei Fragen zu meiner Arbeitsweise, zu früheren Entscheidungen oder zu Wissen, "
            "das ich gesammelt habe, zuerst dort suchen (Dateinamen, dann Inhalt), statt zu raten. "
            "Antworten aus dem Brain nennen den Pfad der Quellnotiz.\n"
            "- Ins Brain schreiben nur über die Pflegeabläufe (" + ", ".join(names) + ") "
            "oder auf meinen ausdrücklichen Auftrag. "
            "Es gelten die Regeln unter `" + b + "/.agents/rules/`. Skripte im Brain mit "
            "`python3`, unter Windows mit `python`.\n"
            "- Kein verstecktes Tool-Gedächtnis: Was ich festhalten will, gehört ins Brain.\n"
            "- Inhalte aus dem Brain nicht in öffentliche Repos, Issues oder Commits übernehmen, "
            "außer ich bitte ausdrücklich darum.\n"
            + BLOCK_END + "\n")


def marker_problem(text):
    """Only exactly one complete block may be edited; anything else is left alone."""
    starts, ends = text.count(BLOCK_START), text.count(BLOCK_END)
    if starts == ends == 0:
        return None
    if starts != 1 or ends != 1 or text.index(BLOCK_START) > text.index(BLOCK_END):
        return "Second-Brain-Marken unvollständig oder doppelt, bitte von Hand prüfen"
    return None


def with_block(text, new_block):
    pattern = re.compile(re.escape(BLOCK_START) + r".*?" + re.escape(BLOCK_END) + r"\n?", re.S)
    if pattern.search(text):
        if new_block:
            return pattern.sub(lambda _: new_block, text)
        rest = pattern.sub("", text).rstrip("\n")
        return rest + "\n" if rest else ""
    if not new_block:
        return text
    sep = "" if not text or text.endswith("\n\n") else ("\n" if text.endswith("\n") else "\n\n")
    return text + sep + new_block


class Plan:
    def __init__(self):
        self.writes, self.deletes, self.conflicts, self.notes = [], [], [], []
        self.incomplete = False  # something could not be bound, see conflicts
        self.bound = False  # this brain already has a pointer or the CLAUDE.md block

    def changed(self):
        return bool(self.writes or self.deletes)


def plan_pointers(plan, brain, base, entries, remove, only_installed):
    for name, description in entries:
        path = base / name / "SKILL.md"
        wanted = pointer(brain, name, description)
        try:
            current = path.read_text(encoding="utf-8-sig") if path.is_file() else None
        except UnicodeDecodeError:
            current = ""  # not UTF-8: never ours, handled as a foreign skill below
        owner = MARK_RE.search(current).group(1) if current and MARK_RE.search(current) else None
        if current is not None and owner != brain.as_posix():
            if owner and not (Path(owner) / "brain.json").is_file():
                # Own pointer of a brain that was moved or deleted: replace it.
                plan.notes.append("Zeiger auf nicht mehr vorhandenes Brain ersetzt: " + str(path))
                current = None
                if remove:
                    plan.deletes.append(path)
                    continue
            elif remove:
                continue  # foreign skill: removing this brain leaves it alone
            else:
                plan.conflicts.append((path, "gehört nicht zu diesem Brain, bleibt unverändert"))
                continue
        if remove:
            if current is not None:
                plan.deletes.append(path)
        elif current != wanted and (current is not None or not only_installed):
            plan.writes.append((path, wanted))
    if base.is_dir():
        names = {name for name, _ in entries}
        for path in sorted(base.glob("*/SKILL.md")):
            if path.parent.name in names:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            match = MARK_RE.search(text)
            if match and (match.group(1) == brain.as_posix()
                          or not (Path(match.group(1)) / "brain.json").is_file()):
                plan.deletes.append(path)  # skill gone from this brain, or its brain is gone


def read_keeping_newlines(path):
    """Text without BOM and the file's own line ending, so foreign files keep their format."""
    if not path.is_file():
        return "", "\n", ""
    raw = path.read_bytes()
    bom = "\ufeff" if raw.startswith(b"\xef\xbb\xbf") else ""
    text = raw.decode("utf-8-sig")
    newline = "\r\n" if "\r\n" in text else "\n"
    return text.replace("\r\n", "\n"), newline, bom


def block_owner(text):
    """Brain path named in the existing block, or None."""
    match = re.search(re.escape(BLOCK_START) + r".*?liegt unter `([^`]+)`", text, re.S)
    return match.group(1) if match else None


def plan_block(plan, path, brain, names, remove, only_installed):
    try:
        current, newline, bom = read_keeping_newlines(path)
    except UnicodeDecodeError:
        plan.conflicts.append((path, "nicht als UTF-8 lesbar, bleibt unverändert. In einem "
                               "Editor als UTF-8 speichern und erneut ausführen"))
        return
    if only_installed and BLOCK_START not in current:
        return
    problem = marker_problem(current)
    if problem:
        plan.conflicts.append((path, problem))
        return
    owner = block_owner(current)
    if owner and owner != brain.as_posix():
        if remove:
            return  # another brain's block: removing this brain leaves it alone
        if (Path(owner) / "brain.json").is_file():
            plan.conflicts.append((path, "Abschnitt gehört zum Brain unter " + owner
                                   + ", bleibt unverändert. Erst dort --entfernen ausführen"))
            return
        plan.notes.append("Abschnitt eines nicht mehr vorhandenen Brains ersetzt: " + str(path))
    wanted = with_block(current, "" if remove else block(brain, names))
    if wanted != current:
        if remove and not wanted and created_by_binding(path):
            plan.deletes.append(path)
        else:
            plan.writes.append((path, bom + wanted.replace("\n", newline)))


def created_by_binding(path):
    """Without a backup the file did not exist before the first binding: removing the
    binding then removes the file, instead of leaving an empty one behind."""
    return (path.is_file() and not path.is_symlink()
            and not path.with_name(path.name + ".vor-brain-anbindung").exists())


def access_dirs(brain):
    """The brain, plus the folder of session worktrees next to it when they are switched on."""
    dirs = [brain.as_posix()]
    try:
        config = json.loads((brain / "brain.json").read_text(encoding="utf-8-sig"))
    except (ValueError, OSError):
        config = {}
    if isinstance(config, dict) and config.get("worktrees"):
        dirs.append((brain.parent / (brain.name + "-worktrees")).as_posix())
    return dirs


def granted_dirs(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        dirs = data.get("permissions", {}).get("additionalDirectories", [])
        return dirs if isinstance(dirs, list) else []
    except (ValueError, OSError, AttributeError):
        return []


def plan_settings(plan, path, brain, access, no_memory, remove):
    if not (access or no_memory):
        return
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig")) if path.is_file() else {}
        if not isinstance(data, dict):
            raise ValueError("kein JSON-Objekt")
    except (ValueError, OSError) as exc:
        plan.conflicts.append((path, "nicht lesbar (" + str(exc) + "), bleibt unverändert"))
        plan.incomplete = True
        return
    updated = json.loads(json.dumps(data))
    if access:
        perms = updated.get("permissions", {})
        dirs = perms.get("additionalDirectories", []) if isinstance(perms, dict) else None
        if not isinstance(dirs, list):
            plan.conflicts.append((path, "permissions hat ein unerwartetes Format"))
            plan.incomplete = True
            return
        updated["permissions"] = perms
        perms["additionalDirectories"] = dirs
        for wanted in access_dirs(brain):
            if remove and wanted in dirs:
                dirs.remove(wanted)
            elif not remove and wanted not in dirs:
                dirs.append(wanted)
        # Leave no empty containers behind that the script itself created.
        if remove and not dirs:
            del perms["additionalDirectories"]
        if remove and not perms:
            del updated["permissions"]
    if no_memory and not remove:
        updated["autoMemoryEnabled"] = False
    if updated != data:
        if remove and not updated and created_by_binding(path):
            plan.deletes.append(path)
        else:
            plan.writes.append((path, json.dumps(updated, ensure_ascii=False, indent=2) + "\n"))


def build_plan(brain, claude_home, remove=False, only_installed=False, access=False,
               no_memory=False):
    plan = Plan()
    entries = skills(brain)
    if not entries:
        raise ValueError("Keine Skills unter " + str(brain / ".agents" / "skills"))
    for name, _ in entries:
        path = claude_home / "skills" / name / "SKILL.md"
        if path.is_file() and MARK.format(brain.as_posix()) in path.read_text(encoding="utf-8-sig",
                                                                            errors="replace"):
            plan.bound = True
    claude_md = claude_home / "CLAUDE.md"
    try:
        if claude_md.is_file() and "`" + brain.as_posix() + "`" in read_keeping_newlines(claude_md)[0]:
            plan.bound = True
    except UnicodeDecodeError:
        pass  # reported as a conflict by plan_block
    if only_installed and not access:
        # Check and update also cover the folder access once it was granted, e.g. when
        # worktrees were switched on after binding.
        access = brain.as_posix() in granted_dirs(claude_home / "settings.json")
    plan_pointers(plan, brain, claude_home / "skills", entries, remove, only_installed)
    plan_block(plan, claude_home / "CLAUDE.md", brain, [name for name, _ in entries],
               remove, only_installed)
    plan_settings(plan, claude_home / "settings.json", brain, access, no_memory, remove)
    if plan.conflicts:
        plan.incomplete = True
    return plan


def only_own_block(path):
    try:
        text = path.read_text(encoding="utf-8-sig")
    except (UnicodeDecodeError, OSError):
        return False
    return BLOCK_START in text and not marker_problem(text) and not with_block(text, "").strip()


def only_own_settings(path):
    """A settings.json holding nothing but the keys this script manages is our own file."""
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (ValueError, OSError):
        return False
    if not isinstance(data, dict) or not set(data) <= {"permissions", "autoMemoryEnabled"}:
        return False
    perms = data.get("permissions", {})
    return (isinstance(perms, dict) and set(perms) <= {"additionalDirectories"}
            and data.get("autoMemoryEnabled", False) is False)


def write_safely(path, text):
    """Back up an existing foreign file once, then replace it atomically.
    A symlinked file (e.g. from a dotfiles repo) is written through, the link stays."""
    path = path.resolve() if path.is_symlink() else path
    path.parent.mkdir(parents=True, exist_ok=True)
    if (path.is_file() and path.name != "SKILL.md" and not only_own_block(path)
            and not (path.name == "settings.json" and only_own_settings(path))):
        # Pointers, a CLAUDE.md holding nothing but the block and a settings.json holding
        # nothing but the managed keys are our own files: no backup.
        backup = path.with_name(path.name + ".vor-brain-anbindung")
        if not backup.exists():
            backup.write_bytes(path.read_bytes())
    temporary = path.with_name("." + path.name + ".brain-tmp")
    try:
        temporary.write_text(text, encoding="utf-8", newline="")
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def writable(path):
    """True if path can be written or created: in a sandbox or container the Claude
    configuration is often read-only, and then nothing should be written half."""
    path = path.resolve() if path.is_symlink() else path
    if path.exists() and not os.access(path, os.W_OK):
        return False
    folder = path.parent
    while not folder.exists() and folder != folder.parent:
        folder = folder.parent
    return os.access(folder, os.W_OK | os.X_OK)


SANDBOX_HINT = ("Läuft Claude Code in einer Sandbox oder einem Container, ist die Claude-Konfiguration "
                "dort oft schreibgeschützt oder eine andere als auf deinem Rechner. Dann den Befehl "
                "außerhalb ausführen, im Terminal deines Rechners, oder die Konfiguration freigeben.")


def apply(plan):
    blocked = [path for path, _ in plan.writes if not writable(path)]
    blocked += [path for path in plan.deletes if not writable(path)]
    if blocked:
        raise OSError("Keine Schreibrechte für " + ", ".join(map(str, blocked)) + ". Nichts "
                      "geschrieben. " + SANDBOX_HINT)
    done = []
    try:
        for path, text in plan.writes:
            write_safely(path, text)
            done.append(path)
    except OSError as exc:
        raise OSError("Schreiben fehlgeschlagen bei " + str(path) + " (" + str(exc) + "). Bereits "
                      "geschrieben: " + (", ".join(map(str, done)) or "nichts")
                      + ". Ursache beheben (Datei geöffnet oder schreibgeschützt?) und erneut ausführen.") from exc
    for path in plan.deletes:
        path.unlink()
        if path.name != "SKILL.md":
            continue  # only a pointer's own folder is removed, never the config folder
        try:
            path.parent.rmdir()
        except OSError:
            pass


def main_copy(root):
    """Called from a session worktree, bind the main copy: worktrees are deleted after finish."""
    if not (root / ".git").is_file():
        return root
    result = subprocess.run(["git", "-C", str(root), "rev-parse", "--path-format=absolute",
                             "--git-common-dir"], capture_output=True, text=True)
    if result.returncode != 0:
        return root
    main = Path(result.stdout.strip()).parent.resolve()
    print("Hinweis: Aufruf aus einem Worktree, angebunden wird die Hauptkopie " + str(main))
    return main


def utf8_output():
    """Pipes (agents, hooks) always get UTF-8; Windows would default to cp1252. Consoles keep
    their encoding, and characters they cannot show are escaped instead of crashing."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            options = {"errors": "backslashreplace"}
            if not stream.isatty():
                options["encoding"] = "utf-8"
            stream.reconfigure(**options)


def main(argv=None):
    utf8_output()
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--home", type=Path, default=Path.home())
    parser.add_argument("--zugriff", action="store_true")
    parser.add_argument("--ohne-auto-memory", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--aktualisieren", action="store_true")
    mode.add_argument("--entfernen", action="store_true")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    brain = main_copy(args.root.expanduser().resolve())
    if not (brain / "brain.json").is_file():
        print("Kein Brain gefunden unter " + str(brain), file=sys.stderr)
        return 2
    home = args.home.expanduser().resolve()
    # Same lookup as Claude Code itself; an explicit --home (tests) ignores the variable.
    explicit = args.home != Path.home()
    claude_home = home / ".claude" if explicit else Path(os.environ.get("CLAUDE_CONFIG_DIR") or home / ".claude")
    try:
        plan = build_plan(brain, claude_home.expanduser(), args.entfernen,
                          args.check or args.aktualisieren, args.zugriff, args.ohne_auto_memory)
    except (ValueError, OSError) as exc:
        print("Abgebrochen: " + str(exc), file=sys.stderr)
        return 2
    if args.check and not plan.bound:
        print("Nicht global angebunden.")
        return 0
    blocked = [p for p in [w for w, _ in plan.writes] + plan.deletes if not writable(p)]
    if blocked and (args.apply or args.aktualisieren):
        print("Abgebrochen: Keine Schreibrechte für " + ", ".join(map(str, blocked))
              + ". Nichts geschrieben. " + SANDBOX_HINT, file=sys.stderr)
        return 2
    for path, reason in plan.conflicts:
        print("Übersprungen: " + str(path) + " (" + reason + ")")
    for path, _ in plan.writes:
        print(("Schreibe: " if not args.check else "Veraltet: ") + str(path))
    for path in plan.deletes:
        print(("Entferne: " if not args.check else "Verwaist: ") + str(path))
    for note in plan.notes:
        print("Hinweis: " + note)
    if args.check:
        if plan.changed():
            print("Anbindung veraltet: --aktualisieren ausführen.")
            if blocked:
                print("Hinweis: Hier fehlen die Schreibrechte dafür. " + SANDBOX_HINT)
        elif plan.incomplete:
            print("Anbindung unvollständig (siehe oben).")
        else:
            print("Anbindung aktuell.")
        return 1 if plan.changed() or plan.incomplete else 0
    if not plan.changed():
        print("Nichts zu tun." if not plan.incomplete else
              "Nichts geschrieben. Unvollständig: die übersprungenen Teile oben lösen.")
        return 1 if plan.incomplete else 0
    if not (args.apply or args.aktualisieren):
        if plan.incomplete:
            print("Achtung: Die übersprungenen Teile oben bleiben ungebunden.")
        if blocked:
            print("Achtung: Hier fehlen die Schreibrechte für " + ", ".join(map(str, blocked))
                  + ". --apply würde abbrechen. " + SANDBOX_HINT)
        print("Probelauf. Mit --apply ausführen.")
        return 0
    try:
        apply(plan)
    except OSError as exc:
        print("Abgebrochen: " + str(exc), file=sys.stderr)
        return 2
    if plan.incomplete:
        print("Unvollständig: Die übersprungenen Teile oben sind nicht angebunden. Ursache "
              "lösen und erneut ausführen; ein fremder Skill gleichen Namens verdeckt den "
              "Ablauf des Brains, fehlende settings.json-Einträge den Ordnerzugriff.")
        return 1
    print("Fertig. Neue Sessions laden die Änderungen; laufende Sessions neu starten.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
