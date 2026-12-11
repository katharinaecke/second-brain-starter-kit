# Claude Code anbinden

## Im Brain-Ordner

Öffne den Brain-Ordner in Claude Code. `CLAUDE.md` importiert `AGENTS.md`, den Einstieg mit
Navigation und Verweisen auf Regeln und Abläufe. Die Pflegeabläufe liegen unter
`.agents/skills/`, Claude Code findet sie über dünne Zeiger unter `.claude/skills/`.

| Weg | Beispiel |
|---|---|
| Natürliche Sprache | „Ab ins Brain“, „Brain optimieren“ |
| Expliziter Aufruf | `/brain-input`, `/brain-optimieren` |
| Ohne Skill-Auswahl | „Lies `.agents/skills/brain-input/SKILL.md` und befolge sie“ |

## Aus jedem Projekt: `brain-anbinden.py`

Damit die Abläufe in jedem Projekt verfügbar sind, braucht Claude Code zweierlei:
**Skill-Erkennung** (es kennt „ab ins Brain“) und **Dateizugriff** (es darf im Brain
schreiben). Das Skript im Brain richtet beides ein:

```sh
python3 Skripte/brain-anbinden.py --zugriff          # Probelauf: zeigt nur an
python3 Skripte/brain-anbinden.py --zugriff --apply  # ausführen
```

Unter Windows `python` statt `python3`. Statt `~/.claude` nutzt das Skript
`$CLAUDE_CONFIG_DIR`, wenn die Variable gesetzt ist. Claude Code legt dort laut Doku
Einstellungen ab und lädt in Version 2.1.332 auch Skills von dort (lokal beobachtet).
Dass es die `CLAUDE.md` dort liest, ist nicht dokumentiert und nicht geprüft.

| Ziel | Was entsteht |
|---|---|
| `~/.claude/skills/<skill>/SKILL.md` | dünner Zeiger mit Name und Beschreibung, verweist auf die Anleitung im Brain |
| `~/.claude/CLAUDE.md` | markierter Abschnitt „Second Brain“: wo es liegt, wann dort suchen |
| `~/.claude/settings.json` (mit `--zugriff`) | Brain in `permissions.additionalDirectories`, bei parallelen Sessions auch der Ordner `<Brain>-worktrees` daneben |
| `~/.claude/settings.json` (mit `--ohne-auto-memory`) | `autoMemoryEnabled: false`: Claude Code legt dann keine eigenen Notizen pro Projekt an (Auto-Memory, standardmäßig an), Festgehaltenes landet im Brain |

Eigenschaften:

- **Probelauf als Standard.** Geschrieben wird nur mit `--apply`. Ausnahme:
  `--aktualisieren` zieht bereits angebundene Ziele sofort nach.
- **Sicherung vor der ersten Änderung.** Eine bestehende `CLAUDE.md` oder `settings.json`
  wird einmalig als `CLAUDE.md.vor-brain-anbindung` bzw. `settings.json.vor-brain-anbindung`
  kopiert. Geschrieben wird atomar über eine temporäre Datei. In `CLAUDE.md` bleiben
  Zeilenenden (CRLF) und ein BOM erhalten. `settings.json` wird als formatiertes JSON neu
  geschrieben (zwei Leerzeichen Einrückung, LF, ohne BOM), die Inhalte bleiben. Ist eine
  Datei ein Symlink (etwa aus einem Dotfiles-Repo), schreibt das Skript in die Zieldatei,
  und die Sicherung liegt neben ihr.
- **Fremdes bleibt unberührt.** Zeiger tragen eine Marke mit dem Brain-Pfad. Der
  Abschnitt in `CLAUDE.md` steht zwischen eigenen Markern, der Rest der Datei bleibt.
  Übersprungen und gemeldet werden: ein gleichnamiger eigener Skill ohne Marke, ein
  Abschnitt, der zu einem anderen noch vorhandenen Brain gehört, fehlende oder doppelte
  Marken, eine `CLAUDE.md`, die nicht als UTF-8 gespeichert ist, und eine nicht lesbare
  `settings.json` (etwa mit Kommentaren). Dann endet das
  Skript mit „Unvollständig“ und Exit-Code 1, denn ein Teil der Anbindung fehlt. Es gibt
  immer nur ein global angebundenes Brain.
- **Fehler beim Schreiben** (Datei gesperrt, keine Rechte): Exit-Code 2 mit der Liste der
  schon geschriebenen Dateien. Ursache beheben und erneut ausführen.
- **Nachziehen:** Nach Änderungen an Skill-Namen oder -Beschreibungen `--aktualisieren`.
  `--check` schreibt nichts und meldet „Nicht global angebunden“, „aktuell“, „veraltet“
  oder „unvollständig“, die letzten beiden mit Exit-Code 1. Steht das Brain schon in
  `additionalDirectories`, prüfen `--check` und `--aktualisieren` den Ordnerzugriff mit,
  etwa wenn parallele Sessions später eingeschaltet wurden. Aus einem Session-Worktree
  aufgerufen, bindet das Skript immer die Hauptkopie an.
- **Rückgängig:** `--entfernen` zeigt an, was entfernt würde, `--entfernen --apply`
  entfernt es, mit `--zugriff` auch die Ordnereinträge. Hat erst die Anbindung
  `CLAUDE.md` oder `settings.json` angelegt, verschwinden sie wieder ganz.
  `autoMemoryEnabled` wird nicht zurückgesetzt, weil das Skript nicht weiß, ob es vorher
  schon so eingestellt war: bei Bedarf die Zeile in `settings.json` löschen.
- **Brain verschieben:** vorher im alten Ordner `--entfernen --zugriff --apply`, danach
  im neuen Ordner anbinden. Ist es schon verschoben, ersetzt das Skript Zeiger und
  Abschnitt des alten Pfads selbst. Den alten Pfad in `additionalDirectories` löschst du
  dann von Hand, weil das Skript fremde Einträge nicht anfasst.
- **Brain löschen:** erst `--entfernen --zugriff --apply`, dann den Ordner löschen.

Danach eine neue Session starten. Neue Skills erkennt Claude Code zwar auch in einer
laufenden Session (sonst `/reload-skills`), den Abschnitt in `CLAUDE.md` und den
Ordnerzugriff aber sicher erst in einer neuen.

### Prüfen

In einer neuen Session in einem anderen Projekt:

1. Steht der Skill in der Liste (`/` eingeben)?
2. Liest Claude bei „ab ins Brain“ die Anleitung aus dem Brain-Pfad, nicht eine
   gleichnamige andere? Konto- oder Plugin-Skills gleichen Namens können auftauchen, dann
   gilt der tatsächlich geladene Pfad.
3. Landet die Änderung im Brain und wird dort committet?

## In einer Sandbox oder einem Container

Viele nutzen Claude Code abgeschottet, etwa mit der eingebauten Sandbox, in einem
Docker-Container oder einem Devcontainer. Jede dieser Umgebungen gibt andere Ordner frei,
das Kit setzt keine bestimmte voraus. Drei Dinge gilt es zu prüfen:

- **Ist das Brain erreichbar?** Der Brain-Ordner muss in der Umgebung sichtbar und
  beschreibbar sein, sonst kann der Agent weder lesen noch ablegen.
- **Welche Claude-Konfiguration gilt?** Die Anbindung schreibt in die Konfiguration, die
  die laufende Session nutzt (`Schreibe: …` in der Ausgabe nennt den Ordner). In einer
  Sandbox ist das oft eine andere als auf deinem Rechner oder sie ist schreibgeschützt.
  `brain-anbinden.py` prüft vor dem Schreiben die Rechte und bricht ohne halbe Änderungen
  ab, `--check` weist darauf hin. Dann den Befehl außerhalb im Terminal ausführen, und zwar
  für die Konfiguration, die die Sandbox tatsächlich liest.
- **Parallele Sessions:** Der Ordner `<Brain>-worktrees` liegt neben dem Brain. Ist nur der
  Brain-Ordner freigegeben, bricht `brain-worktree.py start` mit einem Hinweis ab, bevor es
  etwas ändert. Den Ordner daneben zusätzlich freigeben oder parallele Sessions ausschalten.

## Hooks (optional)

Das Kit installiert keine Hooks. Nützlich ist ein Session-Start-Hook, der den Zustand des
Brains in jede Session gibt, in `~/.claude/settings.json`:

```json
{"hooks": {"SessionStart": [{"hooks": [{"type": "command",
  "command": "python3 \"<Brain>/Skripte/brain-check.py\" --hook", "timeout": 30}]}]}}
```

`--hook` gibt eine Zeile mit Notizzahl, Befunden und fälligen Bereinigungen aus und endet
immer mit Exit-Code 0, in UTF-8. Unter Windows `python` statt `python3`. Vor dem
Eintragen die aktuelle Hook-Doku prüfen.

## Weitere Oberflächen

Geprüft ist das Kit mit Claude Code im Terminal. Die Desktop-App und die
Editor-Erweiterungen lesen dieselben Dateien, laden aber nicht zwingend alle Skills. Dort
mit `/skills` kontrollieren, ob `brain-input` und die anderen Abläufe erscheinen. Claude-Chat
ohne Dateizugriff und Cowork sind nicht unterstützt.

## Offizielle Referenzen

Geprüft am 09.12.2026; Versionen können sich unterscheiden.

- [Claude Code Skills](https://code.claude.com/docs/en/skills): Fundorte und Metadaten.
- [Claude Code Settings](https://code.claude.com/docs/en/settings) und
  [`.claude`-Ordner](https://code.claude.com/docs/en/claude-directory): Ablage der
  Einstellungen, `CLAUDE_CONFIG_DIR`.
- [Settings-Referenz](https://code.claude.com/docs/en/settings-reference):
  `permissions.additionalDirectories`.
- [Permissions](https://code.claude.com/docs/en/permissions): Zusatzordner geben
  Dateizugriff.
- [Claude Code Memory](https://code.claude.com/docs/en/memory): `CLAUDE.md`, Importe mit
  `@`, Auto-Memory und `autoMemoryEnabled`.
- [Umgebungsvariablen](https://code.claude.com/docs/en/env-vars): Die `CLAUDE.md`
  zusätzlicher Ordner aus `--add-dir` lädt Claude Code standardmäßig nicht
  (`CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD`). Für Ordner aus
  `additionalDirectories` steht es nicht ausdrücklich dort. Darum sagt der Abschnitt in
  `~/.claude/CLAUDE.md`, wo das Brain liegt.
- [Claude Code Hooks](https://code.claude.com/docs/en/hooks): Ereignisse und Konfiguration.
