# Arbeitsweise

> Nur laden, wenn du im Brain schreibst. Gilt auch, wenn du aus einem anderen Projekt
> heraus arbeitest: Dann beziehen sich alle Pfade und Git-Befehle auf den Brain-Ordner.

## Jede Änderung landet in Git

Das Brain ist ein Git-Repository. Erst ein Commit macht eine Änderung nachvollziehbar und
umkehrbar.

- **Vor dem ersten Schreiben** `git status` im Brain ansehen. Liegen dort Änderungen, die
  nicht von dir stammen (etwa aus dem Editor der Person), zuerst getrennt committen:
  „Brain: offene Änderungen gesichert“. So vermischt sich nichts.
- **Am Ende jedes Pflegelaufs** alle eigenen Änderungen committen, mit einer Nachricht,
  die sagt, was sich inhaltlich geändert hat. Ein Pflegelauf gilt erst danach als erledigt.
- **Nur die eigenen Pfade committen:** `git -C <Brain> add -- <Pfade>` und
  `git -C <Brain> commit -m "…" -- <Pfade>`, nicht `git add -A`. Danach mit
  `git -C <Brain> show --stat HEAD` prüfen, dass nur deine Dateien drin sind. Ohne Worktrees
  kann eine parallele Session sonst ihre halbfertigen Änderungen in deinem Commit
  wiederfinden. Die getrennte Sicherung fremder Änderungen vor dem ersten Schreiben ist die
  einzige Ausnahme.
- **Hat das Brain einen Remote** (`git remote -v`), nach dem Commit pushen. Der Remote ist
  die vereinbarte Sicherung. Einen Remote richtest du nur auf ausdrücklichen Auftrag ein.
- **Rückgängig machen** nur mit `git revert <Commit>`, nie mit `reset --hard` oder
  Force-Push. So bleibt auch die Korrektur nachvollziehbar.
- Git-Befehle einzeln und mit `git -C <Brain-Ordner>` ausführen, statt lange Ketten aus
  Verzeichniswechseln, Schreiben und Commit. Das bleibt für Berechtigungsabfragen prüfbar.

## Parallele Sessions

Steht in `brain.json` `"worktrees": true`, arbeiten oft mehrere Agenten-Sessions
gleichzeitig am Brain. In einer gemeinsamen Arbeitskopie überschreiben sie sich still.
Dann hat jede Session ihren eigenen Git-Worktree:

- **Einschalten auf Wunsch:** in `brain.json` `"worktrees": true` setzen, committen, dann
  `python3 Skripte/brain-anbinden.py --check` und bei „veraltet“ `--aktualisieren`, damit der
  Worktree-Ordner neben dem Brain Zugriff bekommt.
- **Vor dem ersten Schreiben:** `python3 Skripte/brain-worktree.py start <kurzname>`
  (aus `a-z`, `0-9` und `-`, mit Datum und Uhrzeit, z. B. `brain-input-1204-0930`, damit
  parallele Sessions nie denselben Namen nutzen). Das Skript sichert offene Änderungen,
  legt den Worktree neben dem Brain an und gibt seinen Pfad aus. **Alle Änderungen gehen
  in diesen Pfad**, auch der Check läuft dort.
- **Am Ende:** `python3 Skripte/brain-worktree.py finish <kurzname> -m "…"`. Das Skript
  committet, führt mit dem Hauptstand zusammen, pusht bei vorhandenem Remote und entfernt
  den Worktree. Erst nach erfolgreichem `finish` gilt eine Änderung als abgelegt.
- **Konflikt (Exit-Code 2):** Das Skript nennt Dateien und Ordner. Dort lösen (bei
  Ergänzungen beide Seiten behalten, bei zwei neuen Notizen zum selben Thema gegenseitig
  verlinken oder zusammenlegen), committen und `finish` erneut aufrufen.

Ohne diese Einstellung arbeitest du direkt im Brain-Ordner.

## Prüfen

- Nach Änderungen `python3 Skripte/brain-check.py` im Brain ausführen und eigene mechanische
  Befunde beheben. Ein grüner Check sagt nichts über Wahrheit oder Nutzen.
- Ein abgewiesener oder abgebrochener Befehl ist kein ausgeführter Check. Ehrlich melden.

## Skripte statt Rohdaten

- Wiederkehrende Auswertungen über viele Notizen gehören als kleines Skript nach
  `Skripte/`. Das Skript filtert und liefert eine kompakte Liste, du übernimmst das Urteil.
  Keine großen Dateimengen selbst durchlesen.
- Schreibende Massenänderungen über mehr als etwa fünf Dateien zeigen zuerst die Auswahl
  (Probelauf als Standard, Schreiben erst mit `--apply`). Der Probelauf läuft durch
  denselben Code und lässt nur das Schreiben aus, keine zweite Simulationslogik.

## Nach Skill-Änderungen

Ändert sich die `description` einer Datei unter `.agents/skills/`, den Zeiger unter
`.claude/skills/<name>/SKILL.md` gleichziehen; der Check meldet Abweichungen. Ein neuer
Skill braucht einen Zeiger und eine Zeile in der Tabelle in `AGENTS.md`. Ist das Brain
global angebunden, danach
`python3 Skripte/brain-anbinden.py --aktualisieren` ausführen, damit Name und Beschreibung
auch in den globalen Zeigern stimmen. Bei Worktrees erledigt das `finish` automatisch.

## Ein neues Themengebiet

Nur nach Rückfrage bei der Person ([frontmatter.md](frontmatter.md)). Dann an drei Stellen
im selben Lauf: `themengebiete` in `brain.json`, die Liste in `AGENTS.md` und eine neue
Landkarte in `{{mocs}}/` aus einer bestehenden kopiert. Der Check meldet eine fehlende
Landkarte und Abweichungen zwischen den beiden Listen.
