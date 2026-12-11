# Wo was im Brain hingehört

> Welcher Speicher überhaupt zuständig ist, regelt [ablage-ziel.md](ablage-ziel.md).
> Diese Datei regelt die Ablage innerhalb des Brains.

## Ordner

| Frage | Ordner | `type` |
|---|---|---|
| In sechs Monaten noch wahr und nachgeschlagen? | `{{wissen}}/` | `Konzept`, `Referenz` oder `Vorgehen` |
| Stand eines Projekts: Entscheidungen, gewählter Weg, offene Sachfragen? | `{{projekte}}/` | `Projekt` |
| Einstieg in ein Themengebiet? | `{{mocs}}/` | `MOC` |
| Mensch, mit dem die Person fortlaufend arbeitet? | `{{personen}}/` | `Person` |

**Dauerhaftes Wissen gegen Projektstand ist die wichtigste Trennung.** Wiederverwendbares
Wissen wird nicht in einer Projektnotiz vergraben. Es bekommt eine eigene Wissensnotiz, die
aus dem Projekt verlinkt ist. Neue Notizen starten mit einer Datei aus `Vorlagen/`.

**Absprachen mit einem bestimmten Kunden, Team oder Vorhaben sind Projektstand**, auch
wenn sie lange gelten: „Releases bei Kunde X nur dienstags“ gehört in die Projektnotiz zu
Kunde X, nicht nach `{{wissen}}/`. Eine Projektnotiz pro Kunde oder Vorhaben, keine pro
Gespräch. Nach `{{wissen}}/` kommt nur, was auch ohne dieses Vorhaben gilt.

## Aufgaben und Status

- **Aufgaben gehören ins Aufgabensystem (Ziel in `AGENTS.md`), nicht ins Brain.** Keine
  Checkboxen (`- [ ]`) in Notizen. Eine Aufgabe entsteht nur, wenn die Person sie selbst
  nennt („muss ich noch …“) oder darum bittet. Folgearbeit, die du vorschlägst, steht im
  Abschlussbericht, für eine neue Session als fertiger Prompt. Ohne angebundenes
  Aufgabensystem nennst du die Aufgabe im Chat.
- **Vor dem Anlegen einer Aufgabe auf Dubletten suchen**, über ein prägnantes Stichwort des
  Vorhabens, nicht über den geplanten Titel. Findet sich eine passende, diese ergänzen.
- **Termine und Wiederholungen** gehören ins Aufgabensystem oder in den Kalender der Person,
  nie in geplante Agenten-Aufgaben. Selbst vorgeschlagene Prüftermine nennst du im Bericht.
- **Ticket- und Aufgabenstatus nicht spiegeln.** Eine Ticketnummer als Beleg ist richtig,
  „noch offen“ oder „in Arbeit“ veraltet still. Gefundenen Status ersatzlos streichen,
  nicht aktualisieren. Auch die Struktur fremder Werkzeuge (Listen, Spalten, Labels) nicht
  abbilden. Ins Brain gehört die Entscheidung, nicht das Inventar.
- **Erledigtes aus „Offen“-Abschnitten entfernen**, sobald das übertragbare Wissen in einer
  Wissensnotiz steht.

## Personen

- Eine Personennotiz nur für Menschen mit fortlaufender Zusammenarbeit oder bewusst
  gepflegtem Kontakt. Kunden, Melder und einmalige Kontakte nur als Klartext nennen.
- Sachlich bleiben: Rolle, Zuständigkeit, gemeinsame Themen, vereinbarte Absprachen. Keine
  Bewertungen der Persönlichkeit, keine Gesundheits- oder Privatdetails.
- Im gemeinsamen Brain nur fachliche Zuständigkeiten, keine Personenprofile.
- Personennotizen tragen mindestens `sichtbarkeit: vertraulich`.

## Verdichten statt anhäufen

- **Keine „Update <Datum>“-Abschnitte.** Eine Reihe solcher Abschnitte ist ein
  Fortschrittslog, in dem sich Zwischenstände gegenseitig überschreiben. Beim Bereinigen
  zu einem Abschnitt „Wie es entstanden ist“ verdichten und nur behalten, was nirgends
  sonst steht: Herkunft von Fakten, verworfene Wege mit Grund, offene Fragen.
- **Wird ein Abschnitt in eine neue Notiz ausgegliedert, schrumpft er im selben Lauf auf
  einen Zeiger.** Der Zeiger nennt, was die neue Notiz besitzt, nicht was sie sagt. Hat das
  ausgelagerte Thema mit der alten Notiz nichts zu tun, entfällt der Zeiger
  ([links.md](links.md): kein Link ohne echte Verbindung). Dann genügt der Eintrag in der
  Landkarte seines Themengebiets.
- **Mehrere Termine desselben Vorhabens** (eine Gesprächsreihe, ein Projekt) gehören in
  eine lebende Projektnotiz, nicht in einzelne Gesprächsnotizen.

## Themenlandkarten

- Jede Wissensnotiz hängt in **genau einer** Landkarte: der ihres `themengebiet`.
  Braucht ein anderes Themengebiet die Brücke, gehört sie in dessen `## Verwandt`.
- **Der Halbsatz in der Landkarte sagt, warum man klickt.** Zahlen, Fristen und Fakten
  bleiben in der Notiz, die sie besitzt. Gespiegelte Fakten veralten unbemerkt.
- **Listen nie parallel in Landkarte und Notiz führen.** Existiert eine Liste als eigene
  Notiz, zeigt die Landkarte nur darauf.

## Quellen

Eine geprüfte, zitierfähige Aussage (Zahl, Studie, Definition) steht mit Quelle, kurzem
Zitat und Prüfdatum in der Wissensnotiz, die sie braucht. Schnelllebige Fakten (Preise,
Versionen, Modellnamen) älter als etwa drei Monate vor erneuter Verwendung prüfen.
