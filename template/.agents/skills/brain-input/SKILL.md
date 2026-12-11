---
name: brain-input
description: Sichtet den aktuellen Chat, ordnet jeden dauerhaft nützlichen Fund einem Ziel zu (Brain, Repo, Aufgabe oder weglassen), schreibt direkt und sorgfältig und schließt mit einem festen Satz, wenn der Chat gelöscht werden kann. Auslösen bei „ab ins Brain“, „Brain Input“, „ins Brain“, „pack das ins Brain“, „Chat abschließen“.
---

# Erkenntnisse aus dem Chat ins Brain

Am Ende einer Arbeitssession festhalten, was aus diesem Chat später noch gebraucht wird,
und zwar dort, wo man es beim Arbeiten wiederfindet. Nennt die Person mittendrin eine
einzelne Sache, gilt derselbe Ablauf nur für diese Sache. Ohne Rückfrage diesem Ablauf folgen.

Arbeite im Brain, zu dem diese Datei gehört, auch wenn die Session in einem anderen
Projekt läuft. Lies vorher [grundhaltung](../../rules/grundhaltung.md),
[ablage-ziel](../../rules/ablage-ziel.md) und [arbeitsweise](../../rules/arbeitsweise.md),
beim Schreiben die übrigen Regeln nach Bedarf.

## 1. Sichten

- Den sichtbaren Chat durchgehen: Ergebnisse, Entscheidungen mit Grund, gelernte Fakten,
  Fallstricke, neue Kontakte, Aufgaben, die die Person selbst genannt hat.
- Abschlussberichte von Subagenten gehören dazu. Was du nicht gesehen hast, gibst du
  nicht als bekannt aus.
- Weglassen: reine Debugging-Zwischenschritte, nur für diese Session Relevantes, was schon
  im Brain steht, Vermerke über Weggefallenes.

## 2. Routen

Jeden Fund nach [ablage-ziel](../../rules/ablage-ziel.md) einordnen: Brain, Repo aus dem
Register, Aufgabensystem oder weglassen. Innerhalb des Brains nach
[ablage](../../rules/ablage.md): Wissen, Projektstand, Person.

## 3. Schreiben

- **Worktree zuerst**, wenn in `brain.json` `"worktrees": true` steht:
  `python3 Skripte/brain-worktree.py start brain-input-<MMTT-hhmm>` und alle Änderungen im
  ausgegebenen Pfad ([arbeitsweise](../../rules/arbeitsweise.md)).
- **Direkt, ohne Vorschau.** Erst suchen, dann in die passende Notiz an der richtigen
  Stelle einarbeiten. Widersprechende alte Aussagen ersetzen. Neue Notizen aus `Vorlagen/`,
  mit vollständigem Frontmatter und Eintrag in der Themenlandkarte (Linktext ist der Titel,
  siehe [links](../../rules/links.md)).
- **Nur Gesagtes und Belegtes.** Keine plausiblen Ergänzungen, die im Chat nicht vorkamen,
  auch keine eigenen Handlungsempfehlungen oder Beispiele
  ([ablage-ziel](../../rules/ablage-ziel.md), Punkt 5). Fehlendes als offen markieren und im
  Bericht fragen.
- **`sichtbarkeit` sofort setzen.** Personen oder Kunden identifizierbar: `vertraulich`.
  Nur im eigenen Arbeitsumfeld sinnvoll: `intern`. Allgemeines Fachwissen: `oeffentlich`.
  Privates ohne Arbeitsbezug: `privat`.
- **Datenschutz:** Wertungen über Personen sachlich formulieren, nicht aus dem Chat kopieren.
- **Mitgenommene Bereinigung:** Jede angefasste bestehende Notiz ohne `letzte-bereinigung`
  oder mit Datum älter als vier Wochen läuft durch
  [brain-bereinigen](../brain-bereinigen/SKILL.md) (Einstieg „mitgenommen“). Gestempelt wird
  nur nach den Regeln in deren Abschluss: Bleibt eine Prüfgrenze oder eine Rückfrage zu einer
  Faktenaussage offen, bleibt das alte Datum. Was dir dabei an anderen Stellen auffällt,
  behebst du gleich mit.
- **Regeln für jede Brain-Session** („Nimm als Regel ins Brain: …“) gehören in die passende
  bestehende Datei unter `.agents/rules/` oder knapp in die `AGENTS.md`, nicht in eine
  Wissensnotiz. Die Regel steht an genau einem Ort, mit dem genannten Grund im selben Satz,
  als eigener Absatz oder Listenpunkt. `entscheidungen.md` bekommt nur dann eine Zeile, wenn
  die Regel den Aufbau des Brains grundsätzlich ändert. Eine neue Regeldatei nur mit eigener
  Zeile in der Regeltabelle der `AGENTS.md`, sonst lädt sie niemand.
- **Repo-Ziele** aus dem Register schreibst du nach den Regeln des Repos, mit der
  Öffentlich-Schranke.
- **Aufgaben** nur, wenn die Person sie selbst genannt hat, im Aufgabensystem und nach
  Dublettensuche. Deine eigenen Vorschläge für Folgearbeit nennst du nur im Bericht.

## Viel zu schreiben? Delegieren

Teuer ist die Arbeit im Brain (suchen, lesen, bereinigen), weil jeder Schritt in der
Hauptsession den ganzen langen Chat mitliest. Kann dein Werkzeug Subagenten starten und
stehen **drei oder mehr Funde** an oder ist eine Zielnotiz fällig zur Bereinigung (billig
per Textsuche nach `letzte-bereinigung:` prüfen, nicht durch Lesen der ganzen Notiz):

- Die Hauptsession sichtet und routet. Nur sie kennt den Chat.
- **Genau ein** Subagent schreibt, nicht mit dem kleinsten, schnellsten Modell: Fehler beim
  Einarbeiten landen sonst ungeprüft im Brain. Er bekommt eine verlustfreie
  Fundliste: Zielnotiz, Inhalt mit allen konkreten Fakten im Wortlaut (Zahlen, Pfade,
  Namen, Entscheidung und Grund), Sichtbarkeit, und was bewusst weggelassen wird.
- Steht in `brain.json` `"worktrees": true`, legt die Hauptsession vorher den Worktree an
  (`brain-worktree.py start`) und gibt dem Subagenten dessen Pfad mit. Er schreibt nur dort.
- Auftrag: diese Datei ab Schritt 3 befolgen, committen, eine Zeile pro Datei, den
  Commit-Hash und alles Ungeklärte zurückmelden, **nicht** den Abschlusssatz schreiben.
- Ziehst du Inhalte von einer Notiz in eine andere um, prüft der Subagent die verschobenen
  Fakten in der Zielnotiz gegen die Quelle.
- Die Hauptsession prüft den Bericht gegen die Fundliste, bevor sie abschließt.

Sonst schreibt die Hauptsession selbst. Andere Subagenten schreiben nie ins Brain.

## 4. Abschließen

1. `python3 Skripte/brain-check.py` im Brain, eigene Befunde beheben.
2. Committen (und pushen, falls ein Remote existiert), siehe
   [arbeitsweise](../../rules/arbeitsweise.md). Bei `"worktrees": true` stattdessen
   `brain-worktree.py finish`. Der Abschlusssatz kommt erst nach einem erfolgreichen
   `finish`.
3. Kurze Liste: eine Zeile pro Datei („`Wissen/X.md` neu: …“, „`Projekte/Y.md`: Abschnitt
   Z ersetzt“), bewusst Weggelassenes in einem Satz, Entscheidungen mit Grund, offene Fragen
   (auch die aus mitgenommenen Bereinigungen). Keine Fragen, ob etwas verschlankt werden
   soll: entscheiden, umsetzen, nennen.
4. Erst wenn alles aus dem Chat wirklich steht, auch Repo-Ziele und Aufgaben, als letzten
   Satz exakt:

> Alles ist im Brain, dieser Chat kann gelöscht werden.

„Steht“ heißt: im Brain committet, im Repo nach dessen Regeln abgelegt, im
Aufgabensystem angelegt. Ohne angebundenes Aufgabensystem gilt eine Aufgabe als
übertragen, sobald sie in deinem Bericht steht. Offene Rückfragen verhindern den Satz nur,
wenn ohne Antwort ein Fund aus dem Chat gar nicht abgelegt werden konnte (etwa ein unklarer
Begriff, der den Sinn ändert). Eine fehlende Begründung, die niemand genannt hat, ist als
offen markiert und hält den Satz nicht auf. Fehlt noch etwas, schreibst du den Satz nicht
und sagst, was offen ist. Du löschst selbst nie einen Chat.
