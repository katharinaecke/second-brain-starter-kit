# Second Brain Starter Kit: Entwicklung

Dieses Repository ist die Vorlage, kein persönliches Brain. Führe das Setup nur bei
einem ausdrücklichen Einrichtungsauftrag aus. Das Ergebnis entsteht in einem separaten
Ordner. Ein bereits sichtbarer Vault ist niemals automatisch das Ziel.

## Orientierung

- `README.md`: Einstieg für Menschen, Voraussetzungen und Bedienung.
- `.claude/skills/brain-setup/SKILL.md`: Setup-Ablauf. Bei einem Einrichtungsauftrag
  diese Datei lesen und befolgen.
- `template/`: Dateien des erzeugten Brains. Dessen Einstieg steht in
  `template/AGENTS.md`, nicht in dieser Datei.
- `scripts/setup_brain.py`: deterministischer Aufbau in einem leeren Zielordner.
- `scripts/check_brain.py`, `scripts/brain_anbinden.py`, `scripts/brain_worktree.py`:
  werden als `Skripte/brain-check.py`, `brain-anbinden.py` und `brain-worktree.py` ins
  Brain kopiert.
- `scripts/check_kit.py`: prüft Skill-Metadaten, Claude-Zeiger, die Vorlage und verbotene
  Begriffe für die Veröffentlichung.
- `tests/`: Verhaltenstests mit temporären Vaults.
- `docs/`: Architektur, Werkzeuganbindung, Setup-Details, Übernahme vorhandener Notizen
  und Abnahmestand.

## Arbeitsregeln

- Eine Quelle pro Pflegeablauf: `template/.agents/skills/`. Claude-Zeiger verweisen
  darauf; keine zweite Anleitung in `.claude/` pflegen. Ändert sich eine `description`,
  den Zeiger unter `template/.claude/skills/` gleichziehen.
- Die Vorlage nutzt Platzhalter (`{{wissen}}`, `{{themen}}` …), die `setup_brain.py`
  ersetzt. Neue Platzhalter dort und in `check_kit.py` eintragen. In Links keine Platzhalter.
- Maßstab für Inhalte der Vorlage: die aktuelle Arbeitsweise eines produktiv genutzten Brains,
  verallgemeinert. Keine persönlichen Werkzeuge oder Firmenkonventionen als Voraussetzung.
- Zielsystem ist Claude Code. Der Ordner `.agents/` im Brain ist nur die Ablage für Regeln
  und Anleitungen, keine Zusage für andere Agenten.
- Deutsch im Inhalt, ASCII-Dateinamen, UTF-8 und LF. Relative Markdown-Links verwenden.
- Nur erfundene Beispiele. Keine Namen, persönlichen Pfade, internen Systeme oder
  Inhalte aus einem echten Brain übernehmen. Commits nur mit der Noreply-Adresse des
  veröffentlichenden Accounts.
- Änderungen am Kit autorisieren keine Änderung eines bestehenden Brains oder globaler
  Agentenkonfiguration. Neue externe Aktionen nur im beauftragten Umfang.
- Vor einem Commit: `python3 scripts/check_kit.py` und
  `python3 -m unittest discover -s tests -v` ausführen (unter Windows `python`).
- Nur eigene Dateien stagen. Keine alte Historie, Sicherungs-Tags oder Stashes pushen.
