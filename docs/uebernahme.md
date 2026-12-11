# Vorhandene Notizen übernehmen

Hast du schon Notizen, etwa in einem anderen Notizprogramm oder einem eigenen Brain, richte
trotzdem ein neues Brain mit dem Kit ein. Kopiere keinen Ordner der Vorlage über deine
vorhandenen Notizen. Sichere sie vorher (Git-Commit oder Kopie).

Danach übernimmt der Agent Notizen auf Zuruf, eine nach der anderen, nach den Regeln des
neuen Brains:

```text
Übernimm diese Notiz ins Brain: <Pfad>
```

Er prüft dabei, ob das Wissen noch gilt, sortiert es in eine bestehende oder neue Notiz
ein, ergänzt das Frontmatter und trägt sie in die Landkarte ein. Was nur Tagesstand oder
Aufgabe war, landet nicht im Brain. Kein Massenimport: Ungeprüfte Notizen machen das Brain
schlechter, nicht besser.

Willst du ein eigenes Brain mit eigenen Regeln behalten und nur einzelne Ideen aus dem Kit
übernehmen, ist ein Vergleich der bessere Weg:

```text
Vergleiche mein Brain unter <Pfad> mit diesem Kit. Zeige mir die konkreten Verbesserungen,
die bei mir etwas bringen. Erhalte meine Ordner, Regeln, Skills und Inhalte.
Ändere zunächst nichts.
```

Direktes Schreiben ohne Einzelvorschau und die globale Anbindung sind deine
Entscheidungen. Der Agent schaltet beides nur mit deiner Zustimmung ein.
