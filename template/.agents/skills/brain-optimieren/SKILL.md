---
name: brain-optimieren
description: Gesundheitscheck des Brains mit brain-check.py, Behebung der Befunde und drei Bereinigungen nach brain-bereinigen. Tiefen-Modus prüft zusätzlich, ob Agenten mit wenig Lesen verlässliche Antworten finden. Auslösen bei „Brain optimieren“, „Brain-Check“, „Brain aufräumen“; Tiefen-Modus bei „großer Brain-Review“, „ist mein Brain noch effektiv“.
---

# Brain optimieren

Ziel: Agenten finden mit wenig gelesenem Kontext verlässliches Wissen. Ein sauberer Check
allein belegt das nicht.

## Modus

- **Standard:** mechanische Pflege plus drei Bereinigungen.
- **Tiefen-Modus:** bei ausdrücklichem Wunsch nach einem großen Review. Standard plus
  Such- und Architekturprüfung.

Den Modus in einem Satz nennen und beginnen. Keine routinemäßige Rückfrage.

## Standard

1. **Ausgangslage:** `git status` im Brain. Fremde, nicht committete Änderungen schützen
   (zuerst getrennt committen, siehe [arbeitsweise](../../rules/arbeitsweise.md)).
   Bei `"worktrees": true` jetzt `python3 Skripte/brain-worktree.py start
   optimieren-<MMTT-hhmm>` und alle Änderungen im ausgegebenen Pfad.
   `python3 Skripte/brain-check.py` ausführen und die Zahlen festhalten. Ein Startfehler
   oder eine ungültige Konfiguration ist kein sauberes Brain: erst die Ursache klären.
2. **Befunde beheben.** Der Report liefert Kandidaten, keine Befehle. Echte Fehler bei Links,
   Groß-/Kleinschreibung, Metadaten, Themenlandkarten und Skill-Zeigern korrigieren. Eine
   offene Checkbox ist eine Aufgabe: übertragen oder im Bericht nennen, dann entfernen. Ein
   toter Link zeigt nur dann auf eine andere Notiz, wenn sein Ziel umbenannt wurde (vorher
   danach suchen). Sonst wird er Klartext: Der Linktext bleibt als normaler Text stehen,
   ohne Vermerk über die fehlende Notiz. Behauptet der Satz dann etwas, das es nicht gibt
   („Details stehen in X“), streichst du den Satz. Keine Werte oder Sätze
   aus anderen Notizen herüberholen, um den Check grün zu machen. Keine künstlichen
   Querlinks. Befunde beheben ist keine Bereinigung: `letzte-bereinigung` bleibt dabei
   unverändert.
3. **Drei Dateien bereinigen** nach [brain-bereinigen](../brain-bereinigen/SKILL.md):
   zuerst die größte Notiz über 9 KB, die auch in `review_candidates` steht (sonst käme
   eine lange, zusammenhängende Notiz bei jedem Lauf wieder dran), dann die ersten aus
   `review_candidates`, bis drei erreicht sind. Im kleinen, frischen Brain ist eine leere
   Liste normal. Gestempelt wird nur nach den Regeln im Abschluss von brain-bereinigen:
   Softwareaussagen ohne Quellenprüfung halten das Datum.
4. **Pflege-Skills abgleichen**, wenn sich unter `.agents/` seit dem letzten Optimieren
   etwas geändert hat (`git log --oneline -- .agents/`): die geänderten Skills und Regeln
   gegen die übrigen auf widersprüchliche Abläufe, Schwellen und Verweise prüfen. Sonst im
   Bericht „Skills unverändert“ nennen. Dann `python3 Skripte/brain-anbinden.py --check`
   ausführen: Meldet es „veraltet“, mit `--aktualisieren` beheben. Die Konfiguration unter
   `~/.claude/` liest du dafür nicht selbst. Den Stand der Anbindung nur so melden, wie das
   Skript ihn ausgibt.
5. **Gegenprüfen und abschließen:** Check erneut, Diff auf unbeabsichtigte Änderungen,
   nur die eigenen Pfade committen (bei `"worktrees": true` über `brain-worktree.py`, bei
   Remote mit Push).
   Berichten: behoben, bewusst gelassen, Grenzen der Prüfung.

### Report richtig lesen

- Größe über 9 KB ist ein Prüfhinweis. Ein zweites Thema auslagern, ein zusammenhängender
  Inhalt darf lang sein.
- Ein Dateiname mit Leerzeichen oder Sonderzeichen: umbenennen und alle Links darauf
  nachziehen (Suche nach dem alten Namen), danach Check.
- Wenige oder fehlende Links sind kein Maß für Nutzung und allein kein Löschgrund.
- `AGENTS.md` wird in jede Session geladen. Wächst sie über etwa 10 KB, Details in
  Regeln oder Notizen auslagern.
- Ein Bereinigungsdatum dokumentiert einen Prüflauf, keine heutige Wahrheit jeder Aussage.

## Tiefen-Modus

### 1. Reale Fragen bis zur Antwort verfolgen

Drei bis fünf typische Fragen vorher festhalten, dazu die erwartete Antwort und die
Notiz, in der sie stehen sollte. Darunter eine sinngemäße Formulierung und ein Fall mit
möglichem Widerspruch oder fehlendem Wissen. Dann ohne das ganze Brain zu laden über
Dateinamen, Textsuche oder Landkarte suchen. Je Frage protokollieren: Suchweg, gelesene
Dateien, Antwortbeleg, Fehler oder Unsicherheit.

Eine Probe im bereits informierten Chat ist ein geführter Durchgang, kein unabhängiger
Test. Für belastbare Aussagen dieselben Fragen in einer frischen Session stellen.

### 2. Inhalt und Aufbau beurteilen

- **Redundanz:** ähnliche Titel und Tags als Kandidaten, vor dem Zusammenlegen den Zweck
  beider Notizen lesen.
- **Frische:** schnelllebige Aussagen auf Quelle und Stand prüfen. Eine eigene
  Zusammenfassung ist kein unabhängiger Beleg.
- **Navigation:** Große Landkarten nach Aufgaben gliedern. Unterkarten erst bei erkennbarer
  Suchlast, ohne neues Themengebiet.
- **Ablagegrenzen:** Liegt Repo-Wissen oder Aufgabenstand im Brain? Nach
  [ablage-ziel](../../rules/ablage-ziel.md) umziehen.
- **Datenschutz:** eine kleine begründete Stichprobe sensibler Notizen auf unnötige Details.

Pro Befund: Beleg, Auswirkung, umgesetzte Korrektur oder begründete Empfehlung. Keine
Umstellung des ganzen Brains wegen eines neuen Begriffs oder einer Anbieterbehauptung.

### 3. Umfeld (nur bei Wunsch oder konkretem Anlass)

Aktuelle Primärquellen der letzten ein bis drei Monate zu Second-Brain- und
Agenten-Wissensbasen suchen, nach [recherche](../../rules/recherche.md). Nur öffentliche
Suchbegriffe senden. Je Idee entscheiden:
übernehmen, beobachten oder für dieses Brain ohne Nutzen. Neue Grundsatzregeln nach
[entscheidungen](../../rules/entscheidungen.md) mit Grund festhalten.
