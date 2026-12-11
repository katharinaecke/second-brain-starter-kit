# Schreiben und gegenlesen

> Nur laden, wenn du Notizen anlegst oder änderst. Metadaten in
> [frontmatter.md](frontmatter.md), Links in [links.md](links.md).

## Checkliste beim Anlegen

1. Vorher suchen ([ablage-ziel.md](ablage-ziel.md)). Neue Datei nur, wenn kein passendes
   Thema existiert.
2. Mit der passenden Datei aus `Vorlagen/` starten. Frontmatter vollständig, inklusive
   `letzte-bereinigung` mit heutigem Datum.
3. Nach verwandten Notizen suchen: gleiches Themengebiet, gleiche Tags, erwähnte Personen.
   Die ein bis drei nächsten verlinken, dazu eine Brücke in ein anderes Themengebiet, wenn
   es eine echte gibt. Links mit Kontext-Halbsatz setzen.
4. Neue Wissensnotiz in die Landkarte ihres Themengebiets eintragen, mit einem Halbsatz,
   was sie bringt.
5. Ganz gegenlesen, dann den Check ausführen ([arbeitsweise.md](arbeitsweise.md)).

## Form

- Deutsch mit echten Umlauten im Text. **Dateinamen in ASCII** (ae, oe, ue, ss), gebildet
  aus dem Titel mit Bindestrichen und großen Anfangsbuchstaben wie im Titel, etwa
  `Uebergaben-mit-Entscheidung-und-Grund.md` oder `Code-Review-Regeln.md`. Nur Buchstaben,
  Ziffern, Bindestrich, Unterstrich und Punkt, keine Leerzeichen oder Klammern. Sprechend genug
  für eine Dateisuche, ohne Datumspräfix. Passe die Sprache an einen ausdrücklichen
  Wunsch der Person an.
- Kurze Absätze, konkrete Aussagen, keine Chat-Chronik. Fachbegriffe kurz erklären: Der
  nächste Agent kennt den heutigen Chat nicht.
- **Beim Ergänzen einer bestehenden Notiz** Titel, `description` und Einleitung mitlesen
  und anpassen. Sie wiederholen den Inhalt oft mit Zählwörtern („drei Punkte“), die sonst
  falsch werden.
- Eine Notiz, ein Thema. Bei einem zweiten Thema aufteilen: das Thema in eine eigene
  Notiz, der alte Abschnitt schrumpft auf einen Zeiger ([ablage.md](ablage.md)). Über etwa
  9 KB gezielt nach einem zweiten Thema suchen. Ein zusammenhängendes Thema darf länger sein.
- Bei kleinen Änderungen den Stil der bestehenden Notiz übernehmen, nicht nebenbei umstellen.
- **Kurz vor dem Schreiben die Datei neu lesen** und mit `git status --porcelain -- <pfad>`
  prüfen, ob dort fremde, nicht committete Änderungen liegen. Eine andere Session oder die
  Person kann sie inzwischen geändert haben. Wer aus einer alten Kopie schreibt, überschreibt
  sie still.

## Aussagen, die halten

- **Quelle und Annahme trennen.** Veränderliche Fakten mit Quelle und Prüfdatum versehen.
  Nichts erfinden, um eine Lücke zu füllen. Unklares bleibt als offen markiert.
- **Einzelbeobachtung nicht verallgemeinern.** Beruht eine Aussage auf einem eigenen Test,
  gehören Umgebung und Datum in den Satz („in Version 2.3 am 2026-05-04“), nicht „das
  Werkzeug kann das nicht“.
- **Software-Verhalten mit Version und Standardwert festhalten.** Seit welcher Version,
  ob es standardmäßig an ist, wie man es umschaltet. Sonst verjährt der Fakt unbemerkt.
- **Relative Zeitangaben umrechnen.** „Letztes Jahr“, „nächste Woche“ oder „seit
  gestern“ wird beim Schreiben zum Datum. Die Notiz wird Monate später gelesen.
- **Gemessene Werte als Spanne**, nicht als Punktwert mit zwei Nachkommastellen. Was die
  Aussage trägt, ist der Abstand zwischen den Zahlen.
- **Persönliche Abläufe nur, wenn beauftragt oder belegt.** Eigene Empfehlungen bietest du
  im Chat an, statt sie als vereinbarte Praxis zu speichern.

## Datenschutz beim Schreiben

Der Schreibmoment ist der beste Zeitpunkt, um Überflüssiges abzufangen. Vor jeder
Namensnennung mit wertendem Inhalt prüfen, ob es sachlich bleibt. Im Zweifel neutraler
formulieren statt aus dem Chat zu kopieren. `sichtbarkeit` sofort setzen, nicht später.
Externe Recherche nach [recherche.md](recherche.md).
