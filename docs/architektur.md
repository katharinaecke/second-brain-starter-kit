# Wie das Brain arbeitet

Das Brain ist eine **Wissensbasis für Agenten**, kein Lernsystem und kein Chatarchiv.
Es ist gut, wenn ein Agent mit wenigen gelesenen Notizen verlässlichen Kontext bekommt.
Fast jede Regel folgt aus diesem Maßstab. Die Regeln selbst stehen im erzeugten Brain
unter `.agents/rules/`, ihre Begründungen in `.agents/rules/entscheidungen.md`.

## Rollen

- **Die Person** gibt Aufträge („ab ins Brain“, „Brain optimieren“) und liest über den Agenten.
  Sie darf selbst editieren, muss aber nichts gegenlesen.
- **Der Agent** pflegt: suchen, einordnen, schreiben, prüfen, committen, berichten.
  Er entscheidet Ermessensfragen selbst, behebt Auffälliges im selben Lauf und fragt nur,
  was allein die Person wissen kann oder was nach außen wirkt.

Eine Vorschau vor jedem Eintrag wurde bewusst verworfen: Sie wird nach kurzer Zeit blind
bestätigt. Sorgfalt beim Schreiben, ein Änderungsbericht und Git schützen besser.

## Wohin ein Fund gehört

Vor jedem Schreiben entscheidet der Agent in fester Reihenfolge:

1. Laufender Stand oder Aufgabe? Ins Aufgabensystem bzw. als Issue ins Repo, nicht ins Brain.
2. Steht schon am Zielort? Nicht doppeln.
3. Gehört zu genau einem Repo aus dem Register? In dessen Dokumentation, nach dessen Regeln.
4. Persönlich oder projektübergreifend? Ins Brain.
5. Mischfall? Aufteilen und verlinken.

Für öffentliche Ziele gilt eine harte Schranke: nur eingetragene Ziele, keine Namen,
internen Bezüge oder Inhalte aus vertraulichen Notizen.

## Aufbau

| Ordner | Inhalt | Regel |
|---|---|---|
| `Wissen/` | was in sechs Monaten noch gilt, unabhängig von Kunde oder Vorhaben | ein Thema pro Notiz, `type` Konzept, Referenz oder Vorgehen |
| `Projekte/` | aktueller Stand, Entscheidungen | nur der heutige Stand, kein Fortschrittslog |
| `MOCs/` | eine Themenlandkarte (Map of Content) pro Themengebiet | Halbsatz sagt, warum man klickt; keine gespiegelten Fakten |
| `Personen/` | fortlaufende Zusammenarbeit | sachlich, mindestens `vertraulich` |

Die Themengebiete sind eine geschlossene Liste in `brain.json`. Jede Wissensnotiz gehört zu
genau einem und hängt in dessen Landkarte. Das macht Suche nach `themengebiet:` vollständig
und Landkarten prüfbar. Tags sind dagegen frei.

`AGENTS.md` wird in jede Session im Brain-Ordner geladen und enthält deshalb vor allem
Navigation. Schreibregeln
und Abläufe werden erst geladen, wenn sie gebraucht werden.

## Schreiben, das hält

- **Nur der heutige Stand.** Update-Abschnitte und Chroniken überschreiben sich gegenseitig.
  Behalten werden Entscheidung, Grund, verworfene Wege und Herkunft eines Fakts.
- **Klein halten.** Eine Notiz, ein Thema. Ein zweites Thema wird ausgelagert, der alte
  Abschnitt wird ein Zeiger. Ab etwa 9 KB sucht der Agent gezielt danach.
- **Bereinigung beim Anfassen.** Fasst der Agent eine Notiz an, deren letzte Prüfung über
  vier Wochen zurückliegt, prüft er sie nach F1–F6: gebraucht, kürzbar, richtig,
  Metadaten, Datenschutz, ableitbare Regel.
- **Haltbare Aussagen.** Quelle und Prüfdatum bei veränderlichen Fakten, Version und
  Standardwert bei Software-Verhalten, Umgebung und Datum bei Einzelbeobachtungen.

## Ein Brain für alle Projekte

Die Skills leben einmal im Brain unter `.agents/skills/`. Claude Code findet sie über
dünne Zeiger: im Brain unter `.claude/skills/`, global (nach Zustimmung) unter
`~/.claude/skills/`. Dazu kommt ein markierter Abschnitt in `~/.claude/CLAUDE.md`, der dem
Agenten sagt, wo das Brain liegt. So funktioniert
„ab ins Brain“ in jedem Repo, und das Wissen liegt trotzdem nur an einem Ort.

## Git und parallele Sessions

Das Setup legt ein lokales Git-Repository an. Jeder Pflegelauf endet mit einem Commit, bei
vorhandenem Remote (einer Kopie des Repositorys auf einem Server) mit einem Push. Arbeiten
oft mehrere Sessions gleichzeitig, gibt `brain-worktree.py` jeder Session einen eigenen
Worktree, also eine zweite Arbeitskopie desselben Git-Repositorys in einem Ordner neben
dem Brain. Git führt die Stände am Ende zusammen, statt dass eine Session die andere still
überschreibt.

## Persönlich oder gemeinsam

Im Team-Brain gelten dieselben Abläufe, aber keine privaten Profile oder Bewertungen.
Personen erscheinen dort nur mit fachlicher Zuständigkeit.

## Grenzen

- Regeln sind kein Schreibschutz. Ohne Worktrees können sich parallele Sessions überschreiben.
- Ein grüner Check prüft Form und Verweise, nicht Wahrheit oder Nutzen.
- Lokale Dateien bedeuten bei Cloud-Modellen keine lokale Verarbeitung.
- Der Agent kann sich irren. Git macht jede Änderung nachvollziehbar und umkehrbar.
