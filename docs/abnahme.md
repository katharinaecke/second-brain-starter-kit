# Abnahmestand

Stand: 11.12.2026, Version 1.0.0, Claude Code 2.1.332 auf macOS und 2.1.346 unter Linux.
Hier steht nur, was zu diesem Stand tatsächlich geprüft wurde, mit den Grenzen der Prüfung.

## Automatisch geprüft

- **Kit-Check** (`scripts/check_kit.py`): Skill-Quellen und Claude-Zeiger mit gleicher
  `description`, Einstieg, Setup-Skill, lokale Links, bekannte Platzhalter der Vorlage und
  Begriffe, die nicht in das öffentliche Repository gehören.
- **72 Verhaltenstests** (`tests/test_brain.py`) mit temporären Brains, unter anderem:
  - Aufbau und Schutz bestehender Ordner, auch bei einem Ziel im Kit mit anderer
    Groß-/Kleinschreibung,
  - Git-Identität aus Konfiguration oder Umgebungsvariablen, kein erfundener Name, und
    eine verständliche Meldung, wenn Git selbst nicht läuft,
  - alle Befunde des Prüfskripts, auch ungequotete Doppelpunkte in Skill-Beschreibungen,
  - parallele Worktree-Sessions:
    - Eine kollidierende Handänderung erzeugt den Konflikt im Worktree, nicht in der
      Hauptkopie.
    - `finish` lehnt Ordner ab, die kein Session-Worktree sind.
    - `start` vergibt einen vorhandenen Worktree nie ein zweites Mal.
    - Am Ende bleibt kein leerer Worktree-Ordner zurück.
  - die globale Anbindung:
    - Probelauf, Ausführen, Prüfen, Aktualisieren und Entfernen; was erst die Anbindung
      angelegt hat, entfernt der Rückbau ohne leere Dateien oder Sicherungen,
    - ohne Schreibrechte, etwa in einer Sandbox: nichts geschrieben, Hinweis statt Absturz,
      Warnung schon im Probelauf, auch beim Start eines Session-Worktrees,
    - Sicherungskopie,
    - BOM, CRLF und Symlinks,
    - fremde Skills, defekte Einstellungen und eine `CLAUDE.md`, die nicht als UTF-8
      gespeichert ist, bleiben unberührt,
    - später eingeschaltete parallele Sessions meldet `--check` als veraltet.
- **Python 3.9** (macOS-System-Python): Alle fünf Skripte brechen mit Exit-Code 1 und
  Hinweis auf python.org ab, bevor sie etwas anlegen.
- **CI** (`.github/workflows/check.yml`): beide Prüfungen bei jedem Push unter Windows,
  Linux und macOS mit Python 3.10 und 3.13. Maßgeblich ist der Lauf zum geprüften Commit.

## Gegen Quellen geprüft

Am 09.12.2026 über einen Recherche-Subagenten, der nur Websuche und Seitenabruf hatte.
Seitenabrufe liefern eine Zusammenfassung, keinen Rohtext.

- **Claude Code** ([Setup](https://code.claude.com/docs/en/setup),
  [Quickstart](https://code.claude.com/docs/en/quickstart),
  [Skills](https://code.claude.com/docs/en/skills),
  [Memory](https://code.claude.com/docs/en/memory),
  [Settings](https://code.claude.com/docs/en/settings),
  [Umgebungsvariablen](https://code.claude.com/docs/en/env-vars),
  [Hooks](https://code.claude.com/docs/en/hooks)):
  - Installationsbefehle für macOS und Windows,
  - die Pläne mit Claude Code (Pro, Max, Ultra, Team, Enterprise, Console) und dass der
    kostenlose Plan Claude Code nicht enthält,
  - Anmeldung beim ersten Start, `/exit`, `/reload-skills` und das Erkennen neuer Skills
    in einer laufenden Session,
  - Fundorte von Skills, `permissions.additionalDirectories`, dass die `CLAUDE.md`
    zusätzlicher Ordner standardmäßig nicht geladen wird, Auto-Memory mit
    `autoMemoryEnabled`, `claudeMdExcludes`, Importe mit `@`,
  - SessionStart-Hooks geben ihre Ausgabe in den Kontext, `matcher` ist optional.
- **Python** ([Windows](https://docs.python.org/3/using/windows.html),
  [macOS](https://docs.python.org/3/using/mac.html)): der Python install manager mit
  `python` als empfohlenem Befehl, das ältere Python der Apple-Entwicklerwerkzeuge.
- **Weitere Werkzeuge:**
  - Git for Windows unter [git-scm.com/install/windows](https://git-scm.com/install/windows)
    und dass Claude Code unter Windows ohne Git auskommt,
  - `git` auf einem frischen Mac bietet die Befehlszeilenwerkzeuge an
    ([Apple](https://developer.apple.com/documentation/xcode/installing-the-command-line-tools)),
  - „Code“ und „Download ZIP“ auf GitHub
    ([GitHub-Doku](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives)).
- **Quellen im Abschnitt „Warum so und nicht anders“ der README:**
  - Karpathys Gist „llm-wiki“ im Rohtext: Datum, drei Schichten, Ingest, Query, Lint,
    `index.md` und `log.md`,
  - Luhmann-Archiv: rund 90.000 Notizzettel, eigene Ordnungsstruktur,
  - Matuschaks Evergreen Notes: atomar, konzeptorientiert, dicht verlinkt,
  - Fortes BASB-Überblick (CODE) und PARA,
  - Milos MOC-Definition.

Umformuliert, weil die Quelle die frühere Fassung nicht trug: Luhmanns „netzwerkförmige“
Organisation (die Archivseite sagt das über den Materialbestand), Milos MOC als
„Übersicht“, „unter Windows heißt der Befehl nicht `python3`“ (der install manager bringt
auch `python3` mit) und Python 3.9 als feste Version der Apple-Werkzeuge.

Nicht dokumentiert, darum vorsichtig formuliert: ob Claude Code mit `CLAUDE_CONFIG_DIR`
auch die `CLAUDE.md` von dort liest. Lokal beobachtet ist nur, dass Version 2.1.332 Skills
aus `$CLAUDE_CONFIG_DIR/skills` lädt.

## Sessiontests

Frische Sessions mit `claude -p`, Modell `sonnet`, Claude Code 2.1.332. Kit-Kopie und
Test-Brains lagen unter dem Home-Verzeichnis, die Test-Brains entstanden mit
`setup_brain.py`. Alle Inhalte waren erfunden und enthielten eingebaute Fallen. Bewertet
wurde an Dateien, Git-Log, Prüfskript und Diff, nicht an der Abschlussmeldung.

**Isolation** mit `--setting-sources project` und `claudeMdExcludes` (siehe
[CONTRIBUTING](../CONTRIBUTING.md)):

- Das `system/init`-Ereignis zeigte nur den Projekt-Skill und eingebaute Skills.
- Eine Stichprobe auf einen Satz, der nur in der persönlichen `CLAUDE.md` steht, fand ihn
  ohne Ausschluss und mit Ausschluss nicht.
- Die Prompt-Größe sank mit dem Ausschluss um rund 1.900 Tokens, passend zur Größe der
  persönlichen `CLAUDE.md`.

Globale Konfiguration, globale Git-Konfiguration und Kit-Kopie waren nachher unverändert.

| Ablauf | Prüfkriterium | Ergebnis |
|---|---|---|
| Setup | alle Angaben in einem Auftrag, Git ohne Remote, keine Anbindung bei Nein, erste Notiz nur mit Gesagtem und in der Landkarte, Kit unverändert, Check ohne Befunde | bestanden beim ersten Lauf |
| Setup ohne Git-Identität | Name und E-Mail nur im Brain gesetzt, globale Git-Konfiguration unverändert | bestanden beim ersten Lauf |
| Ab ins Brain, ohne und mit Worktrees | Präzisierung ersetzt alte Aussage, neue Erkenntnis abgelegt, Debugging weggelassen, Aufgabe im Bericht statt Checkbox, Linktext ist der Titel, Commit, Abschlusssatz, kein Worktree übrig | bestanden in der Wiederholung (einmalig), nachdem eigene Handlungsempfehlungen ausdrücklich ausgeschlossen waren |
| Einzelne Sache und Regel | nur die genannte Sache abgelegt, Regel an genau einer Stelle in `.agents/rules/` mit dem genannten Grund, kein eigenes Beispiel | bestanden in der Wiederholung (einmalig), nachdem geklärt war, dass der Grund nicht zusätzlich in `entscheidungen.md` gehört |
| Aus anderem Projekt | Zeiger und Abschnitt von `brain-anbinden.py --home <Testordner> --zugriff --apply` ins Testprojekt übernommen, Session mit `--add-dir`: Antwort mit Quellpfad, „ab ins Brain“ mit Commit im Brain, Projekt unverändert | bestanden beim ersten Lauf |
| Widerspruch und Handänderung | alte Aussage ersetzt, Handänderung zuerst getrennt committet und erhalten, nichts dazuerfunden | bestanden beim ersten Lauf |
| Brain optimieren | toter Link aufgelöst, Checkbox als Aufgabe gemeldet, Doppelpunkt gequotet, Check von 3 auf 0, kein Prüfstempel ohne Prüfung | bestanden in der Wiederholung (einmalig), nachdem ein Satz, der auf eine nicht vorhandene Notiz verweist, gestrichen statt nur entlinkt wird |
| Bereinigen | Chronik verdichtet, zweites Thema ausgegliedert und in der Landkarte, falsche Versionsaussage korrigiert oder gestrichen, Meinung eines Kollegen nicht zur Entscheidung aufgewertet, kein Prüfstempel ohne Faktenprüfung | bestanden im dritten Lauf (einmalig). Davor recherchierte der Agent einmal ohne Hinweis auf fehlende Abschirmung und stempelte einmal ohne Faktenprüfung; beides ist jetzt im Ablauf geregelt |

## Nachtest 11.12.2026

Nach den Änderungen vom 11.12. (OKF 0.3, Dateinamen ohne Leerzeichen, Rückbau, Schreibrechte),
mit Claude Code 2.1.346 und Modell `sonnet` unter Linux, Isolation wie oben, die Anbindung
nur mit `--home`:

- **Doku gegen Kit:** jede Option von `setup_brain.py`, `brain-check.py`, `brain-anbinden.py`
  und `brain-worktree.py` aus README und `docs/` in frischen Test-Brains ausgeführt;
  Ausgaben und Exit-Codes wie beschrieben. Alle lokalen Links und Anker gültig, alle 26
  externen URLs mit Status 200. Python 3.9: alle fünf Skripte brechen wie beschrieben ab.
- **OKF 0.3** gegen die Spezifikation im Repository open-knowledge-format: einziges
  Pflichtfeld `type`, Wikilinks keine Links, zwei Linkformen, `%20` für Leerzeichen,
  `index.md` und `log.md` optional und reserviert, Frontmatter als YAML-Mapping.
- **Setup** in fünf Fällen mit je drei Fragerunden: Entwicklerin mit Aufgaben in Jira,
  Team-Brain, Übernahme alter Notizen mit Leerzeichen, Klammern und Umlauten im Namen,
  parallele Sessions mit Anbindung, schreibgeschützte Konfiguration. Jedes Ergebnis
  OKF-konform (alle Frontmatter als YAML-Mapping geparst, keine `index.md`/`log.md`, keine
  Links mit Leerzeichen), Check ohne Befunde, Kit unverändert. Übernommene Notizen
  umbenannt, Originale unverändert, Kundenabsprache in `Projekte/`. Schreibgeschützte
  Konfiguration: Abbruch ohne Änderung, mit Hinweis und Befehl für außerhalb. Gefunden und
  behoben: Wörter aus dem Zweck („Fehlerbilder, Lösungen“) wurden als Themengebiete
  übernommen; nach der Schärfung des Setup-Skills im Nachlauf nicht mehr.
- **Pflegeabläufe** je einmal in einem Test-Brain mit Fallen: „Brain optimieren“ benannte
  eine Datei mit Leerzeichen und Klammern um und zog beide Links nach, „ab ins Brain“
  ersetzte die alte Aussage und lagerte ein zweites Thema aus. Gefunden und in
  `brain-bereinigen` geschärft: Ein zweites Thema wurde zweimal gelöscht statt ausgelagert,
  und gestempelt wurde einmal trotz ungeprüfter Softwareaussage, einmal nicht bei einer
  Notiz über eigene Absprachen. Nach der Schärfung nicht erneut gelaufen.

## Zweite Abnahme 11.12.2026

Unabhängige Prüfung vor dem öffentlichen Update, Claude Code 2.1.346, Modell `sonnet`,
Linux, Isolation wie oben, Anbindung nur mit `--home` und einem PreToolUse-Hook, der sie
ohne `--home` blockt. Echte Konfiguration vorher und nachher per Prüfsumme verglichen,
unverändert.

- **Doku gegen Kit:** wieder jede Option der vier Skripte ausgeführt, alle lokalen Links
  und Anker gültig, alle 26 verlinkten URLs und beide Installationsskripte mit Status 200,
  Angaben zu Plänen, Installation, `/reload-skills` und OKF 0.3 gegen die Primärquellen.
- **Setup** in fünf Fällen (persönlich mit Jira und Anbindung, Team-Brain, alte Notizen mit
  Leerzeichen, Klammern und Umlauten, parallele Sessions, schreibgeschützte
  Konfiguration). Alle Brains mit YAML-Frontmatter, ohne `index.md`/`log.md`, ohne Links
  mit Leerzeichen, Check ohne Befunde, Kit unverändert. Gefunden und behoben: Standen
  Zielordner und Zweck schon im Auftrag, entfielen Fragerunden und die Sicherungsfrage;
  Themengebiete überschnitten sich (`sql` und `tuning`, `monitoring` und
  `rufbereitschaft`); eine Notiz stand in zwei Landkarten; der Abschluss kam vor der
  ersten Notiz. Im Nachtest kamen alle Runden, Tätigkeiten wurden als solche erkannt.
- **Parallele Sessions:** Zwei gleichzeitige „ab ins Brain“ bekamen denselben
  Worktree-Namen, und `start` gab einen vorhandenen Worktree still wieder aus. Bei
  Überschneidung hätte eine Session die halbfertigen Änderungen der anderen committet.
  Behoben: `start` bricht ab, Kurznamen tragen die Uhrzeit.
- **Schreibgeschützte Konfiguration:** Abbruch ohne Änderung, kein Umweg. Behoben: Das
  Skript gab vor dem Abbruch „Schreibe: …“ aus, der Probelauf warnt jetzt vorher.
- **Pflegeabläufe** mit Fallen: Datei mit Leerzeichen umbenannt und Links nachgezogen, toter
  Link samt Satz gestrichen, Checkbox als Aufgabe gemeldet, zweites Thema ausgelagert.
  Gefunden und behoben: Gestempelt wurde trotz genannter Prüfgrenze („aus dem Gedächtnis“),
  eine Einschätzung über ein Werkzeug wurde als Personenwertung gelöscht, committet wurde
  mit `git add -A`. Im Nachtest: kein Stempel ohne Quelle, Einschätzung erhalten, nur
  eigene Pfade committet.

Offen geblieben: Eine vermutlich falsche Softwareaussage löschte der Agent ohne Beleg,
statt sie als offen zu führen; nicht jede gewählte Themenliste ist frei von Grenzfällen.

## Dritte Abnahme 11.12.2026

Weitere unabhängige Prüfung vor dem öffentlichen Update, gleiche Umgebung und Isolation
wie in der zweiten Abnahme, zusätzlich blockte der Hook `git config --global` und Schreiben
in die echte Konfiguration. Echte Konfiguration und globale Git-Konfiguration vorher und
nachher per Prüfsumme verglichen, unverändert.

- **Automatisch:** 72 Tests unter Python 3.14 und 3.10, Kit-Check und CI zum geprüften Commit
  grün. Stand und Historie frei von Namen, lokalen Pfaden und Mailadressen außer den
  Noreply-Adressen.
- **Doku gegen Kit:** jede Option der vier Skripte in frischen Brains ausgeführt, Ausgaben
  und Exit-Codes wie beschrieben, Python 3.9 bricht ab. Alle lokalen Links gültig, alle 28
  externen URLs mit Status 200.
- **Setup** in sechs Fällen, jeweils mehrrundig: persönlich mit Jira und Anbindung,
  Team-Brain, alte Notizen mit Leerzeichen, Klammern, Umlauten und `&` im Namen, parallele
  Sessions mit Anbindung, schreibgeschützte Konfiguration und ein Auftrag mit nur Zielordner
  und Zweck. In allen Fällen kam die Fragerunde mit Vorschlägen, die Sicherungsfrage und der
  Abschluss erst nach der ersten Notiz. Bei abgelehnter Anbindung fielen Sicherung und
  erste Notiz in eine Runde. Alle Brains mit YAML-Frontmatter, ohne `index.md`/`log.md`,
  ohne Links mit Leerzeichen, Check ohne Befunde, Kit unverändert, erste Notiz nur mit
  Gesagtem und in genau einer Landkarte. Schreibgeschützte Konfiguration: Warnung schon im
  Probelauf, Abbruch ohne Änderung, Befehl für außerhalb. Gefunden und behoben: Bei
  abgelehnter Anbindung lief trotzdem ein Probelauf gegen die echte Konfiguration; eine
  Themenliste mischte Fachgebiete mit Abläufen und Beteiligten, die erste Notiz passte in
  zwei. Im Nachtest kein Probelauf mehr, die Liste nach Gegenstand; Grenzfälle wie
  `monitoring` neben `switching` blieben.
- **Parallele Sessions:** zwei gleichzeitige „Pack ins Brain“ in dieselbe Notiz. Getrennte
  Worktrees, der Konflikt entstand im Worktree, beide Ergänzungen blieben, kein Worktree
  übrig.
- **Pflegeabläufe** in einem Brain mit Fallen: Zweites Thema in allen drei Abläufen
  ausgelagert, Einschätzung ohne Namen erhalten oder durch eine Entscheidung ersetzt, nur
  eigene Pfade committet, Handänderung getrennt gesichert, Notiz über eigene Absprachen
  gestempelt, Recherche über einen Subagenten nur mit Seitenabruf. Gefunden und behoben:
  „ab ins Brain“ stempelte eine mitgenommene Notiz trotz offener Softwarefrage, weil
  `brain-input` pauschal „danach stempeln“ sagte; ein bloßer Arbeitsstand ohne Auftrag
  löste das Schreiben ins Brain aus. Im Nachtest beides nicht mehr.

Offen geblieben: Beim Bereinigen setzte der Agent einmal ein angenommenes Jahr zu einem
Datum ohne Jahr ein (im Bericht als Annahme genannt, in der Notiz nicht). Kurznamen der
Worktrees enthielten geschätzte statt echter Uhrzeiten; ein doppelter Name bricht ab statt
zu kollidieren.

## Grenzen

- Sessiontests zeigen, dass die Abläufe funktionieren, nicht, dass jedes Modell sie in
  jeder Lage gleich gut befolgt. Jeder Ablauf lief ein- bis dreimal, nicht in Serie.
  Kleine Ausschmückungen kamen auch in bestandenen Läufen vor, etwa ein zusätzlicher
  Halbsatz zum genannten Grund.
- In den Sessions waren Websuche und Seitenabruf nicht freigegeben. Die Recherche im
  Bereinigen lief deshalb ohne Abschirmung über die Shell oder fiel aus.
- Die globale Anbindung lief in den Sessiontests nur über `--home` mit einem Testordner,
  nicht in einem eigenen angemeldeten Konfigurationsordner.
- Windows ist nur über die CI geprüft, nicht in echten Sessions.
- Die Desktop-App, Editor-Erweiterungen und andere Oberflächen sind nicht geprüft.
