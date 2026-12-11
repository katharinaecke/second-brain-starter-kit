#!/usr/bin/env python3
"""Read-only, standard-library checks for a configured Markdown brain."""

import argparse
from datetime import date
import json
import os
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
import sys

if sys.version_info < (3, 10):
    sys.exit("Python 3.10 oder neuer nötig, gefunden: " + sys.version.split()[0]
             + ". Neue Version: https://www.python.org/downloads/")

VERSION = "1.0.0"
CORE_SKILLS = ("brain-input", "brain-bereinigen", "brain-optimieren")
IGNORED = {".git", ".idea", ".vscode", ".obsidian", ".venv", "__pycache__"}
VISIBILITIES = {"oeffentlich", "intern", "vertraulich", "privat"}
SCHEMA_VERSION = 1
FOLDER_KEYS = {"knowledge", "projects", "maps", "people"}
TYPES = {"knowledge": {"Konzept", "Referenz", "Vorgehen"}, "projects": {"Projekt"},
         "maps": {"MOC"}, "people": {"Person"}}
THEME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
SIZE_LIMIT = 9000
REVIEW_DAYS = 28


def metadata(text):
    """Read the documented scalar fields and flow/block lists, without YAML deps."""
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or lines[0] != "---":
        return {}
    try:
        end = lines.index("---", 1)
    except ValueError:
        return {}
    result = {}
    current = None
    for line in lines[1:end]:
        match = re.match(r"^([a-zA-Z][\w-]*):[ \t]*(.*)$", line)
        if match:
            current, value = match.groups()
            value = value.strip()
            if value.startswith('"') and value.endswith('"'):
                try:
                    value = json.loads(value)
                except ValueError:
                    value = ""
            elif value.startswith("'") and value.endswith("'"):
                value = value[1:-1].replace("''", "'")
            else:
                value = re.sub(r"(?:^|\s+)#.*$", "", value).strip()
            result[current] = value
        elif current and re.match(r"^\s+-\s+\S", line):
            result[current] += " " + line.strip()
    return result


def unquoted_colons(text):
    """Plain YAML scalars must not contain ': ' (e.g. an unquoted description)."""
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return []
    found = []
    for line in lines[1:lines.index("---", 1)]:
        match = re.match(r"^([a-zA-Z][\w-]*):[ \t]+(.+)$", line)
        # A YAML comment (from " #" on) may contain ": ", e.g. hints in templates.
        value = re.split(r"(?:^|[ \t])#", match.group(2))[0] if match else ""
        if match and value.strip()[:1] not in "\"'[{|>" and ": " in value:
            found.append(match.group(1))
    return found


def folder_name(value):
    if not isinstance(value, str) or not value or "\\" in value:
        raise ValueError("Ordner müssen relative Pfade mit / als Trenner sein.")
    parts = value.split("/")
    if any(not p or p.startswith(".") or re.search(r'[<>:"|?*\x00-\x1f]', p)
           or p.endswith((" ", ".")) for p in parts):
        raise ValueError("Ungültiger Ordnername: " + value)
    reserved = {"CON", "PRN", "AUX", "NUL"} | {
        prefix + str(n) for prefix in ("COM", "LPT") for n in range(1, 10)
    }
    if any(p.split(".")[0].upper() in reserved for p in parts):
        raise ValueError("Reservierter Ordnername: " + value)
    if parts[0].casefold() in {"skripte", "scripts", "template"}:
        raise ValueError("Interner Ordnername: " + value)
    return value


def validate_config(config):
    if (not isinstance(config, dict) or type(config.get("schema_version")) is not int
            or config["schema_version"] != SCHEMA_VERSION):
        raise ValueError("brain.json braucht schema_version " + str(SCHEMA_VERSION) + ".")
    if config.get("context") not in ("personal", "team"):
        raise ValueError("context muss personal oder team sein.")
    folders = config.get("folders")
    if not isinstance(folders, dict) or set(folders) != FOLDER_KEYS:
        raise ValueError("folders braucht genau: " + ", ".join(sorted(FOLDER_KEYS)) + ".")
    values = [folder_name(value).casefold() for value in folders.values()]
    for i, value in enumerate(values):
        for other in values[i + 1:]:
            if value == other or value.startswith(other + "/") or other.startswith(value + "/"):
                raise ValueError("Brain-Ordner dürfen sich nicht überlappen.")
    if any(value.split("/")[0] == "vorlagen" for value in values):
        raise ValueError("Vorlagen ist ein interner Ordnername.")
    if (not isinstance(config.get("default_visibility"), str)
            or config["default_visibility"] not in VISIBILITIES):
        raise ValueError("default_visibility ist ungültig.")
    themes = config.get("themengebiete", [])
    if (not isinstance(themes, list) or len(set(themes)) != len(themes)
            or not all(isinstance(t, str) and THEME_RE.fullmatch(t) for t in themes)):
        raise ValueError("themengebiete muss eine Liste eindeutiger Kleinbuchstaben-Namen sein.")
    if not themes:
        raise ValueError("themengebiete braucht mindestens einen Eintrag.")
    if not isinstance(config.get("worktrees", False), bool):
        raise ValueError("worktrees muss true oder false sein.")
    return config


def is_link(path):
    """Also reject Windows junctions when Python has no Path.is_junction yet."""
    try:
        return path.is_symlink() or bool(getattr(path.lstat(), "st_file_attributes", 0) & 0x400)
    except OSError:
        return False


def markdown_paths(root):
    for current, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in IGNORED and not is_link(Path(current) / d))
        for name in sorted(files):
            path = Path(current) / name
            if path.suffix.lower() == ".md" and not is_link(path):
                yield path


def markdown_links(text):
    # Ignore fenced and inline code, including example notes in documentation.
    text = re.sub(r"(?ms)^\s*(`{3,}|~{3,})[^\n]*\n.*?^\s*\1\s*$", "", text)
    text = re.sub(r"`+[^`\n]*`+", "", text)
    return re.findall(r"!?\[[^\]\n]*\]\(\s*(<[^>\n]+>|[^\s)]+)(?:\s+[^)]*)?\)", text)


def code_links(text):
    """Links written inside inline code are not links (rule: never in backticks)."""
    text = re.sub(r"(?ms)^\s*(`{3,}|~{3,})[^\n]*\n.*?^\s*\1\s*$", "", text)
    return [m for m in re.findall(r"`+([^`\n]*)`+", text) if re.search(r"\[[^\]\n]+\]\([^)\s]+", m)]


def strip_code(text):
    text = re.sub(r"(?ms)^\s*(`{3,}|~{3,})[^\n]*\n.*?^\s*\1\s*$", "", text)
    return re.sub(r"`+[^`\n]*`+", "", text)


def open_checkboxes(text):
    text = re.sub(r"(?ms)^\s*(`{3,}|~{3,})[^\n]*\n.*?^\s*\1\s*$", "", text)
    return re.findall(r"(?m)^\s*(?:[-*+]|\d+[.)]) \[ \]", text)


def placeholder_issues(root, paths):
    issues = []
    for path in paths:
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (UnicodeError, OSError):
            continue
        if re.search(r"\{\{[a-z]+\}\}", text):
            issues.append({"code": "placeholder", "path": path.relative_to(root).as_posix(),
                           "message": "Unersetzter Platzhalter aus der Vorlage."})
    return issues


def link_issues(root, paths):
    issues = []
    root = root.resolve()
    for path in paths:
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (UnicodeError, OSError):
            issues.append({"code": "encoding", "path": path.relative_to(root).as_posix(),
                           "message": "Datei ist nicht als UTF-8 lesbar."})
            continue
        for raw in markdown_links(text):
            target = raw.strip("<>")
            try:
                parsed = urlsplit(target)
            except ValueError:
                issues.append({"code": "link", "path": path.relative_to(root).as_posix(),
                               "message": "Ungültiger Link: " + target})
                continue
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            local = unquote(parsed.path)
            label = path.relative_to(root).as_posix()
            if "\x00" in local:
                issues.append({"code": "link", "path": label,
                               "message": "Lokaler Link enthält ein ungültiges Zeichen: " + target})
                continue
            if local.startswith(("/", "\\")):
                issues.append({"code": "link", "path": label,
                               "message": "Lokaler Link muss relativ sein: " + target})
                continue
            destination = (path.parent / local).resolve()
            if not destination.is_relative_to(root) or not destination.exists():
                issues.append({"code": "link", "path": label,
                               "message": "Lokales Linkziel fehlt oder liegt außerhalb: " + target})
                continue
            # exists() alone misses case errors on Windows.
            lexical = Path(os.path.abspath(path.parent / local))
            cursor = root
            for part in lexical.relative_to(root).parts:
                if part not in {entry.name for entry in cursor.iterdir()}:
                    issues.append({"code": "link_case", "path": label,
                                   "message": "Groß-/Kleinschreibung prüfen: " + target})
                    break
                cursor /= part
    return issues


def filesystem_issues(root):
    issues = []
    for current, dirs, files in os.walk(root, followlinks=False):
        for name in dirs + files:
            path = Path(current) / name
            if is_link(path):
                issues.append({"code": "filesystem", "path": path.relative_to(root).as_posix(),
                               "message": "Symbolischen Verweis/Junction im Brain prüfen."})
        dirs[:] = [d for d in dirs if d not in IGNORED and not is_link(Path(current) / d)]
    return issues


def skill_issues(root, expected=None):
    issues = []
    source_dir = root / ".agents" / "skills"
    names = set(expected or ()) | {p.parent.name for p in source_dir.glob("*/SKILL.md")}
    def read_entrypoint(name):
        path = root / name
        try:
            if is_link(path):
                raise ValueError("Einstieg darf kein symbolischer Verweis sein.")
            return path.read_text(encoding="utf-8-sig")
        except (UnicodeError, OSError, ValueError):
            issues.append({"code": "entrypoint", "path": name,
                           "message": "Einstieg fehlt oder ist nicht als UTF-8 lesbar."})
            return None

    agents_text = read_entrypoint("AGENTS.md")
    for name in sorted(names):
        source = source_dir / name / "SKILL.md"
        pointer = root / ".claude" / "skills" / name / "SKILL.md"
        for path in (source, pointer):
            label = path.relative_to(root).as_posix()
            if not path.is_file() or is_link(path):
                issues.append({"code": "skill", "path": label, "message": "Skill-Datei fehlt."})
                continue
            try:
                text = path.read_text(encoding="utf-8")
                meta = metadata(text)
            except (UnicodeError, OSError):
                issues.append({"code": "skill", "path": label, "message": "Skill nicht lesbar."})
                continue
            # name and description must stay valid YAML, or the skill metadata cannot be read.
            for field in unquoted_colons(text):
                issues.append({"code": "skill", "path": label,
                               "message": "Wert mit ': ' in Anführungszeichen setzen: " + field})
            if meta.get("name") != name or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
                issues.append({"code": "skill", "path": label, "message": "name fehlt oder passt nicht zum Ordner."})
            if not meta.get("description"):
                issues.append({"code": "skill", "path": label, "message": "description fehlt."})
        if pointer.is_file() and source.is_file():
            try:
                if (metadata(pointer.read_text(encoding="utf-8")).get("description")
                        != metadata(source.read_text(encoding="utf-8")).get("description")):
                    issues.append({"code": "skill", "path": pointer.relative_to(root).as_posix(),
                                   "message": "description weicht von der Anleitung ab: "
                                              "Zeiger gleichziehen."})
            except (UnicodeError, OSError):
                pass
        if pointer.is_file():
            try:
                targets = [(pointer.parent / unquote(urlsplit(link.strip("<>")).path)).resolve()
                           for link in markdown_links(pointer.read_text(encoding="utf-8"))]
                if source.resolve() not in targets:
                    issues.append({"code": "skill", "path": pointer.relative_to(root).as_posix(),
                                   "message": "Claude-Zeiger verweist nicht auf die Anleitung unter .agents/skills."})
            except (UnicodeError, OSError, ValueError):
                pass  # Already reported as unreadable by the checks above.
        if agents_text is not None and ".agents/skills/" + name + "/SKILL.md" not in agents_text:
            issues.append({"code": "skill", "path": "AGENTS.md", "message": "Skill-Verweis fehlt: " + name})
    pointer_dir = root / ".claude" / "skills"
    for pointer in pointer_dir.glob("*/SKILL.md"):
        if pointer.parent.name not in names:
            issues.append({"code": "skill", "path": pointer.relative_to(root).as_posix(),
                           "message": "Claude-Zeiger ohne Anleitung unter .agents/skills."})
    claude_text = read_entrypoint("CLAUDE.md")
    if claude_text is not None and "@AGENTS.md" not in claude_text:
        issues.append({"code": "entrypoint", "path": "CLAUDE.md", "message": "AGENTS-Import fehlt."})
    return issues


def agents_themes(text):
    """Backticked names in the paragraph that starts with **Themengebiete** in AGENTS.md."""
    match = re.search(r"(?ms)^\*\*Themengebiete\*\*(.*?)(?:\n\s*\n|\Z)", text)
    if not match:
        return []
    return [name for name in re.findall(r"`([^`]+)`", match.group(1)) if THEME_RE.fullmatch(name)]


def moc_targets(path, text):
    targets = set()
    for raw in markdown_links(text):
        local = unquote(urlsplit(raw.strip("<>")).path)
        if local and not local.startswith(("/", "\\")):
            targets.add((path.parent / local).resolve())
    return targets


def inspect_brain(root):
    root = root.resolve()
    try:
        config = validate_config(json.loads((root / "brain.json").read_text(encoding="utf-8")))
    except (OSError, UnicodeError, ValueError) as exc:
        raise ValueError("Konfiguration nicht lesbar oder ungültig: " + str(exc)) from exc
    paths = list(markdown_paths(root))
    issues = filesystem_issues(root)
    if issues:
        # Do not read entrypoints or skills through linked parent directories.
        return {"root": str(root), "kit_version": config.get("kit_version"), "notes": 0,
                "issues": issues, "hints": [], "review_candidates": []}
    issues += link_issues(root, paths) + skill_issues(root, CORE_SKILLS)
    issues += placeholder_issues(root, [p for p in paths if not p.is_relative_to(root / "Vorlagen")])
    themes = config.get("themengebiete", [])
    hints, candidates, knowledge_notes, maps = [], [], [], {}
    notes = 0
    today = date.today()
    for kind, folder in config["folders"].items():
        base = root / folder
        if not base.is_dir() or any(is_link(p) for p in (base, *base.parents) if p != root):
            issues.append({"code": "folder", "path": folder, "message": "Brain-Ordner fehlt oder ist ein Verweis."})
            continue
        for path in paths:
            if not path.is_relative_to(base):
                continue
            notes += 1
            label = path.relative_to(root).as_posix()
            try:
                text = path.read_text(encoding="utf-8-sig")
            except (UnicodeError, OSError):
                continue
            meta = metadata(text)
            fields = ["type", "description", "sichtbarkeit", "letzte-bereinigung"]
            if kind == "knowledge":
                fields[:0] = ["tags", "themengebiet"]
            if kind == "maps":
                fields.insert(0, "themengebiet")
            for field in fields:
                if not meta.get(field):
                    issues.append({"code": "metadata", "path": label, "message": "Feld fehlt: " + field})
            if meta.get("tags") and not (meta["tags"].startswith("[") and meta["tags"].endswith("]")
                                        or meta["tags"].startswith(" - ")):
                issues.append({"code": "metadata", "path": label, "message": "tags muss eine YAML-Liste sein."})
            elif kind == "knowledge" and meta.get("tags", "").replace(" ", "") == "[]":
                issues.append({"code": "metadata", "path": label, "message": "tags ist leer."})
            if meta.get("type") not in TYPES[kind]:
                issues.append({"code": "metadata", "path": label, "message": "type passt nicht zum Ordner."})
            if meta.get("sichtbarkeit") not in VISIBILITIES:
                issues.append({"code": "metadata", "path": label, "message": "sichtbarkeit ist ungültig."})
            elif kind == "people" and meta["sichtbarkeit"] not in {"vertraulich", "privat"}:
                issues.append({"code": "metadata", "path": label,
                               "message": "Personennotizen brauchen mindestens sichtbarkeit: vertraulich."})
            theme = meta.get("themengebiet")
            if theme and themes and theme not in themes:
                issues.append({"code": "metadata", "path": label,
                               "message": "themengebiet nicht in brain.json: " + theme})
            reviewed = None
            for field in ("erstellt", "letzte-bereinigung"):
                value = meta.get(field)
                if not value:
                    continue
                try:
                    parsed = date.fromisoformat(value)
                    if parsed.isoformat() != value or parsed > today:
                        raise ValueError()
                    if field == "letzte-bereinigung":
                        reviewed = parsed
                except ValueError:
                    issues.append({"code": "metadata", "path": label, "message": "Datum ungültig: " + field})
            if kind != "maps" and (reviewed is None or (today - reviewed).days > REVIEW_DAYS):
                candidates.append({"path": label, "last_review": reviewed.isoformat() if reviewed else None})
            for field in unquoted_colons(text):
                issues.append({"code": "metadata", "path": label,
                               "message": "Wert mit ': ' in Anführungszeichen setzen: " + field})
            if open_checkboxes(text):
                issues.append({"code": "todo", "path": label,
                               "message": "Offene Checkbox: Aufgaben gehören ins Aufgabensystem."})
            if re.search(r"\[\[[^\]\n]+\]\]", strip_code(text)):
                issues.append({"code": "wikilink", "path": label,
                               "message": "[[Wikilink]]: relativen Markdown-Link verwenden."})
            if code_links(text):
                issues.append({"code": "link_backtick", "path": label,
                               "message": "Link in Backticks ist kein Link."})
            size = len(text.encode("utf-8"))
            if size > SIZE_LIMIT:
                hints.append({"code": "size", "path": label, "bytes": size,
                              "message": "Über 9 KB: auf zweites Thema prüfen."})
            if kind == "knowledge":
                knowledge_notes.append((path, label, theme))
            elif kind == "maps" and theme:
                maps.setdefault(theme, set()).update(moc_targets(path, text))
    for path, label, theme in knowledge_notes:
        if not theme:
            continue
        if theme not in maps:
            issues.append({"code": "moc", "path": label,
                           "message": "Keine Themenlandkarte für themengebiet: " + theme})
        elif path.resolve() not in maps[theme]:
            issues.append({"code": "moc", "path": label,
                           "message": "Fehlt in der Themenlandkarte für " + theme + "."})
    for theme in themes:
        if theme not in maps and config["folders"].get("maps"):
            issues.append({"code": "moc", "path": config["folders"]["maps"],
                           "message": "Keine Themenlandkarte für Themengebiet aus brain.json: " + theme})
    try:
        agents_text = (root / "AGENTS.md").read_text(encoding="utf-8-sig")
        listed = agents_themes(agents_text)
        for theme in themes:
            if theme not in listed:
                issues.append({"code": "config", "path": "AGENTS.md",
                               "message": "Themengebiet aus brain.json fehlt in der Liste: " + theme})
        for theme in listed:
            if themes and theme not in themes:
                issues.append({"code": "config", "path": "brain.json",
                               "message": "Themengebiet aus AGENTS.md fehlt in themengebiete: " + theme})
    except (UnicodeError, OSError):
        pass  # Missing or unreadable entrypoint is reported by skill_issues.
    content = [root / folder for folder in config["folders"].values()]
    for path in paths:
        relative = path.relative_to(root)
        if (any(path.is_relative_to(base) for base in content)
                and not all(re.fullmatch(r"[A-Za-z0-9._-]+", part) for part in relative.parts)):
            hints.append({"code": "filename", "path": relative.as_posix(), "bytes": 0,
                          "message": "Datei- oder Ordnername mit Leerzeichen oder Sonderzeichen: umbenennen "
                                     "(Bindestriche, ae/oe/ue/ss) und Links nachziehen."})
        if (relative.parts[0] in (".agents", ".claude", "Vorlagen", "Skripte")
                or relative.as_posix() in ("AGENTS.md", "CLAUDE.md", "README.md")
                or any(path.is_relative_to(base) for base in content)):
            continue
        hints.append({"code": "stray", "path": relative.as_posix(), "bytes": 0,
                      "message": "Notiz außerhalb der Brain-Ordner: einsortieren oder löschen."})
    hints.sort(key=lambda item: -item["bytes"])
    candidates.sort(key=lambda item: (item["last_review"] or "", item["path"]))
    return {"root": str(root), "kit_version": config.get("kit_version"), "notes": notes,
            "issues": issues, "hints": hints, "review_candidates": candidates}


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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true")
    output.add_argument("--summary", action="store_true")
    output.add_argument("--hook", action="store_true",
                        help="Eine Zeile für einen Session-Start-Hook, immer Exit 0.")
    args = parser.parse_args(argv)
    try:
        report = inspect_brain(args.root)
    except (ValueError, OSError) as exc:
        if args.hook:
            print("Second Brain " + str(args.root.resolve()) + ": Check nicht möglich (" + str(exc) + ").")
            return 0
        if args.json:
            print(json.dumps({"error": str(exc)}, ensure_ascii=True))
        else:
            print("Check abgebrochen: " + str(exc), file=sys.stderr)
        return 2
    if args.hook:
        print("Second Brain unter {0}: {1} Notizen, {2} Befunde, {3} zur Bereinigung fällig. "
              "Einstieg: AGENTS.md.".format(report["root"], report["notes"], len(report["issues"]),
                                           len(report["review_candidates"])))
        return 0
    if args.json:
        print(json.dumps(report, ensure_ascii=True, indent=2))
    else:
        print("Notizen: {0} | Befunde: {1} | Zur Bereinigung fällig: {2}".format(
            report["notes"], len(report["issues"]), len(report["review_candidates"])))
        if not args.summary:
            for issue in report["issues"]:
                print("{path}: [{code}] {message}".format(**issue))
            for hint in report["hints"]:
                print("{path}: [Hinweis {code}] {message}".format(**hint))
    return 1 if report["issues"] else 0


if __name__ == "__main__":
    sys.exit(main())
