# Frontmatter

> Nur laden, wenn du eine Notiz anlegst oder ihre Metadaten änderst.

Jede Notiz in den Inhaltsordnern beginnt mit diesen Feldern. Nach jeder Änderung die
YAML-Syntax prüfen: Der Check meldet fehlende Felder und ungequotete Werte mit `: `, aber
nicht jeden YAML-Fehler.

| Feld | Regel |
|---|---|
| `type` | passt zum Ordner, siehe [ablage.md](ablage.md). Großgeschrieben. Die Vorlage setzt `Konzept`, bei Nachschlage- oder Ablaufwissen anpassen |
| `description` | ein Satz: was die Notiz ist oder löst. Als gequoteter String, wenn `: ` vorkommt |
| `sichtbarkeit` | `oeffentlich`, `intern`, `vertraulich` oder `privat`, siehe unten |
| `tags` | YAML-Liste, z. B. `[werkzeuge, git]`. Pflicht in Wissensnotizen, sonst optional |
| `themengebiet` | genau eines aus der Liste in `brain.json`. Pflicht in Wissensnotizen und Themenlandkarten, sonst optional |
| `letzte-bereinigung` | `YYYY-MM-DD`. Beim Anlegen das heutige Datum, danach nur nach echter Prüfung |

**Wozu `description`:** Eine Suche nach `^description:` über einen Ordner ergibt eine
Kurzübersicht, ohne jede Datei zu öffnen. Das spart Kontext.

**Wozu `type` in Wissensnotizen:** `Konzept` ist Erklärwissen (Warum, Zusammenhänge,
Abwägungen), `Referenz` reines Nachschlagewissen (Listen, Landkarten, Kontakte),
`Vorgehen` eine Routine Schritt für Schritt.

**Wozu `letzte-bereinigung`:** Die Bereinigung wählt Notizen ohne dieses Feld zuerst.
Ohne Stempel beim Anlegen drängen neue Notizen ältere, längst fällige aus der Warteschlange.

## `sichtbarkeit`

| Wert | Bedeutung |
|---|---|
| `oeffentlich` | unbedenklich, wenn es jemand außerhalb des Arbeitsumfelds sieht |
| `intern` | im eigenen Arbeitsumfeld in Ordnung, nicht nach außen |
| `vertraulich` | Personen-, Kunden- und sensible Daten. Nie nach außen |
| `privat` | private Themen ohne Arbeitsbezug |

- **Im Zweifel streng:** Fehlt das Feld, gilt die Notiz als `vertraulich`.
- Eine bestehende strengere Einstufung nie ohne Auftrag herabsetzen.
- Das Feld ist eine Einordnung, **keine Zugriffssperre**.

## `themengebiet`

Die Liste in `brain.json` ist geschlossen und in `AGENTS.md` gespiegelt. Pro Themengebiet
gibt es eine Landkarte in `{{mocs}}/`. Neue Themen bringen neue Tags mit, aber kein neues
Themengebiet. Wird eines dauerhaft gebraucht, die Person einmal fragen, dann nach
[arbeitsweise.md](arbeitsweise.md) anlegen.

Ordnet sich ein Thema wiederholt falsch ein, hier eine kurze Abgrenzung ergänzen („X
gehört zu `a`, nicht zu `b`, weil …“).

Konkrete Tags werden nirgends als Liste gepflegt. Eine Suche nach `^tags:` zeigt den
echten Bestand.
