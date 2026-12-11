# Technischer Aufbau

Der Agent ruft nach Klärung der Angaben das Setup-Skript auf:

```sh
python3 scripts/setup_brain.py --target ~/MeinBrain --purpose "Wissen aus meiner Projektarbeit" --themes ki,organisation --tasks "Liste Aufgaben in meiner Aufgaben-App"
```

| Option | Standard | Bedeutung |
|---|---|---|
| `--target` | (Pflicht) | neuer oder leerer Ordner außerhalb des Kits |
| `--purpose` | (Pflicht) | Zweck, landet in `.agents/knowledge/profil.md` |
| `--context` | `personal` | `team` für ein gemeinsames Brain |
| `--themes` | `allgemein` | Themengebiete, durch Komma getrennt, Kleinbuchstaben ohne Umlaute; je eine Landkarte |
| `--tasks` | kein Aufgabensystem | wohin Aufgaben gehören, als Text |
| `--worktrees` | aus | parallele Sessions arbeiten in eigenen Git-Worktrees |
| `--no-git` | Git an | kein Git-Repository anlegen; nicht mit `--worktrees` kombinierbar, und die Commit-Regeln im Brain laufen dann ins Leere |
| `--knowledge-folder`, `--projects-folder`, `--maps-folder`, `--people-folder` | `Wissen`, `Projekte`, `MOCs`, `Personen` | eigene Ordnernamen |

Das Skript baut das Brain in einem temporären Ordner, ersetzt die Platzhalter der Vorlage,
prüft das Ergebnis und benennt es erst dann ins Ziel um. Danach legt es ein lokales
Git-Repository mit erstem Commit an, ohne Remote. Fehlen Git noch Name oder E-Mail,
unterbleibt der Commit mit einem Hinweis, statt dass Git eine Identität aus Login und
Rechnername erfindet. Landkarten heißen nach dem Themengebiet (`ki` wird `KI.md`,
`organisation` wird `Organisation.md`). Es ändert keine globale Konfiguration, installiert
nichts und überschreibt nichts. Ziele mit Inhalt, Ziele im Kit und Ziele, die selbst ein
symbolischer Verweis sind, werden abgelehnt. Das Skript endet mit Exit-Code 0 und
„Brain angelegt: …“ oder mit Exit-Code 2 und einer Meldung, die mit „Setup abgebrochen:“
beginnt. Mit Python unter 3.10 brechen alle Skripte des Kits sofort mit Exit-Code 1 und
einem Hinweis auf python.org ab, bevor sie etwas anlegen.

Nach dem Aufbau:

```sh
python3 ~/MeinBrain/Skripte/brain-check.py --summary
python3 ~/MeinBrain/Skripte/brain-anbinden.py --zugriff   # Probelauf der globalen Anbindung
```

## Der Check

`Skripte/brain-check.py` läuft im Brain ohne Argumente oder von außen mit `--root`.

| Ausgabe | Wann |
|---|---|
| ohne Option | Zusammenfassung, Befunde und Hinweise |
| `--summary` | nur die Zusammenfassung |
| `--json` | maschinenlesbar, inklusive `review_candidates` und `hints` |
| `--hook` | eine Zeile für einen Session-Start-Hook, immer Exit 0 |

Exit-Code 0 heißt keine Befunde, 1 Befunde, 2 ungültiger Aufruf oder Konfiguration.

Befunde: kaputte oder falsch geschriebene Links, fehlende Pflichtfelder, leere `tags` in
Wissensnotizen, ungültige Werte, ungequotete Werte mit `: ` im Frontmatter, Themengebiet
außerhalb der Liste, Listen in `AGENTS.md` und `brain.json` weichen voneinander ab,
Themengebiet ohne Landkarte, Wissensnotiz fehlt in ihrer Landkarte, offene Checkboxen,
`[[Wikilinks]]`, Links in Backticks, Personennotiz zu offen eingestuft, unersetzte
Platzhalter, defekte Skill-Zeiger oder Zeiger mit abweichender `description`. Hinweise:
Notizen über 9 KB (9000 Bytes), Markdown-Dateien außerhalb der Brain-Ordner, Datei- oder
Ordnernamen mit Leerzeichen oder Sonderzeichen.
`review_candidates` listet Notizen ohne `letzte-bereinigung` oder mit Datum älter als vier
Wochen, Themenlandkarten ausgenommen.

## `brain.json`

```json
{
  "schema_version": 1,
  "kit_version": "1.0.0",
  "context": "personal",
  "default_visibility": "intern",
  "folders": {"knowledge": "Wissen", "projects": "Projekte", "maps": "MOCs", "people": "Personen"},
  "themengebiete": ["ki", "organisation"],
  "worktrees": false
}
```

`default_visibility` hält die Standard-Einstufung fest, die auch die Vorlagen für Wissens-
und Projektnotizen setzen. Personennotizen starten mit `vertraulich`. Das
Ziel für Aufgaben steht nur in `AGENTS.md`, damit es keine zweite Stelle gibt, die
veraltet.

Ein neues Themengebiet: in `themengebiete` eintragen, in die Liste in `AGENTS.md` aufnehmen
und eine Landkarte mit passendem `themengebiet` anlegen. Das erledigt der Agent auf Zuruf
(„Nimm `recht` als Themengebiet auf“).
