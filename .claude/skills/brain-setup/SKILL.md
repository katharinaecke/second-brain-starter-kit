---
name: brain-setup
description: Richtet mit diesem Starter Kit ein neues Second Brain in einem eigenen Ordner ein und bindet es auf Wunsch global an Claude Code an. Verwenden bei einem ausdrücklichen Einrichtungsauftrag („richte mir ein Second Brain ein“), nicht für die Pflege eines bestehenden Brains und nicht für die Weiterentwicklung dieses Kits.
---

# Ein neues Brain einrichten

Das Kit liegt drei Ebenen über dieser Datei. Arbeite von diesem Kit aus, nicht aus einem
anderen sichtbaren Brain. Kit und andere Brains bleiben unverändert.

Die Person kann Einsteigerin sein. Erkläre Begriffe in einem Halbsatz, wenn du sie zum
ersten Mal brauchst (Git, Themenlandkarte, Skill). Schlage für jede Frage einen Standard
vor, damit ein „passt“ genügt. Insgesamt sind es drei Runden mit der Person: Angaben,
Zustimmung zur Anbindung und Sicherung, erste Notiz.

## 1. Voraussetzungen prüfen, ohne zu fragen

- Python ab 3.10: `python3 --version`, unter Windows `python --version`. Auf dem Mac
  bringen die Befehlszeilenwerkzeuge von Apple oft eine ältere Version mit, etwa 3.9. Das
  reicht nicht: dann Python von python.org installieren und ein neues Terminal öffnen.
- Git: `git --version`.

Fehlt etwas, erkläre kurz die Installation für ihr Betriebssystem und warte. Alle Befehle
unten gelten unter Windows mit `python` statt `python3`.

## 2. Angaben klären, in einer Nachricht

Nutze, was schon im Auftrag steht. Frage nur nach dem Rest, gebündelt, jeweils mit
Vorschlag. Stehen nur Zielordner und Zweck im Auftrag, kommt diese Runde trotzdem, mit
Vorschlägen für Themengebiete, Aufgaben und persönlich oder Team. Erst nach der Antwort
bauen. Ohne Runde nur, wenn alle Punkte unten genannt sind:

- **Zielordner.** Vorschlag: `MeinBrain` im Home-Ordner (`~/MeinBrain`, unter Windows
  `C:\Users\<Name>\MeinBrain`). Nicht im Download-Ordner, nicht im Kit. Liegt der Vorschlag
  in einem Ordner, den iCloud, OneDrive oder Dropbox synchronisieren, darauf hinweisen:
  Sync-Dienste und Git vertragen sich schlecht, die Sicherung läuft besser über Git.
- **Zweck** mit ein, zwei typischen Beispielen: Was soll das Brain sich merken?
- **Themengebiete.** Schlage aus dem Zweck zwei bis fünf vor, in Kleinbuchstaben ohne
  Umlaute und Leerzeichen, Bindestrich erlaubt (z. B. `fachwissen`, `organisation`,
  `werkzeuge`). Erkläre: Jede Notiz gehört zu genau einem, für jedes gibt es eine
  Übersichtsseite. Später erweiterbar. Ein Themengebiet sagt, **worüber** eine Notiz ist
  (z. B. `zahlungsverkehr`, `java`, `vertrieb`), nicht welche Art Wissen sie ist:
  Entscheidungen, Fallstricke oder Kontakte sind keine Themengebiete, die trennen Ordner
  und `type`. Das gilt auch für Wörter aus dem Zweck: „Fehlerbilder, Lösungen, Werkzeuge“
  oder „Runbooks“ beschreiben Arten von Notizen, keine Fachgebiete. Prüfe deine Liste: Passt
  eine typische Notiz (etwa zu einem Druckerfehler) in zwei Vorschläge zugleich, sind es
  keine Fachgebiete. Dann nach Gegenstand schneiden (z. B. `betriebssysteme`, `netzwerk`,
  `drucker`). Nenne im Vorschlag eine typische Notiz aus dem Zweck, die zwei Wörter des
  Zwecks verbindet, und das eine Themengebiet, in das sie gehört. Passt sie in zwei, ist
  eines davon eine Tätigkeit oder ein Querschnitt (etwa `tuning`, `betrieb`,
  `rufbereitschaft`), kein Fachgebiet: weglassen oder nach Gegenstand schneiden. Alle
  Vorschläge schneiden nach derselben Achse: Abläufe (etwa `projektsteuerung`) oder
  Beteiligte (etwa `kunden-und-lieferanten`) neben Fachgebieten führen zu Notizen, die in
  zwei passen.
  Steht der Zweck noch nicht im Auftrag, schlage vorläufig allgemeine Themengebiete vor
  und leite sie nach der Antwort aus dem Zweck neu ab. Ein „passt“ deckt
  diese Ableitung, nenne die gewählten Themengebiete dann im Ergebnis.
- **Aufgaben.** Wo verwaltet sie Aufgaben (Aufgaben-App, Ticketsystem, keins)? Das Brain
  speichert keine Aufgaben, es nennt sie nur. Standard: keins, Aufgaben stehen im Chat.
- **Persönlich oder gemeinsam im Team.** Standard: persönlich.

Ein „passt“ auf deine Vorschläge gilt als Bestätigung des Zielordners. Nicht fragen, sondern
mit Standard „aus“ setzen: parallele Sessions (`--worktrees`). Nur einschalten, wenn sie
erwähnt, oft mehrere Agenten-Sessions gleichzeitig zu nutzen. Sprache ist Deutsch, solange
sie nichts anderes sagt.

## 3. Aufbauen

Im Kit-Ordner, Werte sicher quotiert, als einzelner Aufruf:

```sh
python3 scripts/setup_brain.py --target "<Ziel>" --purpose "<Zweck>" --themes <a,b,c>
```

Zusätze nach Bedarf: `--tasks "<Aufgabenziel>"` (weglassen, wenn sie keins nutzt),
`--context team`, `--worktrees`. Das Skript legt den Ordner an, baut das Brain, prüft es
und erzeugt ein lokales Git-Repository ohne Remote. Es lehnt Ziele mit Inhalt ab. Bei einem
Fehler stoppen und die Ursache beheben, nie ein vorhandenes Brain als Ziel nehmen und nie
Inhalte löschen.

Meldet das Skript, dass Git keinen Namen oder keine E-Mail kennt (oder der erste Commit
fehlgeschlagen ist), fehlt die Git-Identität. Frage nach Name und E-Mail für Commits, setze
sie nur für dieses Brain (`git -C "<Ziel>" config user.name "…"`, ebenso `user.email`) und
committe. Die globale Git-Konfiguration bleibt unberührt.

## 4. Anbindung und Sicherung, in einer Nachricht

Diese Runde gibt es immer, auch wenn der Auftrag die Anbindung schon erwähnt. Hat die
Person sie abgelehnt, entfallen Probelauf und Frage 1, die Frage zur Sicherung bleibt. Hat sie schon
zugestimmt, trotzdem erst Probelauf und Erklärung zeigen und nach der Sicherung fragen,
ausgeführt wird nach ihrer Antwort. Bei abgelehnter Anbindung darf die Sicherungsfrage
schon in Runde 1 stehen. Probelauf- und Rückbaubefehl zeigst du wörtlich, mit absolutem
Brain-Pfad, damit sie aus jedem Ordner funktionieren.

Zeige zuerst den Probelauf: `python3 "<Ziel>/Skripte/brain-anbinden.py" --zugriff`.
Dann eine Nachricht mit beiden Fragen:

1. **Global anbinden (empfohlen).** Erkläre in zwei, drei Sätzen: Damit funktioniert
   „ab ins Brain“ in jedem Projekt, nicht nur im Brain-Ordner. Dafür
   entstehen Skill-Zeiger in `~/.claude/skills/`, ein markierter Abschnitt in
   `~/.claude/CLAUDE.md` und ein Ordnereintrag in `~/.claude/settings.json`. Bestehende
   Dateien werden vorher als `*.vor-brain-anbindung` gesichert, Fremdes bleibt unberührt,
   `--entfernen --apply --zugriff` macht es rückgängig. Optional `--ohne-auto-memory`:
   Claude Code legt dann keine eigenen Notizen pro Projekt an (Auto-Memory), alles landet
   sichtbar im Brain. Diese eine Einstellung nimmt der Rückbau nicht zurück, das erwähnen.
   Meldet der Probelauf übersprungene Teile (ein gleichnamiger eigener Skill, ein schon
   angebundenes anderes Brain, eine `settings.json` mit Kommentaren), das nennen und
   erklären, was dann fehlt. Meldet `--apply` „Unvollständig“, ist die Anbindung nicht
   fertig: so berichten, nicht als erledigt. Meldet das Skript fehlende Schreibrechte
   (typisch in einer Sandbox oder einem Container), keinen anderen Weg suchen: berichten
   und den Befehl nennen, den die Person außerhalb im Terminal ihres Rechners ausführt.
   Nenne auch den Konfigurationsordner aus der Ausgabe („Schreibe: …“): In einer Sandbox
   ist das oft ein anderer als auf dem Rechner, und die Anbindung wirkt dann nur dort.
2. **Sicherung.** Git speichert den Verlauf nur auf diesem Gerät. Wie soll das Brain
   außerhalb gesichert werden? Vorschlag: ein **privates** Git-Repository (dann pusht der
   Agent nach jeder Änderung). Alternativ Backup-Software oder externe Platte.

Die Anbindung ändert globale Konfiguration: nur nach ausdrücklicher Zustimmung mit
`--apply` (plus gewählte Optionen) ausführen. Einen Remote richtest du nur auf
ausdrücklichen Auftrag ein, nur als privates Repository, und prüfst die Sichtbarkeit
danach. Eine nur geplante Sicherung nicht als erledigt melden.

## 5. Erste Notiz

Bitte um eine echte Erkenntnis aus ihrer Arbeit, ein, zwei Sätze genügen. Lies die Regeln
des neuen Brains (`<Ziel>/AGENTS.md`, `.agents/rules/ablage-ziel.md`,
`.agents/rules/ablage.md` und `.agents/rules/schreiben.md`) und lege damit die erste
Wissensnotiz an: Vorlage,
Frontmatter, Eintrag in der Themenlandkarte, Check, Commit (bei `--worktrees` über
`Skripte/brain-worktree.py start` und `finish`). Die Notiz enthält nur, was sie gesagt hat,
ohne eigene Deutung oder Merksatz (Punkt 5 in `.agents/rules/ablage-ziel.md`).
Abschnitte der Vorlage, für die nichts gesagt wurde, kürzen statt mit plausiblen Sätzen
füllen. Das ist ihr erstes Beispiel dafür, wie das Brain arbeitet. Will sie das
überspringen, ist das in Ordnung.

## 6. Abschluss

Erst nach der ersten Notiz oder wenn sie sie überspringt, einmal. Kurz und konkret:

- **Ergebnis:** Zielpfad, Themengebiete, Prüfergebnis, Git-Stand, Anbindung, Sicherung.
- **So geht es weiter:** Eine **neue Session** starten (`/exit`, in den Brain-Ordner
  wechseln, `claude`). Erst sie kennt Brain-Abschnitt und Ordnerzugriff. Mit globaler
  Anbindung geht das auch in jedem anderen Projekt.
- **Was sie sagen kann:** „ab ins Brain“ am Ende einer Arbeitssession oder mittendrin für
  eine einzelne Sache, „Brain optimieren“ ab und zu. Der Agent schreibt direkt und committet, sie muss nichts gegenlesen, darf aber
  jederzeit selbst editieren. Nichts wird automatisch mitgeschnitten oder veröffentlicht.
- **Gute nächste Schritte:** Vorhandene Notizen übernimmt der Agent auf Auftrag Datei für Datei („Übernimm diese Notiz ins
  Brain“), nicht als Massenimport.
- **Anleitung zum Nachlesen:** die README des Kits, auch online. Den Kit-Ordner kann sie
  danach löschen, das Brain braucht ihn nicht mehr.
