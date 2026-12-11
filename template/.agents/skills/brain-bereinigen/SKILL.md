---
name: brain-bereinigen
description: Prüft eine Brain-Notiz oder Skill-Datei nach dem Verfahren F1–F6 (gebraucht? kürzen? stimmt es? Metadaten? Datenschutz? Regel ableiten?) und setzt Korrekturen direkt um. Läuft mitgenommen beim Schreiben in fällige Notizen und als Pensum von brain-optimieren. Auslösen bei „Notiz bereinigen“, „Brain-Notiz prüfen“, „bereinige <Datei>“.
---

# Eine Notiz bereinigen

**Ziel jeder Bereinigung ist eine kleinere Notiz, in der nur noch steht, was heute gilt
und gebraucht wird.** Ein gutes Brain wird aktiv verschlankt. Aufwand, etwa viele Links
umzubiegen, ist kein Grund gegen eine richtige Kürzung oder Löschung.

Lies [grundhaltung](../../rules/grundhaltung.md), [ablage](../../rules/ablage.md) und
[schreiben](../../rules/schreiben.md).

## Umfang und Auswahl

- **Im Umfang:** die Inhaltsordner aus `brain.json` sowie `.agents/skills/` und
  `.agents/knowledge/`. Nicht: `Vorlagen/`, `Skripte/`, `.agents/rules/`.
- **Einstiege:**
  - *Genannt:* Die Person nennt eine Datei.
  - *Mitgenommen:* Ein Schreiblauf fasst eine bestehende Notiz ohne `letzte-bereinigung`
    oder mit Datum älter als vier Wochen an. Jede solche Notiz durchläuft F1–F6.
  - *Pensum:* Aus [brain-optimieren](../brain-optimieren/SKILL.md) drei Dateien, Auswahl dort.
  - Sonst eine Datei aus `review_candidates` von `python3 Skripte/brain-check.py --json`:
    ohne Datum zuerst, dann das älteste.
- Dateien unter `.agents/skills/` und `.agents/knowledge/` prüfst du nur, wenn sie genannt
  werden oder beim Skill-Abgleich von brain-optimieren auffallen. Der Check schlägt sie
  nicht vor, Skill-Dateien tragen kein `letzte-bereinigung`.
- Dateien mit fremden, nicht committeten Änderungen (`git status --porcelain`) überspringen.
  Dort arbeitet gerade jemand.

## Arbeitsmodus

Du beantwortest F1–F6 selbst und setzt direkt um: kürzen, korrigieren, verdichten,
Duplikate auf Zeiger, Fakten gegen Quellen prüfen, Metadaten setzen. Kein Vorlegen des
Volltexts, keine Einzelfragen. Was dir in anderen Dateien auffällt, behebst du mit.
Gefragt wird nur in den Fällen aus [grundhaltung](../../rules/grundhaltung.md), gebündelt am
Ende. Im mitgenommenen Einstieg landen die Fragen in der Abschlussliste des Laufs, der die
Bereinigung ausgelöst hat.

Vorher die Datei ganz lesen, dazu ihren Eintrag in der Themenlandkarte, und genannte
Pfade, Werkzeuge, Repos und Skripte darauf prüfen, ob es sie noch so gibt. Kurz vor dem
Schreiben die Datei neu lesen: Eine parallele Session kann sie inzwischen geändert haben.

## F1: Wird die Datei noch gebraucht?

- **Zuerst über Behalten oder Löschen entscheiden**, dann erst überarbeiten. Eine
  korrigierbare Notiz ist nicht automatisch eine benötigte. Einen Löschkandidaten nicht
  erst umformulieren, vervollständigen oder stempeln. Dringende Datenschutzkorrekturen
  trotzdem sofort.
- Löschkandidaten aktiv suchen: Ideen mit entfallenem Anlass, Platzhalter ohne Nutzen,
  Duplikate ohne eigenen Informationswert.
- **Vor dem Löschen** den Dateinamen über das ganze Brain suchen, nicht nur die sichtbaren
  Links. Backlinks auf Klartext umbiegen oder entfernen, bleibendes Wissen vorher retten.
  Eine Notiz, die die Person selbst angelegt hat, löschst du nur mit ihrer Zustimmung.
- Viele Backlinks allein sind kein Grund zum Behalten.
- Links auf nie geschriebene Notizen werden Klartext, in `## Verwandt` fällt die ganze
  Zeile weg.
- Endet ein Projekt oder eine Rolle: Interna löschen, Allgemeingültiges in Wissensnotizen
  retten, höchstens eine kurze Orientierungsnotiz behalten und `AGENTS.md`, Regeln und
  Landkarten nach dem alten Namen durchsuchen.
- **Nach dem Löschen** zusätzlich nach markanten Begriffen der Notiz suchen, nicht nur nach
  dem Dateinamen. Ein Vermerk „(gelöscht)“ an einer Fundstelle ist kein Ersatz dafür, die
  Stelle umzuschreiben.

## F2: Sollte sie gekürzt werden?

- Veraltete Beispiele, Wiederholungen, Chronik und wer-sagte-was entfernen. Beim Verdichten
  nichts aufwerten: Aus „X meinte“ wird keine Entscheidung
  ([ablage-ziel](../../rules/ablage-ziel.md), Punkt 5).
- Vermerke über Weggefallenes streichen („gibt es seit … nicht mehr“, „früher hieß …“).
- Aufräumprotokolle sind selbst Ballast. Die Entscheidung bleibt, wenn sie künftige
  Änderungen steuert, der Vorgang steht im Git-Log.
- Gespiegelten Status aus anderen Werkzeugen entfernen.
- Zwei Themen: aufteilen, nach [ablage](../../rules/ablage.md). Das zweite Thema nur
  löschen statt auslagern, wenn es nach F1 nicht mehr gebraucht wird, mit Grund im Bericht.
  Dass es sich nicht prüfen lässt, ist kein Löschgrund, sondern ein offener Punkt.
- Im Bericht sagen, was wegfiel und warum. Keine ungemessenen Umfangszahlen behaupten.

## F3: Stimmt der Inhalt noch?

Aktiv faktenprüfen, nicht nur Pfade durchwinken. Korrigieren heißt: Falsches streichen
oder durch den belegten Fakt ersetzen. An seine Stelle tritt keine eigene Empfehlung oder
Regel, und Lücken füllst du nicht mit Plausiblem ([ablage-ziel](../../rules/ablage-ziel.md),
Punkt 5). Was fehlt, steht als offene Frage im Bericht.

- **Primärquelle selbst öffnen**: Produktseite, Doku, Repo. Externe Recherche nach
  [recherche](../../rules/recherche.md), auch die dort verlangte Meldung, wenn keine
  Abschirmung möglich war. Was auf diesem Rechner
  installiert ist, belegt keine allgemeine Aussage. Bevor du „steht nicht mehr in
  der Doku“ schreibst, die Nachbarseiten prüfen. Ist ein Fakt umgezogen, den neuen Ort
  eintragen.
- **Link und Behauptung gehören zum selben Projekt?** Populäre Namen gibt es mehrfach.
- **Als offen notierte Fragen und fremde Bugs gegen den heutigen Stand prüfen.** Offene
  Punkte altern zu Scheinunsicherheit. Zitiert die Notiz Issues oder Tickets, deren Stand
  prüfen: Ein verworfener Ansatz, der als offen dasteht, wird sonst wieder vorgeschlagen.
- **Zahlen, Fristen, Wertelisten, die auch anderswo stehen**, auf den Wert prüfen. Eine
  Stelle besitzt den Fakt, die andere verlinkt.
- **Prozentangaben mit Grundgesamtheit**: Stichprobe und Teilmenge nicht vermischen.
- **Zählwörter über die Außenwelt** („drei Modi“) nachzählen, sie kippen still.
- **Aufzählungen auf fehlende Posten prüfen.** Eine Aufzählung sagt selbst, ob sie
  vollständig oder eine Auswahl ist. Fehlt das, ist es der erste Fix. Eine vollständige
  Liste gegen die heutige Quelle stellen und vor dem Zählen jeden Posten der Quelle
  zuordnen. Ergänzt du einen Posten, Titel, `description` und Einleitung mitziehen.
- **Auf Selbstwiderspruch lesen**, besonders gegen Regeln, die die Notiz selbst aufstellt.
- **Persönliche Aussagen über Gespräche oder Zitate** nicht aus mehreren gleichlautenden
  Notizen als wahr ableiten. Eine Session kann dieselbe Erfindung in mehrere Dateien
  geschrieben haben. Fehlt ein Beleg und hängt etwas Wichtiges daran: die Person fragen.
- **„Stimmt, aber falsch zugeordnet“** ist häufiger als Erfindung. Gegenprüfen.
- **Unveränderliche Artefakte** (veröffentlichter Text, gehaltener Vortrag) datieren statt
  korrigieren: „Stand <Datum>“ plus Halbsatz zur Änderung.
- **Vergangene Termine:** Sätze in Zukunftsform, die darauf verweisen, sammeln und die
  Person fragen, was daraus wurde. Nicht raten.
- **Themenlandkarten:** Alle Wissensnotizen des Themengebiets suchen und gegen die
  verlinkten abgleichen. Beschreibt ein Halbsatz eine andere Notiz als die verlinkte,
  hängt die gemeinte meist nirgends.
- **Gehört ein Abschnitt in ein Repo**, nach [ablage-ziel](../../rules/ablage-ziel.md)
  behandeln, nie still verschieben.
- **Bei einem Umzug** in eine andere Notiz die verschobenen Fakten dort gegen die Quelle
  prüfen. Beim Zusammenfassen gehen Zahlen und Bedingungen leicht verloren.
- **Ändert sich der Plan einer Notiz**, im Aufgabensystem (falls angebunden) nach Aufgaben
  suchen, die auf den alten Plan zielen, und sie im Bericht nennen.

## F4: Metadaten

Fehlende oder falsche Felder nach [frontmatter](../../rules/frontmatter.md) direkt ergänzen
und die YAML-Syntax des geänderten Frontmatters prüfen.
Bei Skill-Dateien: `name` und `description` vorhanden, Auslöser aktuell, kein doppelter
Inhalt aus den Regeln. Danach gelten die Hinweise „Nach Skill-Änderungen“ in
[arbeitsweise](../../rules/arbeitsweise.md).

## F5: Datenschutz

- **Personennotizen:** Nur Rolle, Zuständigkeit, gemeinsame Themen und Absprachen.
  Wertungen, Privates, Gesundheitsdaten, Lebensläufe raus, auch aus der `description`.
  Faustregel: Würde sich die Person unwohl fühlen, wenn sie die Notiz liest?
- Eine unbelegte Wertung oder ein wörtliches Zitat über eine genannte Person ohne
  Arbeitswert wird neutralisiert oder entfernt, nicht erfragt. Eine Einschätzung über eine
  Sache (Werkzeug, Verfahren) ist keine Wertung über eine Person: als Einschätzung behalten,
  ohne Namen („gilt im Team als zu schwer“).
- Externe, die nur über ein beendetes Vorhaben im Brain stehen: Notiz löschen, Backlinks
  auf Klartext.
- Fachliches mit zufälligem Kunden- oder Personenbezug: Bezug lösen, Kern behalten.
- Verlässt jemand das Arbeitsumfeld oder bittet um Löschung seiner Daten: die Notiz sofort
  prüfen, bei Löschbitte vollständig entfernen.
- Am Ende `sichtbarkeit` bestätigen oder korrigieren.

## F6: Lässt sich eine neue Regel ableiten?

Nur wenn ein Muster sichtbar wird, das noch keine Regel hat. Dann knapp mit Grund an ihren
Ort schreiben, meist in diese Datei oder eine Datei unter `.agents/rules/`. Regel und Grund,
keine Fallerzählung. Sonst: „keine neue Regel nötig“.

## Abschluss

- **Stempeln** (nur Notizen in den Inhaltsordnern): `letzte-bereinigung` auf heute, aber
  nur nach tatsächlicher Prüfung von F1 bis F6. Eine reine Metadatenkorrektur ist keine
  Prüfung. Konnte ein wesentlicher Teil nicht geprüft werden oder wartet die Datei auf eine
  Löschfreigabe, das Datum stehen lassen und die Grenze nennen. Wesentlich ist jede
  Faktenaussage aus F3 über Software, Zahlen oder fremde Quellen, die du nicht gegen eine
  Quelle prüfen konntest, etwa weil keine Websuche möglich war. Absprachen und Arbeitsweisen
  der Person selbst prüfst du gegen das Brain und eingetragene Repos: Widerspricht nichts,
  gelten sie als geprüft. Sonst bliebe eine solche Notiz für immer fällig. Vorwissen und
  Gedächtnis sind keine Quelle: Nennst du im Bericht eine Prüfgrenze („nur Vorwissen“,
  „nicht gegen die Doku geprüft“), bleibt das Datum stehen.
- Offene Checkboxen (`- [ ]`) nach [ablage](../../rules/ablage.md) behandeln: ins
  Aufgabensystem übertragen oder, ohne Aufgabensystem, im Bericht als offene Aufgabe nennen.
  Erst dann aus der Notiz entfernen.
- Check ausführen, nur die eigenen Pfade committen, nicht `git add -A` (bei
  `"worktrees": true` über `brain-worktree.py`), eine Zeile
  pro Datei („`X.md` bereinigt: …“), dann die gebündelten Fragen.
