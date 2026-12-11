# Einstieg in dieses Second Brain

> Für dich als Agent. Claude Code lädt diese Datei über `CLAUDE.md` in jede Session, die
> im Brain-Ordner startet. Aus anderen Projekten führt der Abschnitt in
> `~/.claude/CLAUDE.md` hierher. Darum steht hier vor allem Navigation. Schreibregeln liegen in
> `.agents/rules/` und werden erst beim Schreiben geladen.

Zweck und Nutzung dieses Brains stehen in `.agents/knowledge/profil.md`. Lies die Datei,
wenn du einschätzen musst, was hier hineingehört.

## So findest du, was du brauchst

1. **Dateinamen suchen:** `{{wissen}}/*Stichwort*.md`, `{{personen}}/Vorname*.md`.
2. **Inhalt suchen:** nach Begriffen, nach `themengebiet: <gebiet>` oder nach
   `^description:` für eine Kurzübersicht eines Ordners.
3. **Themenlandkarte** in `{{mocs}}/` als Einstieg in ein Themengebiet.

Erst dann gezielt die gefundenen Notizen lesen. Lade nie das ganze Brain. Findet eine
Suche unerwartet nichts, die Schreibweise variieren und eine zweite Suchart probieren, bevor
du „steht nicht im Brain“ sagst oder eine neue Notiz anlegst. Bei Fragen zur
Arbeitsweise der Person, zu früheren Entscheidungen oder zu Fachwissen zuerst hier suchen,
bevor du extern recherchierst oder rätst. Antworten aus dem Brain nennen den Pfad der
Quellnotiz, damit die Person nachlesen kann.

## Wo liegt was

- **`{{wissen}}/`**: wiederverwendbares Wissen, eine Notiz pro Thema, flach.
- **`{{projekte}}/`**: aktueller Stand, Entscheidungen und offene Sachpunkte laufender Themen.
- **`{{mocs}}/`**: eine Themenlandkarte pro `themengebiet`.
- **`{{personen}}/`**: Menschen, mit denen die Person fortlaufend arbeitet.
- **`Vorlagen/`**: Startdateien für neue Notizen.
- **`.agents/`**: `rules/` (Schreibregeln), `skills/` (Pflegeabläufe),
  `knowledge/` (Profil).
- **`Skripte/`**: `brain-check.py` (mechanischer Check), `brain-anbinden.py` (globale
  Anbindung an Claude Code), `brain-worktree.py` (parallele Sessions). Aufruf mit
  `python3`, unter Windows mit `python`.

**Themengebiete** (genau eines pro Wissensnotiz, geschlossene Liste in `brain.json`,
hier gespiegelt; der Check vergleicht beide): {{themen}}.

**Aufgaben** gehören nicht ins Brain. Ziel für Aufgaben: {{aufgaben}}.

## Pflegeabläufe

Erst die Anleitung lesen, dann handeln. Verbindliche Stopps stehen nur dort. Die
Anleitungen liegen unter `.agents/skills/`, Claude Code findet sie über die Zeiger unter
`.claude/skills/`.

| Auftrag (Beispiele) | Anleitung |
|---|---|
| „Ab ins Brain“, „Brain Input“, „Chat abschließen“ | [brain-input](.agents/skills/brain-input/SKILL.md) |
| „Notiz bereinigen“, „Notiz prüfen“ | [brain-bereinigen](.agents/skills/brain-bereinigen/SKILL.md) |
| „Brain optimieren“, „Brain-Check“ | [brain-optimieren](.agents/skills/brain-optimieren/SKILL.md) |

Ein Pflegeauftrag erlaubt direkte, geprüfte Änderungen in diesem Brain, mit Commit am
Ende und Push, wenn ein Remote eingerichtet ist. Ohne Pflegeauftrag oder ausdrücklichen
Wunsch schreibst du nicht ins Brain: Erzählt die Person nur von ihrer Arbeit, ist das noch
kein „ab ins Brain“. Veröffentlichungen, globale Konfiguration und fremde Repos außerhalb des Registers
in `.agents/rules/ablage-ziel.md` sind davon nicht gedeckt.

## Regeln beim Schreiben

Nur die gerade nötige Datei laden:

| Datei | Deckt ab |
|---|---|
| `.agents/rules/grundhaltung.md` | Wer schreibt, entscheiden statt fragen, sofort beheben |
| `.agents/rules/ablage-ziel.md` | Brain, Repo, Aufgabe oder weglassen; Öffentlich-Schranke; Zielregister |
| `.agents/rules/ablage.md` | Ordner, Aufgaben, Personen, Verdichten, Themenlandkarten |
| `.agents/rules/schreiben.md` | Checkliste, Form, haltbare Aussagen, Datenschutz |
| `.agents/rules/frontmatter.md` | Pflichtfelder, `type`, `sichtbarkeit`, `themengebiet` |
| `.agents/rules/links.md` | Linkformat, Kontext-Halbsatz, `## Verwandt` |
| `.agents/rules/arbeitsweise.md` | Git, parallele Sessions, Check, Skripte, neues Themengebiet |
| `.agents/rules/recherche.md` | Externe Recherche, Quellen, Umgang mit Seitenabrufen |
| `.agents/rules/entscheidungen.md` | Warum das alles so ist |

**Bei Konflikt gilt diese Datei.** Steht eine Regel hier und in `.agents/rules/`
verschieden, ist das ein Fehler: die Regel an einen Ort verschieben.
