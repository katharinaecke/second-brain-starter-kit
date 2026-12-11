# Warum das Brain so gebaut ist

> Hintergrund zu den Regeln. Bei Konflikt gilt der Regeltext in den anderen Dateien.
> Hier stehen nur Grundsatzentscheidungen über den Aufbau des Brains, neue mit Datum und
> Grund. Eine einzelne Regel trägt ihren Grund an ihrem eigenen Ort.

| Entscheidung | Grund |
|---|---|
| Der Agent schreibt direkt, ohne Vorschau | Eine Vorschau pro Eintrag wird nach wenigen Tagen blind bestätigt. Sorgfalt beim Schreiben, Git und der Änderungsbericht schützen besser. |
| Entscheiden statt fragen | Viele Rückfragen kosten Zeit und führen zu reflexhaftem „ok“. Gefragt wird nur, was nur die Person wissen kann oder was nach außen wirkt. |
| Wissen und Stand getrennt | Zeitloses Wissen in einer Projektnotiz geht unter, wenn das Projekt endet. Stand zwischen Wissen veraltet unbemerkt. |
| Nur der heutige Stand, keine Chronik | Update-Abschnitte überschreiben sich gegenseitig. Ein Fehler in einer Chronik überlebt, weil niemand alte Abschnitte neu prüft. |
| Kleine Notizen mit `description` | Agenten lesen gezielt. Jede unnötig gelesene Zeile kostet Kontext und verschlechtert Antworten. |
| Themenlandkarten mit Halbsätzen | Eine Landkarte ist für Agenten oft der beste Einstieg. Der Halbsatz entscheidet, ob ein Klick lohnt. |
| Aufgaben nicht im Brain | Checkboxen in Notizen werden nie abgehakt. Ein gespiegelter Status veraltet still. |
| Bereinigung beim Anfassen | Der Schreibmoment ist der billigste Zeitpunkt. Eine Prüfung „irgendwann später“ findet selten statt. |
| Worktrees nur auf Wunsch | Wer eine Session nach der anderen führt, braucht keine. Bei vielen parallelen Sessions verhindern sie stilles Überschreiben. |
| Kein verstecktes Tool-Gedächtnis | Ein Tool-Gedächtnis wie Auto-Memory liegt pro Projekt im Konfigurationsordner, nur auf diesem Rechner und ohne Git-Verlauf. Was in einem Projekt gelernt wurde, fehlt im nächsten. Eine Notiz im Brain gilt überall und ist versioniert. |
| Ein Agent, viele Projekte | Das Brain wird global angebunden, damit „ab ins Brain“ in jedem Projekt funktioniert. Das Wissen liegt trotzdem nur an einem Ort. |
| Git für jede Änderung | Direktes Schreiben braucht einen einfachen Weg zurück. |
| Markdown statt Datenbank | Lesbar ohne Werkzeug, mit jedem Agenten nutzbar. Für eine semantische Suche gibt es erst Bedarf, wenn Dateisuche messbar nicht mehr reicht. |

## Grenzen

- Regeln sind kein Schreibschutz. Arbeiten mehrere Sessions gleichzeitig ohne Worktrees,
  können sie sich überschreiben.
- Lokale Markdown-Dateien bedeuten bei Cloud-Modellen keine rein lokale Verarbeitung.
  Gelesene Notizen gehen als Kontext an den Modellanbieter.
- Ein grüner Check prüft Form, nicht Wahrheit oder Nutzen.
