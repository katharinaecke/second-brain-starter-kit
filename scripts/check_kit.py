#!/usr/bin/env python3
"""Check the maintained template, setup entrypoints and repository links."""

from pathlib import Path
import re
import sys

if sys.version_info < (3, 10):
    sys.exit("Python 3.10 oder neuer nötig, gefunden: " + sys.version.split()[0]
             + ". Neue Version: https://www.python.org/downloads/")

sys.dont_write_bytecode = True  # keep the repository free of __pycache__

from check_brain import utf8_output, CORE_SKILLS, link_issues, markdown_paths, metadata, skill_issues

# Kit is Claude-Code-only and public: no other agent tool, no personal paths. Private
# names (accounts, employer) go into the git-ignored file .verbotene-begriffe, one per line,
# so the list itself is never published.
FORBIDDEN = ("codex", "/Users/", "/home/", "~/dev/")
PRIVATE_LIST = ".verbotene-begriffe"


def forbidden_words(root):
    words = list(FORBIDDEN)
    private = root / PRIVATE_LIST
    if private.is_file():
        words += [w.strip() for w in private.read_text(encoding="utf-8").splitlines()
                  if w.strip() and not w.startswith("#")]
    return words


def published_files(root):
    """Every text file that would be published, not only Markdown and scripts."""
    for path in sorted(root.rglob("*")):
        parts = path.relative_to(root).parts
        if (not path.is_file() or parts[0] in (".git", PRIVATE_LIST) or "__pycache__" in parts
                or path.name == "settings.local.json"):
            continue
        try:
            yield path, path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue


def main():
    utf8_output()
    root = Path(__file__).resolve().parent.parent
    issues = link_issues(root, markdown_paths(root))
    setup = root / ".claude" / "skills" / "brain-setup" / "SKILL.md"
    meta = metadata(setup.read_text(encoding="utf-8")) if setup.is_file() else {}
    if meta.get("name") != "brain-setup" or not meta.get("description"):
        issues.append({"code": "skill", "path": ".claude/skills/brain-setup/SKILL.md",
                       "message": "Setup-Skill fehlt oder name/description stimmen nicht."})
    if ".claude/skills/brain-setup/SKILL.md" not in (root / "AGENTS.md").read_text(encoding="utf-8"):
        issues.append({"code": "skill", "path": "AGENTS.md", "message": "Verweis auf den Setup-Skill fehlt."})
    issues += skill_issues(root / "template", CORE_SKILLS)
    words = forbidden_words(root)
    for path, text in published_files(root):
        if path.name == "check_kit.py":
            continue
        for word in words:
            if word.casefold() in text.casefold():
                issues.append({"code": "public", "path": path.relative_to(root).as_posix(),
                               "message": "Nicht für die Veröffentlichung: " + word})
    known = {"wissen", "projekte", "mocs", "personen", "themen", "aufgaben", "heute"}
    for path in markdown_paths(root / "template"):
        for name in set(re.findall(r"\{\{([^}]*)\}\}", path.read_text(encoding="utf-8"))) - known:
            issues.append({"code": "placeholder", "path": path.relative_to(root).as_posix(),
                           "message": "Unbekannter Platzhalter: " + name})
    for issue in issues:
        print("{path}: [{code}] {message}".format(**issue))
    print("Kit-Befunde: " + str(len(issues)))
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
