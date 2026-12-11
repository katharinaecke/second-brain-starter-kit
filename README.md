# Second Brain Starter Kit

Mit diesem Kit richtest du dir ein Second Brain ein, das Claude Code für dich pflegt: einen
Ordner mit Notizen zu dem, was du bei der Arbeit lernst und entscheidest. Du sagst am Ende
einer Arbeitssitzung oder mittendrin „ab ins Brain“. Suchen, einordnen,
schreiben, prüfen und sichern erledigt der Agent. In der nächsten Sitzung schlägt er dort
nach, statt dich erneut zu fragen.

Das Kit ist für Menschen gedacht, die mit Claude Code arbeiten oder damit anfangen wollen.
Programmieren musst du nicht können. Du brauchst ein Terminal, ein paar Minuten für die
Installation und danach nur noch Sätze in normaler Sprache.

Das Brain besteht aus gewöhnlichen Markdown-Dateien (Textdateien mit einfacher
Formatierung) in einem Ordner auf deinem Rechner. Du kannst sie mit jedem
Texteditor lesen.

**Version 1.0.0** · [Was geprüft ist](docs/abnahme.md)

## Was du davon hast

- **Kein Wiedererklären.** Der Agent findet in jeder neuen Sitzung deine Entscheidungen,
  Fachbegriffe, Kontakte und Arbeitsweisen, weil er im Brain nachschlägt statt zu raten.
- **Wissen wächst nebenbei.** Der Agent nimmt aus dem Chat nur das Dauerhafte mit und lässt
  Fehlersuche, Zwischenstände und Tagesnotizen weg.
- **Es bleibt aufgeräumt.** Der Agent ersetzt Veraltetes, statt eine zweite Fassung
  daneben zu schreiben, und prüft alte Notizen, wenn er sie ohnehin anfasst.
- **Alles ist nachvollziehbar.** Jede Änderung landet als Commit (ein gespeicherter Stand)
  in Git und lässt sich rückgängig machen.

## Was du brauchst

| Programm | Wozu | Prüfen im Terminal |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/setup) | der Agent, der das Brain pflegt | `claude --version` |
| [Python](https://www.python.org/downloads/) 3.10 oder neuer | Setup und Prüfskripte | Mac: `python3 --version`, Windows: `python --version` |
| [Git](https://git-scm.com/downloads) | Verlauf und Rückgängig-Machen | `git --version` |

Claude Code braucht ein Pro-, Max-, Ultra-, Team- oder Enterprise-Konto bei Claude oder
ein Konto in der Claude Console mit API-Guthaben. Der kostenlose Plan enthält Claude Code
nicht ([Quelle](https://code.claude.com/docs/en/setup), geprüft am 09.12.2026).
Zusätzliche Python-Pakete sind nicht nötig.

### Terminal öffnen

- **Mac:** Mit `Cmd` + `Leertaste` die Suche öffnen, „Terminal“ eingeben, Enter.
- **Windows:** Startmenü öffnen, „PowerShell“ eingeben, Enter.

Befehle tippst du dort ein und schickst sie mit Enter ab.

### Installieren, falls etwas fehlt

**Mac**

1. **Git:** `git --version` eingeben. Fehlt Git, bietet macOS an, die
   Befehlszeilenwerkzeuge von Apple zu installieren. Zustimmen und warten.
2. **Python:** `python3 --version` eingeben. Zeigt es eine Version unter 3.10 (die
   Befehlszeilenwerkzeuge bringen eine ältere mit, oft 3.9), lade Python von
   [python.org](https://www.python.org/downloads/) und installiere es. Danach ein neues
   Terminalfenster öffnen und erneut prüfen.
3. **Claude Code:** `curl -fsSL https://claude.ai/install.sh | bash` eingeben.

**Windows**

1. **Git:** [Git for Windows](https://git-scm.com/install/windows) installieren, die
   vorgeschlagenen Einstellungen passen.
2. **Python:** Auf [python.org](https://www.python.org/downloads/) den „Python install
   manager“ laden und installieren. Danach in einem neuen PowerShell-Fenster
   `python --version` prüfen. Unter Windows nutzt du für alle Befehle `python` statt
   `python3`.
3. **Claude Code:** in PowerShell `irm https://claude.ai/install.ps1 | iex` eingeben.

Danach in einem neuen Terminalfenster `claude` starten. Beim ersten Start meldest du dich
mit deinem Claude-Konto an. Mit `/exit` beendest du Claude Code wieder.

Fehlt Python oder Git noch beim Setup, erklärt dir der Agent die Installation.

## Einrichten

1. **Kit holen.** Auf der GitHub-Seite des Kits oben auf „Code“, dann „Download ZIP“
   klicken und die Datei entpacken (Doppelklick auf dem Mac, unter Windows Rechtsklick und
   „Alle extrahieren“). Liegt im entpackten Ordner noch ein Ordner gleichen Namens, nimm
   den inneren: Es ist der, in dem `README.md` liegt. Das Kit ist nur die Vorlage, dein
   Brain entsteht in einem eigenen Ordner.
2. **Im Terminal in den Kit-Ordner wechseln.** `cd` und ein Leerzeichen tippen, dann den
   Kit-Ordner aus dem Finder oder Explorer ins Terminalfenster ziehen. Der Pfad erscheint,
   Enter drücken.
3. **Claude Code starten:** `claude`. Die Frage, ob du diesem Ordner vertraust, mit Ja
   beantworten. Claude Code fragt vor Dateiänderungen und Befehlen um Erlaubnis. Beim
   Setup sind das einige Abfragen, etwa für `python3` und `git`. Bestätige sie, gern mit
   der Option, für diesen Befehl nicht mehr zu fragen.
4. **Setup starten.** Schreibe: **„Richte mir mit diesem Kit ein Second Brain ein.“**
   (oder `/brain-setup`). Dann lädt Claude Code den Skill `brain-setup`. Ein **Skill** ist
   eine Anleitung für einen Ablauf, die der Agent lädt, sobald dein Satz dazu passt.
5. **Drei Runden Fragen beantworten.** Der Agent schlägt überall einen Standard vor, ein
   „passt“ genügt:
   - wohin das Brain soll, wofür, und welche Themengebiete es hat,
   - ob er das Brain in all deinen Projekten verfügbar machen soll und wie du es sicherst,
   - eine erste echte Erkenntnis aus deiner Arbeit. Daraus legt er die erste Notiz an,
     damit du siehst, wie das Brain arbeitet.
6. **Neu starten.** `/exit` eingeben, dann `cd ~/MeinBrain` (oder dein gewählter Ordner)
   und `claude`. Erst eine neue Sitzung kennt das Brain. Hast du der globalen Anbindung
   zugestimmt, geht das auch in jedem anderen Projektordner.

Den Kit-Ordner kannst du danach löschen. Diese Anleitung bleibt online.

Erscheint `/brain-setup` nicht, hilft die [Setup-Anleitung zum Kopieren](SETUP-PROMPT.md).

## Im Alltag

Du sprichst normal mit Claude Code. Diese Sätze lösen die Pflegeabläufe aus. Jeder Ablauf
ist eine Anleitung im Brain unter `.agents/skills/`, die du nachlesen kannst.

| Du sagst | Was passiert | Was danach im Brain steht |
|---|---|---|
| „Ab ins Brain“ ([brain-input](template/.agents/skills/brain-input/SKILL.md)) | Am Ende einer Arbeitssitzung geht der Agent den Chat durch und legt Dauerhaftes ab. Mittendrin genügt „Pack ins Brain: …“ für eine einzelne Sache | neue oder ergänzte Notizen, Eintrag in der Themenlandkarte, ein Commit |
| „Brain optimieren“ ([brain-optimieren](template/.agents/skills/brain-optimieren/SKILL.md)) | etwa alle ein, zwei Wochen: Prüfskript, Befunde beheben, drei ältere Notizen prüfen | behobene Links und Metadaten, geprüfte Notizen, ein Commit |
| „Bereinige *Notiz*“ ([brain-bereinigen](template/.agents/skills/brain-bereinigen/SKILL.md)) | wenn dir eine Notiz falsch oder zu lang vorkommt: noch gebraucht, noch richtig, zu lang, Datenschutz | eine kürzere, korrigierte Notiz, mit heutigem Prüfdatum, wenn alles geprüft werden konnte |

Fragen stellst du einfach so: „Wie hatten wir das Deployment entschieden?“ Der Agent sucht
erst im Brain und nennt die Notiz, aus der die Antwort stammt.

### Beispiel: „Ab ins Brain“

Du hast eine Stunde mit Claude Code an einem Fehler gesucht und dabei entschieden, Backups
künftig nachts statt mittags laufen zu lassen. Du sagst „ab ins Brain“. Der Agent

1. sichtet den Chat: Ergebnisse, Entscheidungen mit Grund, gelernte Fakten, Fallstricke,
   neue Kontakte,
2. entscheidet für jeden Fund das Ziel: Brain, die Doku eines Repos (wenn du das
   eingetragen hast), dein Aufgabensystem oder weglassen,
3. sucht eine passende Notiz und arbeitet die Entscheidung dort ein. Eine neue Notiz
   gibt es nur für ein neues Thema,
4. schreibt nur, was gesagt oder belegt ist. Fehlt der Grund, markiert er ihn als offen
   und fragt am Ende,
5. prüft, committet und berichtet eine Zeile pro Datei.

Die Fehlersuche selbst landet nicht im Brain. Erst wenn alles wirklich steht, schreibt er
als letzten Satz *„Alles ist im Brain, dieser Chat kann gelöscht werden.“* Fehlt dieser
Satz, ist noch etwas offen.

### Der Agent schreibt direkt

Er fragt nicht vor jedem Eintrag nach deinem OK. Eine solche Vorschau wird nach wenigen
Tagen ungelesen bestätigt. Stattdessen sucht er vor dem Schreiben, prüft Aussagen, ersetzt
Veraltetes und committet jede Änderung. Nachfragen kommen nur, wenn etwas nur du wissen
kannst oder nach außen ginge. Gefällt dir eine Änderung nicht, sag „mach die letzte
Brain-Änderung rückgängig“.

### Selbst editieren

Du darfst jederzeit selbst in den Dateien schreiben. Der Agent sichert deine Änderungen
vor seiner Arbeit in einem eigenen Commit und überschreibt sie nicht. Neue Notizen musst
du aber nicht selbst anlegen: „Ab ins Brain“ ist schneller und hält die Regeln ein.

### In allen Projekten

Stimmst du beim Setup der globalen Anbindung zu, funktionieren die Abläufe in jedem
Projektordner. Du arbeitest zum Beispiel in einem Code-Repository (einem Projektordner
mit Git-Verlauf), sagst „ab ins Brain“,
und die Erkenntnis landet im Brain, nicht im Repository. Ausnahme: Du hast das Repository
als Ziel für Projektwissen eingetragen (siehe [Anpassen](#anpassen)). Was dabei an deiner
Claude-Code-Konfiguration geändert wird und wie du es rückgängig machst, steht in der
[Werkzeuganbindung](docs/werkzeuge.md).

## Was dabei entsteht

```text
MeinBrain/
  AGENTS.md          Einstieg für den Agenten (Claude Code liest ihn über CLAUDE.md)
  brain.json         Einstellungen: Ordner, Themengebiete
  Wissen/            was in sechs Monaten noch gilt, unabhängig von Kunde oder Vorhaben
  Projekte/          Stand laufender Projekte: Entscheidungen, gewählter Weg
  MOCs/              Themenlandkarten: eine Übersichtsseite pro Themengebiet
  Personen/          Menschen, mit denen du fortlaufend arbeitest
  Vorlagen/          Startdateien für neue Notizen
  .agents/           Regeln, drei Pflegeabläufe, Profil
  .claude/skills/    Zeiger, über die Claude Code die Abläufe findet
  Skripte/           Prüfskript, globale Anbindung, parallele Sessions
```

**MOC** steht für „Map of Content“, eine Übersichtsseite, die
auf die Notizen eines Themengebiets verweist.

Eine Notiz sieht so aus (Beispiel erfunden):

```markdown
---
tags: [zusammenarbeit, uebergabe]
themengebiet: organisation
type: Vorgehen
description: Wie eine Übergabe Entscheidungen nachvollziehbar hält.
sichtbarkeit: intern
letzte-bereinigung: 2026-10-28
---
# Entscheidungen übergeben

Bei einer Übergabe die Entscheidung, ihren Grund und die offene Frage nennen.
Ein Chatprotokoll allein macht diese drei Dinge schwer auffindbar.
```

Der Kopf zwischen den `---` heißt Frontmatter: Felder, die der Agent auswertet. Die
`description` ist der wichtigste Teil. Über sie findet der Agent die richtige Notiz, ohne
alle zu lesen.

## Anpassen

Alles lässt sich im Gespräch ändern, du musst keine Datei selbst anfassen:

- **Neues Themengebiet:** „Nimm `recht` als Themengebiet auf.“
- **Eigene Regel:** „Nimm als Regel ins Brain: Kundennamen nur abgekürzt.“ Sie landet an genau
  einer Stelle, in einer Regeldatei unter `.agents/rules/` oder in `AGENTS.md`.
- **Aufgabensystem:** Nutzt du eines, gibt der Agent Aufgaben dorthin weiter, statt sie
  ins Brain zu schreiben. Mit einer passenden Anbindung (etwa einem MCP-Server, also einer
  Schnittstelle zu einem anderen Programm) legt er sie auch selbst an.
- **Repository als Ziel:** „Nimm das Repo X als Ziel auf, es ist privat.“ Dann landet
  Projektwissen in dessen Dokumentation statt im Brain. Das Register steht in
  `.agents/rules/ablage-ziel.md`.
- **Parallele Sessions:** Arbeitest du oft in mehreren Sessions gleichzeitig am Brain:
  „Schalte parallele Sessions ein.“ Der Agent setzt `"worktrees": true` in `brain.json`
  und aktualisiert die globale Anbindung, falls es eine gibt. Dann schreibt jede Session in einer eigenen Arbeitskopie,
  und keine überschreibt die andere. Voraussetzung ist Git, das richtet das Setup ohnehin ein.
- **Vorhandene Notizen:** „Übernimm diese Notiz ins Brain“, eine nach der anderen. Mehr
  dazu in [Vorhandene Notizen übernehmen](docs/uebernahme.md).

## Sicherung und Datenschutz

- Git gibt dir einen Verlauf, schützt aber nicht vor einem defekten Gerät. Richte eine
  Sicherung außerhalb des Rechners ein, zum Beispiel ein **privates** Git-Repository bei
  einem Anbieter wie GitHub. Dann überträgt der Agent nach jeder Änderung den neuen Stand.
- Leg das Brain nicht in einen Ordner, den iCloud, OneDrive oder Dropbox synchronisieren.
  Sync-Dienste und Git vertragen sich schlecht.
- Notizen, die der Agent liest, gehen als Kontext an den Modellanbieter. Lokal gespeichert
  heißt nicht lokal verarbeitet.
- Das Feld `sichtbarkeit` ist eine Einordnung für den Agenten, keine Zugriffssperre.
  Personennotizen sind immer mindestens `vertraulich`.
- Inhalte aus dem Brain gehen nie ungefragt in öffentliche Repositories, Posts oder Mails.

## Wenn etwas hakt

| Problem | Lösung |
|---|---|
| `claude`, `python` oder `git` „nicht gefunden“ direkt nach der Installation | Terminalfenster schließen und ein neues öffnen |
| Mac zeigt `python3 --version` 3.9 | Python von python.org installieren, dann neues Terminal |
| Unter Windows kein `python3` | unter Windows `python` nutzen |
| Skill erscheint nicht in der `/`-Liste | `/reload-skills` eingeben oder neu starten |
| Claude Code fragt oft um Erlaubnis | bei `git` und `python3` die Option wählen, nicht mehr zu fragen; Hintergrund in der [Doku zu Berechtigungen](https://code.claude.com/docs/en/permissions) |
| Erster Commit beim Setup fehlgeschlagen | Git kennt deinen Namen noch nicht. Der Agent fragt danach und trägt ihn nur fürs Brain ein |
| Antwort kommt nicht aus dem Brain | „Such im Brain nach …“ sagen. Aus anderen Projekten braucht es die globale Anbindung |
| Änderung gefällt nicht | „Mach die letzte Brain-Änderung rückgängig“ |
| Anbindung meldet „Unvollständig“ | Ein Teil fehlt, etwa wegen eines eigenen Skills gleichen Namens oder eines schon angebundenen anderen Brains. Die Meldung nennt die Datei |
| Globale Anbindung entfernen | im Brain-Ordner `python3 Skripte/brain-anbinden.py --entfernen --zugriff --apply` (Windows: `python`) |
| Claude Code läuft in einer Sandbox oder einem Container, Skripte melden fehlende Schreibrechte | Brain-Ordner freigeben, die Anbindung außerhalb im Terminal ausführen. Details in [Sandbox oder Container](docs/werkzeuge.md#in-einer-sandbox-oder-einem-container) |
| Brain verschieben oder löschen | vorher die globale Anbindung entfernen (Zeile darüber), danach im neuen Ordner neu anbinden |

## Warum so und nicht anders

Das Brain ist eine Wissensbasis für Agenten. Gut ist es, wenn ein Agent mit **wenig Lesen**
den richtigen Kontext findet. Die Idee ist nicht neu. Hier steht, worauf das Kit aufbaut und
wo es bewusst abweicht. Die vollständigen Gründe stehen in der [Architektur](docs/architektur.md)
und im Brain unter `.agents/rules/entscheidungen.md`.

**LLM Wiki (Andrej Karpathy).** In seinem
[Gist „llm-wiki“](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
(April 2026) beschreibt Karpathy eine Markdown-Wissensbasis, die ein Sprachmodell
fortlaufend selbst pflegt, statt bei jeder Frage neu in Rohdokumenten zu suchen. Es gibt
drei Schichten: unveränderte Quellen, das vom Modell geschriebene Wiki und eine
Steuerdatei wie `CLAUDE.md` oder `AGENTS.md`. Die Abläufe heißen dort Ingest (Quelle
einarbeiten), Query (fragen) und Lint (Gesundheitscheck). Der Mensch wählt Quellen aus und
fragt, das Modell erledigt die Buchführung.
*Übernommen:* der Agent pflegt, eine Steuerdatei mit Regeln, die drei Abläufe als „ab ins
Brain“, Fragen und „Brain optimieren“. *Anders:* Das Kit bewahrt keine Rohquellen auf.
Chats werden verdichtet und dann gelöscht, weil das Brain für
Arbeitswissen gedacht ist, nicht als Quellenarchiv. Statt eines fortlaufenden
Änderungsprotokolls im Wiki dient der Git-Verlauf, und jede Notiz zeigt nur den heutigen
Stand. Statt eines zentralen Inhaltsverzeichnisses gibt es eine `description` in jeder
Notiz und eine Themenlandkarte pro Themengebiet.

**Zettelkasten (Niklas Luhmann).** Luhmanns Zettelkasten umfasst
[nach Angaben des Luhmann-Archivs](https://www.uni-bielefeld.de/fakultaeten/soziologie/forschung/luhmann-archiv/)
rund 90.000 Notizzettel aus über vier Jahrzehnten, mit einer eigenen Ordnungsstruktur.
*Übernommen:* ein Bestand, der über Jahre wächst, und direkte Verweise zwischen Notizen statt
nur einer Ordnerhierarchie. *Anders:* sprechende Dateinamen statt Nummern, damit ein Agent per
Dateisuche findet, und wenige Links mit einem Halbsatz, warum man klickt. Jeder Link wird
bei jedem Lesen mitgelesen.

**Evergreen Notes (Andy Matuschak).** Matuschak beschreibt
[Evergreen Notes](https://notes.andymatuschak.org/Evergreen_notes) als atomar,
konzeptorientiert und dicht verlinkt. *Übernommen:* eine Notiz, ein Thema, und Notizen,
die über Projekte hinaus gelten. *Anders:* eher wenige, begründete Links als dichte
Verlinkung, aus demselben Grund wie oben. Und die Notizen schreibt der Agent, nicht du.

**Building a Second Brain und PARA (Tiago Forte).** Forte beschreibt ein Second Brain als
[externen, zentralen, digitalen Speicher für das, was man lernt](https://fortelabs.com/blog/basboverview/),
mit den Schritten Capture, Organize, Distill, Express, und ordnet in
[PARA](https://fortelabs.com/blog/para/) nach Projects, Areas, Resources und Archives.
*Übernommen:* die Trennung von Projektstand und Wissen sowie das Verdichten.
*Anders:* kein Archiv. Was nicht mehr gilt, wird gelöscht, der alte Stand bleibt im
Git-Verlauf. Statt Areas gibt es eine feste Liste von Themengebieten, damit die Suche
danach vollständig ist. Und das Festhalten übernimmt der Agent aus dem Chat.

**Maps of Content (Nick Milo).** Milo beschreibt eine MOC als
[Informationscluster, das Dinge im Zusammenhang mit anderen Dingen abbildet](https://blog.linkingyourthinking.com/notes/mocs-(defn)).
*Übernommen:* eine Themenlandkarte pro Themengebiet als Einstieg. *Anders:* Jede
Wissensnotiz hängt in genau einer Landkarte, und das Prüfskript meldet, wenn sie fehlt.

**Open Knowledge Format (OKF).** OKF ist ein offenes Format für Wissen als Ordner mit
Markdown-Dateien und YAML-Frontmatter, lesbar für Menschen und Agenten. Es entstand im
[Repository von Google Cloud](https://github.com/GoogleCloudPlatform/open-knowledge-format)
und wird inzwischen in einem
[eigenen Repository](https://github.com/open-knowledge-format/open-knowledge-format)
weiterentwickelt, [Spezifikation](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md)
in Version 0.3. Einziges Pflichtfeld ist `type`. *Übernommen:* `type` und `description` in
jeder Notiz und Standard-Markdown-Links statt `[[Wikilinks]]`, die OKF nicht als Links
zählt. Links relativ zur Datei sind dort eine der beiden gültigen Formen. Ein frisch
angelegtes Brain erfüllt die Konformitätskriterien von OKF 0.3, und das Prüfskript meldet
den häufigsten Fehler, der Frontmatter ungültig macht: ein ungequotetes `: `. Dateinamen
haben keine Leerzeichen, deshalb brauchen Links weder `%20` noch spitze Klammern, und das
Prüfskript meldet abweichende Namen. *Anders:* keine `index.md` in den Ordnern und kein
`log.md`, beides ist in OKF optional. Statt
Verzeichnisübersichten gibt es Themenlandkarten und die Suche über `description` und
`themengebiet`, ein Agent findet so mit weniger Lesen. Den Verlauf hält Git. Die optionalen
Felder für Herkunft, Vertrauen und Aktualität (`sources`, `generated`, `verified`,
`stale_after`) nutzt das Kit nicht: In einem persönlichen Brain stehen Quelle und
Prüfdatum im Text der Notiz. Schreiben viele Menschen und Agenten in ein gemeinsames
Brain, lohnen sich diese Felder.

**Claude Code Memory.** Claude Code lädt `CLAUDE.md`-Dateien als Anweisungen und legt mit
[Auto-Memory](https://code.claude.com/docs/en/memory) selbst Notizen an, die pro Projekt im
Konfigurationsordner auf diesem Rechner liegen. *Übernommen:* `CLAUDE.md` als Einstieg, der
auf `AGENTS.md` verweist. *Anders:* Was du festhalten willst, landet im Brain und nicht in
Auto-Memory. So liegt es an einem Ort für alle Projekte, mit Git-Verlauf, und du siehst
es. Auf Wunsch schaltet die Anbindung Auto-Memory aus.

**Eigene Entscheidungen des Kits:**

- **Direkt schreiben statt Vorschau.** Eine Freigabe pro Eintrag wird schnell ungelesen
  bestätigt. Sorgfalt beim Schreiben, Bericht und Git schützen besser.
- **Nur der heutige Stand.** Update-Abschnitte und Chroniken widersprechen sich mit der
  Zeit. Den Verlauf hält Git.
- **Aufgaben nicht im Brain.** Checkboxen in Notizen werden nie abgehakt, ein gespiegelter
  Status veraltet still.
- **Kleine Notizen mit `description`.** Der Agent liest gezielt, jede unnötige Zeile
  kostet Kontext.
- **Bereinigung beim Anfassen.** Der Moment des Schreibens ist der günstigste Zeitpunkt,
  eine alte Notiz zu prüfen.

Quellen abgerufen am 09.12.2026, OKF am 11.12.2026.

## Weiterführend

- [Architektur](docs/architektur.md): wenn du verstehen willst, wie Ablage, Regeln und
  ihre Gründe zusammenhängen.
- [Werkzeuganbindung](docs/werkzeuge.md): wenn du wissen willst, was die globale Anbindung
  an Claude Code ändert und wie du sie prüfst oder entfernst.
- [Technischer Aufbau](docs/setup.md): wenn du das Setup-Skript, seine Optionen oder das
  Prüfskript direkt nutzen willst.
- [Vorhandene Notizen übernehmen](docs/uebernahme.md): wenn du schon Notizen in einem
  anderen Notizprogramm oder einem eigenen Brain hast.
- [Abnahmestand](docs/abnahme.md): wenn du wissen willst, was geprüft ist und wo die
  Grenzen liegen.
- [Entwicklung und Prüfung](CONTRIBUTING.md): wenn du am Kit selbst mitarbeitest.
- [Lizenz](LICENSE).
