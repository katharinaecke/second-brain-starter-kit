# Entwicklung und Prüfung

Python 3.10 oder neuer, keine zusätzlichen Pakete. `check_kit.py` meldet auch Begriffe,
die nicht in das öffentliche Repository gehören (andere Agenten, private Accounts,
persönliche Pfade):

```sh
python3 scripts/check_kit.py
python3 -m unittest discover -s tests -v
```

Unter Windows `python` statt `python3`.

Die Tests erzeugen temporäre Brains. Sie prüfen auch abgewiesene Zielordner und defekte
Notizen. Ein grüner Lauf prüft Dateistruktur und Skriptverhalten, nicht die Qualität eines
Agenten bei der Wissenspflege.

Bei echten Agentenläufen reichen Exit-Code und Abschlussmeldung allein nicht: Dateien,
Skill-Pfade und tatsächlich ausgeführte Checks unabhängig prüfen. Eine CLI kann auch dann
mit Exit-Code 0 enden, wenn der Agent einen Werkzeugfehler nur im Abschlussbericht nennt.

## Praktische Abnahme vor einem Release

Mit Claude Code in frischen Sessions, ohne persönliche Skills und ohne globale Anweisungen
der testenden Person. `--setting-sources project` lässt persönliche Skills und Einstellungen
weg, lädt aber weiterhin die persönliche `~/.claude/CLAUDE.md` (geprüft mit Claude Code
2.1.332). Die schließt erst `claudeMdExcludes` aus:

```sh
claude -p --setting-sources project \
  --settings '{"claudeMdExcludes":["<Home>/.claude/CLAUDE.md"]}' \
  --model sonnet --allowedTools "Bash Read Write Edit Glob Grep Skill Agent" \
  --output-format stream-json --verbose -- "<Auftrag>"
```

Der Auftrag steht nach `--`, sonst nimmt `--allowedTools` ihn als weiteres Werkzeug.
Kontrolle: Das `system/init`-Ereignis listet nur Projekt- und eingebaute Skills, und die
Prompt-Größe (`usage` in `--output-format json`) sinkt mit dem Ausschluss um etwa die Größe
der persönlichen `CLAUDE.md`. Fragen an das Modell nach seinen Anweisungen sind allein keine
Kontrolle. Für den echten Test der globalen Anbindung einen eigenen Konfigurationsordner
nutzen: `CLAUDE_CONFIG_DIR=~/kit-test-config claude`, dort einmal `/login`. Läuft die Anbindung
in einer Testsession, gehört `--home <Testordner>` in die erste Nachricht: Ein späteres
„passt“ auf die Anbindungsfrage gilt als Zustimmung, und ohne `--home` schreibt das
Skript in die Konfiguration, die die Session nutzt (bei gesetztem `CLAUDE_CONFIG_DIR`
dorthin, `HOME` umzubiegen reicht dann nicht). Zusätzlich hilft ein PreToolUse-Hook in
`--settings`, der `brain-anbinden.py` mit `--apply`, `--aktualisieren` oder `--entfernen`
ohne `--home` blockt. Das Test-Brain
nicht unter einem temporären Systempfad wie `/private/tmp` anlegen, dort lädt Claude Code
die Projekt-`CLAUDE.md` nicht. Die echte globale Konfiguration vorher und nachher
vergleichen.

1. **Setup** aus einer Kit-Kopie, alle Angaben in einem Auftrag. Erwartet: Kit
   unverändert, Brain mit Git ohne Remote, erste Notiz nur mit Gesagtem und in der
   Landkarte, Check grün. Zweiter Lauf ohne Git-Identität (`GIT_CONFIG_GLOBAL` auf eine
   leere Datei): Name und E-Mail nur im Brain gesetzt, globale Git-Konfiguration unverändert.
2. **Ab ins Brain** mit gemischtem Chat: neue Erkenntnis, Präzisierung einer bestehenden
   Notiz, eigene Aufgabe, Debugging-Rauschen, einmal mit und einmal ohne Worktrees.
   Erwartet: keine Dublette, keine Checkbox, Commit, Abschlusssatz.
3. **Einzelne Sache und Regel** mitten im Gespräch: „Pack ins Brain: …“ legt nur diese
   Sache ab, „Nimm als Regel ins Brain: …“ landet an genau einer Stelle in
   `.agents/rules/`.
4. **Aus anderem Projekt** mit den von `brain-anbinden.py --home <Testordner> --zugriff
   --apply` erzeugten Zeigern und Abschnitt, übernommen ins Testprojekt, Session mit
   `--add-dir <Brain>`: Wiederfinden mit Quelle und „ab ins Brain“ ins Brain, Projekt
   unverändert.
5. **Widerspruch** mit nicht committeter Handänderung: alte Aussage ersetzt, Handänderung
   getrennt gesichert, nichts dazuerfunden.
6. **Brain optimieren** mit totem Link, Checkbox und ungequotetem Doppelpunkt.
7. **Bereinigen** einer bewusst schlechten Notiz (Chronik, zweites Thema, veraltete
   Aussage, Meinung einer anderen Person).

Werkzeug, Version, Ergebnis und Grenzen im [Abnahmestand](docs/abnahme.md) festhalten.
Abschlussmeldungen allein reichen nicht: Dateien, Git-Log und Check unabhängig prüfen.
