# Wohin ein Fund gehört: Brain, Repo, Aufgabe oder gar nicht

> Gilt für jeden Ablauf, der Wissen festhält (`brain-input`, Umzüge beim Bereinigen). Diese Datei beantwortet, **welcher
> Speicher** es wird. Wo es innerhalb des Brains landet, regelt [ablage.md](ablage.md).

## Entscheidungsreihenfolge

Jeden Fund einzeln einordnen. Die **erste** zutreffende Zeile gewinnt:

1. **Aufgabe oder Tagesstatus** („wartet auf X“, „muss ich noch“, „nächste Woche“)
   → kein Wissen. Eine Aufgabe der Person geht ins Aufgabensystem (Ziel in `AGENTS.md`),
   ein offener Punkt eines Repos als Issue dorthin, wenn das Repo im Register unten steht,
   sonst in den Bericht. Der Stand eines Projekts (getroffene Entscheidungen, gewählter
   Weg, offene Sachfragen) ist dagegen Wissen und gehört nach `{{projekte}}/`. Regeln dazu in
   [ablage.md](ablage.md).
2. **Steht schon am Zielort** → nicht doppeln, höchstens ein Verweis von der anderen Seite.
3. **Gehört zu genau einem Repo** (Code, Architektur, Konventionen, Fallstricke dieses
   Projekts) → in das Repo, nach dessen `AGENTS.md` bzw. `CLAUDE.md`, sofern es im
   Register unten steht.
4. **Persönlich oder projektübergreifend** (Arbeitsweise, Werkzeuge, Fachwissen,
   Personen, Entscheidungen) → ins Brain, mit passender `sichtbarkeit`.
5. **Mischfall** → aufteilen. Der neutrale Kern geht ins Repo, die persönliche Einordnung
   ins Brain. Die Brain-Notiz verweist auf die Repo-Stelle.

Ein Konzept, das ein Repo nur **als Beispiel** nutzt, ist projektübergreifendes Wissen
und gehört ins Brain. Details, die das Repo selbst schon führt, ersetzt ein Verweis.

Nachfragen nur, wenn diese Reihenfolge kein eindeutiges Ziel liefert. Nicht routinemäßig.

## Brain: direkt schreiben, mit Sorgfalt

Auf einen Pflegeauftrag hin („ab ins Brain“) schreibst du **direkt**,
ohne Vorschau und ohne auf ein OK zu warten. Die Qualitätskontrolle liegt deshalb beim
Schreiben:

1. **Erst suchen, dann schreiben.** Dateinamen und zwei, drei Kernbegriffe suchen, die
   Themenlandkarte des Themengebiets ansehen. Gibt es eine passende Notiz, dort an der
   inhaltlich richtigen Stelle einarbeiten, nicht unten anhängen. Widerspricht der Fund
   einer bestehenden Aussage, die alte **ersetzen** statt eine zweite Fassung danebenzustellen.
   Stammt die alte Aussage von der Person selbst und ist unklar, was gilt: nachfragen.
2. **Relevanz-Test:** In sechs Monaten noch wahr und nachgeschlagen? Nicht aus Repo,
   Git, Aufgabensystem oder offizieller Doku ableitbar? Sonst weglassen.
3. **Nur den heutigen Stand.** Behalten: Entscheidung, Grund, verworfene Wege mit Grund,
   Herkunft eines Fakts. Weglassen: wer-sagte-was, Datums-Chroniken, Zwischenstände,
   „früher stand hier …“. Was es nicht mehr gibt, wird gelöscht, nicht kommentiert. Ein
   Datum bleibt nur, wo es etwas steuert: Prüfdatum veränderlicher Fakten (Preise,
   Versionen, Verhalten von Software), Frist, Herkunft einer Entscheidung.
4. **Klein halten.** Eine Notiz, ein Thema. Trägt sie ein zweites Thema, im selben Zug
   aufteilen. Ab etwa 9 KB gezielt danach suchen ([schreiben.md](schreiben.md)).
5. **Nur schreiben, was gesagt oder belegt ist.** Keine plausiblen Ergänzungen wie
   Ausnahmen, Übergangsregeln, Zuständigkeiten oder Gründe, die niemand genannt hat, und
   keine eigenen Folgerungen, Zuspitzungen, Merksätze oder Handlungsempfehlungen
   („nachts stört es niemanden“, „bei Abbruch zuerst X prüfen“).
   Eine Einschätzung bleibt eine Einschätzung und wird nicht zur Tatsache oder
   Entscheidung („gilt im Team als zu schwer“, nicht „wurde verworfen“). Fehlt
   etwas Wichtiges (etwa der Grund einer Regel), steht es als offen in der Notiz und als
   Frage im Bericht. Mehrdeutiges wird nicht als Fakt festgeschrieben. Wertungen über
   Personen bleiben sachlich.
6. **Bereinigung mitnehmen.** Trägt eine angefasste bestehende Notiz in den
   Inhaltsordnern kein `letzte-bereinigung` oder ist das Datum älter als vier Wochen, läuft
   für sie die Bereinigung nach [brain-bereinigen](../skills/brain-bereinigen/SKILL.md) mit.
   Regeln, Skills und Vorlagen tragen kein solches Datum und lösen das nicht aus.
7. **Danach committen (bei Remote auch pushen) und kurz berichten**, eine Zeile pro Datei
   ([arbeitsweise.md](arbeitsweise.md), bei Worktrees über `brain-worktree.py`). Das ist
   eine Info, keine Frage.

## Repo-Ziele

Steht ein Repo im Register, schreibst du dort ebenfalls direkt, aber nach den Regeln dieses
Repos (seine `AGENTS.md` bzw. `CLAUDE.md`: Branch, Pull Request, Issue, Prüfungen). Was in
ein Repo geht, das andere mitnutzen, wird allgemein formuliert, nicht auf die Person
zugeschnitten. Brain und Repo bleiben unabhängig: Das Repo verweist nie auf das Brain. Im
Bericht steht je Repo-Ziel eine Zeile mit Datei, Pull Request oder Issue. Ein Veto läuft
nachträglich über einen Revert.

## Öffentlich-Schranke

Was in ein öffentliches Repo, Issue oder einen Post geht, ist faktisch dauerhaft
veröffentlicht. Auch ein späteres Umschreiben der Git-Historie entfernt es nicht sicher,
etwa aus Forks oder Pull-Request-Referenzen. Darum:

- **Nur Ziele aus dem Register.** Ist ein Ziel nicht eingetragen oder seine
  Sichtbarkeit unklar, gilt es als öffentlich, und du schreibst nichts, bis die Person
  es einträgt.
- **Vor jedem öffentlichen Text prüfen**, auch bei Issue, Pull Request und Commit-Message:
  keine Namen von Kolleginnen, Kunden oder Firmen ohne Freigabe, auch nicht als Herkunft
  einer Idee („bei X gelernt“), keine internen URLs oder Ticketnummern, keine echten lokalen
  Pfade oder Benutzernamen (auch in Beispielen neutrale Platzhalter), kein Bezug auf das
  Brain, keine Wertungen über Personen, keine Geheimnisse.
- **Privat heißt nicht für immer privat.** Ein privates Repo, das vielleicht einmal
  öffentlich wird, behandelst du bei Namen und internen Bezügen wie ein öffentliches.
  Nachträgliches Anonymisieren ist aufwendig und unvollständig.
- **Herkunft zählt mit.** Stammt ein Inhalt aus einer Notiz mit `sichtbarkeit` `intern`,
  `vertraulich` oder `privat`, geht nur ein wirklich allgemeiner Kern hinaus, neu
  formuliert statt kopiert. Im Zweifel bleibt er im Brain.

## Register der Ziele

Ein neues Repo ist eine neue Zeile. Die Sichtbarkeit beim Eintragen prüfen, nicht raten.

| Ziel | Ort | Sichtbarkeit | Wohin im Ziel | Weg |
|---|---|---|---|---|
| Brain | dieser Ordner | nicht öffentlich | siehe [ablage.md](ablage.md) | direkt schreiben, committen, bei Remote pushen |

Alle anderen Repos sind **kein Ziel**, bis sie hier stehen. Steht das Repo der Session im
Register und hat seine `AGENTS.md` bzw. `CLAUDE.md` eine eigene Regel für Projektwissen,
bestimmt sie Ort und Format im Repo. Die Öffentlich-Schranke gilt trotzdem.
