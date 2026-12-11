#!/usr/bin/env python3
"""Eigener Git-Worktree pro Agenten-Session, damit parallele Sessions sich im Brain
nicht still überschreiben. Jede Session schreibt in ihrem Worktree, am Ende führt
Git die Stände zusammen.

  start <kurzname>                  offene Änderungen der Hauptkopie sichern, Worktree und
                                Branch session/<kurzname> neben dem Brain anlegen, Pfad ausgeben
  finish <kurzname|pfad> [-m TEXT]  im Worktree committen, mit dem Hauptstand zusammenführen,
                                bei vorhandenem Remote "origin" pushen, Worktree entfernen

Exit 0 = fertig, 1 = Fehler, 2 = Merge-Konflikt: Dateien und Ordner stehen auf stderr.
Dort lösen, committen und denselben Befehl erneut aufrufen.

Nur Python-Standardbibliothek.
"""

import os
import re
import time
import subprocess
import sys

if sys.version_info < (3, 10):
    sys.exit("Python 3.10 oder neuer nötig, gefunden: " + sys.version.split()[0]
             + ". Neue Version: https://www.python.org/downloads/")

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_PUSH = 4


class Abbruch(Exception):
    def __init__(self, text, code=1):
        Exception.__init__(self, text)
        self.text, self.code = text, code


def git(args, cwd, check=True):
    p = subprocess.run(["git"] + args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       universal_newlines=True, encoding="utf-8", errors="replace")
    if check and p.returncode != 0:
        raise Abbruch("git %s (in %s) fehlgeschlagen:\n%s"
                      % (" ".join(args), cwd, (p.stderr or p.stdout).strip()))
    return p


def hauptkopie():
    common = git(["rev-parse", "--git-common-dir"], HERE).stdout.strip()
    return os.path.dirname(os.path.normpath(os.path.join(HERE, common)))


def branch(cwd):
    name = git(["symbolic-ref", "--short", "HEAD"], cwd, check=False).stdout.strip()
    if not name:
        raise Abbruch("Kein Branch ausgecheckt in %s." % cwd)
    return name


def hat_origin(cwd):
    return "origin" in git(["remote"], cwd).stdout.split()


def merge_laeuft(cwd):
    gitdir = os.path.normpath(os.path.join(cwd, git(["rev-parse", "--git-dir"], cwd).stdout.strip()))
    return os.path.exists(os.path.join(gitdir, "MERGE_HEAD"))


def konflikt(cwd):
    dateien = git(["diff", "--name-only", "--diff-filter=U"], cwd).stdout.split()
    raise Abbruch("Merge-Konflikt in %s:\n  %s\nLösen (bei Ergänzungen beide Seiten behalten), "
                  "`git add` und `git commit`, dann den Befehl erneut aufrufen."
                  % (cwd, "\n  ".join(dateien)), code=2)


def commit_alles(cwd, text):
    if not git(["status", "--porcelain"], cwd).stdout.strip():
        return False
    git(["add", "-A"], cwd)
    git(["commit", "-q", "-m", text], cwd)
    return True


def abgleichen(main):
    """Hauptkopie: offene Änderungen sichern, origin einmergen, eigene Commits pushen."""
    name = branch(main)
    if merge_laeuft(main):
        raise Abbruch("In der Hauptkopie läuft ein unfertiger Merge. Erst abschließen.")
    if commit_alles(main, "Brain: offene Änderungen gesichert"):
        print("Hauptkopie: offene Änderungen committet.", file=sys.stderr)
    if not hat_origin(main):
        return name
    git(["fetch", "-q", "origin"], main)
    if git(["rev-parse", "--verify", "-q", "origin/" + name], main, check=False).returncode == 0:
        if git(["merge", "--no-edit", "origin/" + name], main, check=False).returncode != 0:
            konflikt(main)
    git(["push", "-q", "origin", name], main)
    return name


def ist_session_worktree(main, pfad):
    """Only a worktree registered by Git other than the main copy, never a subfolder."""
    def gleich(a, b):
        try:
            return os.path.samefile(a, b)
        except OSError:
            return False
    liste = git(["worktree", "list", "--porcelain"], main).stdout.splitlines()
    pfade = [zeile[len("worktree "):] for zeile in liste if zeile.startswith("worktree ")]
    return not gleich(pfad, main) and any(gleich(pfad, p) for p in pfade)


def worktree_ordner(main):
    # Neben dem Brain, nie darin: Editoren würden sonst jede Notiz doppelt indexieren.
    return os.path.join(os.path.dirname(main), os.path.basename(main) + "-worktrees")


def start(slug):
    if not re.match(r"^[a-z0-9][a-z0-9-]*$", slug or ""):
        raise Abbruch("Kurzname nur aus a-z, 0-9 und Bindestrich, z. B. brain-input-1204-0930.")
    main = hauptkopie()
    pfad = os.path.join(worktree_ordner(main), slug)
    if os.path.lexists(pfad):
        # Never hand out a worktree twice: a parallel session would commit the other's half-done work.
        raise Abbruch("Worktree " + slug + " gibt es schon, vermutlich arbeitet eine andere Session "
                      "darin. Einen eigenen Kurznamen mit Uhrzeit wählen, z. B. " + slug
                      + "-" + time.strftime("%H%M%S") + ".")
    try:
        os.makedirs(worktree_ordner(main), exist_ok=True)
        probe = os.path.join(worktree_ordner(main), ".schreibtest")
        open(probe, "w").close()
        os.remove(probe)
    except OSError:
        raise Abbruch("Keine Schreibrechte für den Ordner der Session-Worktrees neben dem Brain: "
                      + worktree_ordner(main) + ". In einer Sandbox oder einem Container ist oft "
                      "nur der Brain-Ordner selbst freigegeben. Entweder diesen Ordner zusätzlich "
                      "freigeben oder parallele Sessions ausschalten (in brain.json "
                      "\"worktrees\": false) und direkt im Brain arbeiten.", 2)
    git(["worktree", "prune"], main)
    name = abgleichen(main)
    git(["worktree", "add", "-q", "-b", "session/" + slug, pfad, name], main)
    print(pfad)


def finish(ziel, text):
    main = hauptkopie()
    pfad = ziel if os.path.isdir(ziel) else os.path.join(worktree_ordner(main), ziel)
    if not os.path.isdir(pfad):
        raise Abbruch("Kein Worktree gefunden: %s" % ziel)
    pfad = os.path.abspath(pfad)
    if not ist_session_worktree(main, pfad):
        raise Abbruch("Kein Session-Worktree: %s. Erwartet wird der Kurzname aus `start` "
                      "oder der Pfad, den `start` ausgegeben hat." % pfad)
    ziel_branch, wt_branch = branch(main), branch(pfad)
    if merge_laeuft(pfad):
        raise Abbruch("Im Worktree läuft ein unfertiger Merge. Erst `git commit`.")
    commit_alles(pfad, text or "Brain: " + wt_branch.replace("session/", ""))
    alt = git(["rev-parse", "HEAD"], main).stdout.strip()

    if hat_origin(main):
        for _ in range(MAX_PUSH):
            git(["fetch", "-q", "origin"], pfad)
            if git(["merge", "--no-edit", "origin/" + ziel_branch], pfad, check=False).returncode != 0:
                konflikt(pfad)
            p = git(["push", "-q", "origin", "HEAD:" + ziel_branch], pfad, check=False)
            if p.returncode == 0:
                break
        else:
            raise Abbruch("Push nach %d Versuchen nicht durchgegangen:\n%s" % (MAX_PUSH, p.stderr.strip()))
        abgleichen(main)
    else:
        # Lokal: Handänderungen der Hauptkopie zuerst sichern, damit ein Konflikt im Worktree
        # auftaucht und der Ordner, in dem die Person arbeitet, nie mitten im Merge steht.
        if merge_laeuft(main):
            raise Abbruch("In der Hauptkopie läuft ein unfertiger Merge. Erst abschließen.")
        commit_alles(main, "Brain: offene Änderungen gesichert")
        if git(["merge", "--no-edit", ziel_branch], pfad, check=False).returncode != 0:
            konflikt(pfad)
        if git(["merge", "--no-edit", wt_branch], main, check=False).returncode != 0:
            konflikt(main)

    neu = git(["rev-parse", "HEAD"], main).stdout.strip()
    if git(["diff", "--name-only", alt, neu, "--", ".agents/skills"], main).stdout.strip():
        anbinden = os.path.join(main, "Skripte", "brain-anbinden.py")
        if os.path.exists(anbinden):
            subprocess.run([sys.executable, anbinden, "--aktualisieren"], cwd=main, check=False)
    gepusht = " und gepusht" if hat_origin(main) else ""
    if git(["worktree", "remove", pfad], main, check=False).returncode != 0:
        # Merge is done; on Windows an open shell or editor in the folder blocks removal.
        print("Fertig: %s zusammengeführt%s. Den Worktree-Ordner %s konnte Git nicht entfernen "
              "(noch geöffnet?). Später: git -C \"%s\" worktree remove \"%s\""
              % (ziel_branch, gepusht, pfad, main, pfad))
        return
    git(["branch", "-d", wt_branch], main, check=False)
    try:
        os.rmdir(worktree_ordner(main))  # only when no other session uses it
    except OSError:
        pass
    print("Fertig: %s zusammengeführt%s, Worktree entfernt." % (ziel_branch, gepusht))


def utf8_output():
    """Pipes (agents, hooks) always get UTF-8; Windows would default to cp1252. Consoles keep
    their encoding, and characters they cannot show are escaped instead of crashing."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            options = {"errors": "backslashreplace"}
            if not stream.isatty():
                options["encoding"] = "utf-8"
            stream.reconfigure(**options)


def main():
    utf8_output()
    argv = sys.argv[1:]
    text = None
    if "-m" in argv:
        i = argv.index("-m")
        text = argv[i + 1] if i + 1 < len(argv) else None
        del argv[i:i + 2]
    try:
        if len(argv) == 2 and argv[0] == "start":
            start(argv[1])
        elif len(argv) == 2 and argv[0] == "finish":
            finish(argv[1], text)
        else:
            print("Aufruf: brain-worktree.py start <kurzname> | finish <kurzname|pfad> [-m TEXT]", file=sys.stderr)
            return 1
    except Abbruch as e:
        print(e.text, file=sys.stderr)
        return e.code
    return 0


if __name__ == "__main__":
    sys.exit(main())
