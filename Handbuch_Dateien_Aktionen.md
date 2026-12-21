# Handbuch Dateien_Aktionen

Willkommen bei Dateien_Aktionen. Dieses Programm hilft dir dabei, auf deinem Mac dauerhaft Ordnung in deinen Dateien und in deiner Apple Fotos-Mediathek zu halten – ohne dass du Informatik-Kenntnisse brauchst. Es erkennt den Inhalt von Dokumenten und Bildern, schlägt verständliche Namen und passende Ordner vor, findet doppelte Dateien und Fotos, räumt Speicherplatz auf und sichert wichtige Ordner.

Dieses Handbuch begleitet dich wie ein persönlicher Assistent: Zu jeder Funktion findest du zuerst eine kurze Erklärung, wozu sie gut ist, danach eine klare Schritt-für-Schritt-Anleitung und konkrete Beispiele aus dem Alltag. Über das Suchfeld oben findest du jederzeit ein bestimmtes Stichwort.

## 1. Überblick

### Was willst du heute erledigen?

Wenn du das Programm zum ersten Mal öffnest, musst du nicht alles auf einmal nutzen. Suche dir einfach in der Tabelle aus, was du gerade vorhast:

| Deine Aufgabe | Bereich oben in der Leiste | Kapitel |
| --- | --- | --- |
| Einen vollen Ordner (z. B. Downloads) sichten und aufräumen | **Dateien** | Kapitel 4 bis 6 |
| Doppelte Dateien oder ähnliche Fotos in einem Ordner finden | **Dateien** -> **Duplikate-Manager** | Kapitel 5 |
| Ein dauerhaftes Ordnungssystem für alle Dokumente anlegen | **Einstellungen** -> **Ordnungssystem** | Kapitel 7 |
| Laufende Vorhaben (z. B. Umzug, Urlaub, Renovierung) bündeln | **Projekte** | Kapitel 8 |
| Alle Belege für die Steuererklärung eines Jahres einsammeln | **Steuer** | Kapitel 9 |
| Neue Downloads automatisch im Hintergrund sortieren lassen | **Dateien** -> **Autopilot / Wächter** | Kapitel 10 |
| Wichtige Ordner auf Festplatte, NAS oder in die Cloud sichern | **Sicherung** | Kapitel 11 |
| Herausfinden, was den Speicherplatz auf dem Mac belegt | **Speicherplatz** | Kapitel 12 |
| Apple Fotos / iCloud-Fotos nach Ort, Zeit, Größe oder Duplikaten aufräumen | **Fotos** | Kapitel 13 |
| Eine frühere Umbenennung oder Verschiebung rückgängig machen | **Verlauf** | Kapitel 14 |

### Kann ich dabei etwas kaputtmachen? Die drei Sicherheitsnetze

Viele Nutzer zögern beim ersten Mal, weil sie Angst haben, wichtige Dateien oder Fotos zu verlieren. Dateien_Aktionen ist bewusst so gebaut, dass du jederzeit die Kontrolle behältst:

1. **Erst Vorschau, dann Änderung.** Das Programm benennt nichts um und verschiebt nichts, bevor du die Liste geprüft und ausdrücklich bestätigt hast. Einzige Ausnahme ist der Autopilot, den du erst dann einschaltest, wenn du den Vorschlägen vertraust.
2. **Fast alles lässt sich rückgängig machen.** Jede Umbenennung, Verschiebung und Kopie wird im Bereich **Verlauf** protokolliert. Gefällt dir das Ergebnis nicht, holt ein Klick auf **Rückgängig machen** alles an den alten Platz zurück.
3. **Nichts verschwindet sofort endgültig.** Gelöschte Dateien landen im Papierkorb des Mac; gelöschte Fotos aus Apple Fotos wandern in **Zuletzt gelöscht** (dort bleiben sie 30 Tage wiederherstellbar). Vorhandene Dateien werden niemals heimlich überschrieben.

## 2. Erste Schritte

### Installieren und starten

1. Öffne die heruntergeladene Datei `Dateien_Aktionen.dmg` per Doppelklick.
2. Ziehe das Symbol von Dateien_Aktionen auf den Ordner **Programme**. Falls dort schon eine ältere Fassung liegt, wähle **Ersetzen**.
3. Öffne den Ordner **Programme** und starte Dateien_Aktionen per Doppelklick. Beim allerersten Start fragt der Mac eventuell zur Sicherheit, ob du das Programm öffnen möchtest – bestätige mit **Öffnen**.

> Hinweis: Deine Einstellungen, dein Zugangscode, der Verlauf und deine Sicherungsaufträge liegen getrennt vom Programm in deinem Benutzerordner. Bei einem Update geht davon nichts verloren.

> Voraussetzung: Ein Mac mit macOS 12 oder neuer und installiertes Python 3. Fehlt Python 3, weist dich das Programm beim Start direkt darauf hin.

### KI einrichten (damit das Programm Inhalte versteht)

Damit Dateien_Aktionen Rechnungen, Briefe und Fotos selbstständig lesen und sinnvolle Namen vorschlagen kann, nutzt es eine künstliche Intelligenz (KI). Am einfachsten und sichersten läuft das über dein NotionaryAtlas-Konto:

1. Öffne im Browser den Marketplace von NotionaryAtlas bei **Dateien_Aktionen** und erstelle dort einen persönlichen **Zugangscode**. Er beginnt immer mit `na_`.
2. Klicke in Dateien_Aktionen ganz oben rechts auf **Einstellungen**.
3. Wähle bei **KI-Provider** den Eintrag **KI über NotionaryAtlas**.
4. Kopiere deinen Zugangscode in das Feld **NotionaryAtlas-Zugangscode**.
5. Klicke auf **Verbindung testen**. Erscheint eine grüne Bestätigung, ist alles bereit. Dieser Test ist kostenlos und verbraucht keine Credits.
6. Klicke unten auf **Einstellungen speichern**.

> Tipp: Oben rechts in der Kopfzeile siehst du jederzeit den aktuellen Zustand der KI. Steht dort ein Hinweis wie „Zugangscode fehlt“, klicke einfach direkt darauf – du landest sofort an der richtigen Stelle in den Einstellungen.

Wenn du stattdessen einen eigenen Google-Schlüssel, eine lokale KI auf deinem Mac oder die einfache Erkennung ohne KI nutzen möchtest, findest du alle Details dazu in Kapitel 15.

### Dein erster Probelauf (in 5 Minuten sicher ausprobieren)

Du brauchst zum Kennenlernen keinen riesigen Ordner. Probier das Programm am besten zuerst an einem kleinen Ordner oder an drei bis fünf Dateien aus:

1. Klicke oben links in der Leiste auf **Dateien**.
2. Klicke bei **Quellordner zum Scannen & Organisieren** auf **Durchsuchen...** und wähle zum Beispiel deinen Ordner **Downloads**.
3. Klicke rechts auf **1. Katalogisieren**. Das Programm liest nun alle Dateien ein und zeigt sie dir in einer Übersicht. Dabei wird noch nichts verändert.
4. Hake im **Dateikatalog** zum Ausprobieren einfach drei PDF-Dateien an (zum Beispiel eine Rechnung, einen Kontoauszug und eine Bestellbestätigung).
5. Klicke auf **KI-Vorschau für Auswahl** (oder für den ganzen Ordner oben auf **2. KI-Vorschau**). Das Programm liest den Text und schlägt neue, saubere Namen und Zielordner vor. Auch jetzt ist noch nichts auf der Festplatte passiert.
6. Prüfe im Unterreiter **KI-Umbenennung & Vorschau** jede Zeile. Du kannst jeden vorgeschlagenen Namen oder Ordner einfach anklicken und nach deinem Geschmack anpassen oder den Haken links herausnehmen.
7. Klicke auf **Jetzt anwenden** und bestätige. Erst jetzt werden die angehakten Dateien umbenannt und verschoben.
8. Möchtest du testen, wie das Zurücknehmen funktioniert: Klicke oben auf **Verlauf** und dort beim obersten Eintrag auf **Rückgängig machen**. Deine drei Dateien liegen sofort wieder genau so da wie vorher.

> Beispiel: Aus `Scan_20260314_001.pdf` im Ordner Downloads wird nach deiner Bestätigung `2026-03-14_Stadtwerke_Stromrechnung.pdf` im Ordner `03 Ablage/Wohnen`.

### Warum der Mac nach Zugriffsrechten fragt

macOS schützt deine persönlichen Bereiche (wie **Downloads**, **Dokumente**, **Schreibtisch** oder deine **Apple Fotos-Mediathek**). Deshalb erscheint beim ersten Zugriff ein kleines Systemfenster mit der Frage, ob Dateien_Aktionen darauf zugreifen darf. Bestätige diese Meldung mit **Erlauben**.

Hast du aus Versehen auf **Nicht erlauben** geklickt, kannst du die Entscheidung jederzeit ändern: Öffne auf dem Mac **Systemeinstellungen -> Datenschutz & Sicherheit** und setze bei **Dateien und Ordner** (bzw. bei **Fotos**) den Schalter für Dateien_Aktionen auf aktiv.

## 3. Die Oberfläche

Die Oberfläche ist bewusst klar nach Aufgaben getrennt. Ganz oben in der Kopfzeile findest du die **Bereichs-Leiste**, über die du jederzeit mit einem Klick zwischen den einzelnen Bereichen wechselst:

| Bereich oben | Wofür du ihn nutzt |
| --- | --- |
| **Dateien** | Ordner einlesen, doppelte Dateien finden, per KI umbenennen und automatisch sortieren |
| **Fotos** | Deine Apple Fotos-Mediathek (iCloud-Fotos) filtern, nach Orten suchen, Duplikate finden, Alben anlegen, löschen und Originale geprüft kopieren oder verschieben |
| **Projekte** | Laufende Vorhaben (z. B. Umzug, Urlaub, Renovierung) anlegen und nach Abschluss archivieren |
| **Steuer** | Alle steuerlich markierten Belege eines Jahres gesammelt anzeigen und kopieren |
| **Sicherung** | Sicherheitskopien deiner Ordner auf externe Festplatte, NAS oder Nextcloud erstellen |
| **Speicherplatz** | Große Dateien, alte Installationsdateien, Zwischenspeicher und Programme auf dem Mac aufräumen |
| **Verlauf** | Frühere Umbenennungen und Verschiebungen ansehen und bei Bedarf rückgängig machen |
| **Handbuch** | Dieses Handbuch (oben rechts in der Kopfzeile) |
| **Einstellungen** | KI-Zugang, Ordnungssystem, Namensstil und Updates (oben rechts in der Kopfzeile) |

Jeder Bereich zeigt dir ausschließlich die Werkzeuge, die dort wirklich dazugehören. Wenn du zum Beispiel auf **Fotos** oder **Sicherung** klickst, verschwindet die Ordnerauswahl der Dateien automatisch, damit du den vollen Platz auf dem Bildschirm hast.

### Die Ordnerauswahl (nur im Bereich „Dateien“)

- **Quellordner:** Der Ordner, den du aufräumen möchtest. Über **Durchsuchen...** wählst du ihn bequem per Fenster aus.
- **Eingang:** Dieser Knopf erscheint automatisch, sobald du das Ordnungssystem eingerichtet hast (Kapitel 7). Ein Klick trägt sofort deinen Ordner `01 Eingang` ein. Die kleine Zahl zeigt dir, wie viele neue Dateien dort auf dich warten.
- **Ohne Unterordner:** Ist dieser Haken gesetzt, liest das Programm nur die Dateien auf der obersten Ebene des Ordners ein und lässt bereits sortierte Unterordner in Ruhe.
- **1. Katalogisieren:** Liest den Ordner ein, ohne etwas zu ändern.
- **2. KI-Vorschau:** Analysiert den Ordner mit der KI und erstellt Vorschläge, ohne etwas zu ändern.

> Beispiel für „Ohne Unterordner“: In deinem Ordner **Downloads** liegen 15 lose PDF-Dateien und zusätzlich drei fertige Unterordner aus dem letzten Jahr. Mit dem Haken **Ohne Unterordner** kümmert sich das Programm nur um die 15 losen Dateien und fasst deine drei fertigen Unterordner nicht an.

## 4. Ordner katalogisieren

Bevor du aufräumst, verschaffst du dir einen Überblick. Genau dafür ist **1. Katalogisieren** da: Es durchsucht deinen gewählten Ordner, zählt alle Dateien, erkennt Dateitypen und liest auf Wunsch schon den Text aus Dokumenten – ohne eine einzige Datei zu verändern.

### Schritt für Schritt

1. Wähle im Bereich **Dateien** deinen Quellordner aus (z. B. **Downloads** oder **Schreibtisch**).
2. Klicke auf **1. Katalogisieren**.
3. Im Unterreiter **Dateikatalog** siehst du oben die Kennzahlen (Gesamtzahl, Gesamtgröße, gefundene Duplikate) und darunter die Kacheln der Dateitypen.

### Die Dateitypen-Übersicht

| Kategorie | Typische Dateien |
| --- | --- |
| DOKUMENTE | PDF, Word, Excel, Pages, Numbers, Textdateien |
| BILDER | JPG, PNG, HEIC, RAW-Fotos |
| VIDEOS | MP4, MOV |
| AUDIO | MP3, M4A, WAV |
| ARCHIVE | ZIP, DMG |
| CODE_DATEN | Programmcode, JSON, HTML |
| PROGRAMME | Programme (`.app`) und Pakete wie die Fotos-Mediathek |

Ein Klick auf eine Kachel (z. B. **DOKUMENTE**) filtert die Dateiliste darunter sofort auf genau diese Art.

### Dateien filtern, ansehen und gezielt bearbeiten

- **Suchen & Filtern:** Tippe ein Wort ins Suchfeld (z. B. `Rechnung`) oder filtere nach Dateiendung (z. B. nur `.pdf`).
- **Sortieren:** Klicke auf die Sortierung, um die größten oder ältesten Dateien nach oben zu holen.
- **Vorschau öffnen:** Ein Klick auf eine Zeile zeigt dir eine Vorschau der Datei – bei PDFs und Scans sogar den Text, den die Texterkennung gelesen hat.
- **Nur bestimmte Dateien auswählen:** Setze links die Haken bei einzelnen Dateien. Oben über der Tabelle erscheint sofort eine Aktionsleiste mit diesen Möglichkeiten:
  - **KI-Vorschau für Auswahl:** Schickt nur deine angehakten Dateien an die KI. Das geht viel schneller und spart Credits.
  - **KI-Präfix:** Stellt allen neuen Namen ein eigenes Kürzel voran, z. B. `2026_` oder `Projekt_`.
  - **In Ordner verschieben / kopieren...:** Verschiebt oder kopiert deine Auswahl direkt in einen beliebigen Ordner (auf Wunsch in einen neu angelegten Unterordner).
  - **Löschen:** Legt die markierten Dateien sicher in den Papierkorb des Mac.

> Beispiel: In deinem Ordner liegen 200 Dateien, aber du willst heute nur die 8 PDF-Rechnungen sortieren. Klicke auf die Kachel **DOKUMENTE**, wähle bei der Dateiendung `.pdf`, hake die 8 Rechnungen an und klicke auf **KI-Vorschau für Auswahl**.

### Programme und Pakete

Programme (`.app`) oder Spezial-Pakete wie die Apple Fotos-Mediathek sind technisch gesehen Ordner, erscheinen auf dem Mac aber wie eine einzelne Datei. Dateien_Aktionen behandelt sie genau wie der Finder als **einen Eintrag** unter **PROGRAMME**. Sie werden nie zerlegt, nie umbenannt und von KI-Vorschau, Autopilot und Duplikat-Suche bewusst ausgelassen.

## 5. Duplikate und ähnliche Fotos

Gerade in Ordnern wie **Downloads** oder alten Backup-Ordnern liegen Dateien oft doppelt oder dreifach (`Rechnung.pdf`, `Rechnung (1).pdf`, `Kopie von Rechnung.pdf`). Der **Duplikate-Manager** findet sie zuverlässig, auch wenn sie völlig unterschiedlich heißen.

### Exakte Duplikate sicher aufräumen

Das Programm vergleicht den echten Dateiinhalt über eine Prüfsumme, nicht den Dateinamen. Zwei Dateien mit unterschiedlichem Namen, aber identischem Inhalt landen zusammen in einer Gruppe.

1. Katalogisiere den gewünschten Ordner über **1. Katalogisieren**.
2. Klicke im Bereich **Dateien** auf den Unterreiter **Duplikate-Manager**.
3. Entscheide oben bei der Schnellauswahl, welche Datei je Gruppe bleiben soll:
   - **Älteste behalten:** Behält das ursprüngliche Original und hakt alle neueren Kopien zum Löschen an.
   - **Neueste behalten:** Behält die zuletzt geänderte Kopie und hakt ältere Fassungen an.
4. Prüfe kurz die gesetzten Haken. Du kannst jede Datei einzeln ab- oder anhaken.
5. Klicke auf **Ausgewählte Duplikate in den Papierkorb**.

> Hinweis: Alle entfernten Duplikate liegen danach im Papierkorb des Mac. Erst wenn du den Papierkorb leerst, sind sie endgültig weg.

### Optisch ähnliche Fotos in einem Ordner

Unter den exakten Duplikaten erscheinen Gruppen von Fotos, die sich optisch stark ähneln (zum Beispiel fünf fast gleiche Aufnahmen einer Serienaufnahme oder ein Foto einmal groß und einmal verkleinert). Hier ist bewusst **nichts vorab angehakt**, weil „ähnlich“ nicht „identisch“ bedeutet – du entscheidest selbst mit einem Blick auf die Vorschaubilder, welche Aufnahme bleiben soll.

> Tipp: Möchtest du statt eines einzelnen Ordners deine gesamte **Apple Fotos-Mediathek (iCloud-Fotos)** nach doppelten Fotos durchsuchen, nutze dafür den eigenen Bereich **Fotos** -> **Duplikate finden** (siehe Kapitel 13).

## 6. KI-Vorschau und Umbenennen

Die KI-Vorschau nimmt dir die lästigste Arbeit ab: Dateien öffnen, lesen, ein Datum suchen, einen sinnvollen Namen tippen und den passenden Ordner finden.

### Was im Hintergrund passiert

1. **Text auslesen:** Bei PDFs, Word- und Textdateien liest das Programm den Text aus. Bei gescannten Briefen oder abfotografierten Kassenzetteln liest Apples eingebaute Texterkennung (OCR) den Text direkt auf deinem Mac (bei langen PDFs die ersten fünf Seiten).
2. **Zusatzdaten sammeln:** Bei Fotos, Videos und Audiodateien fließen Aufnahmedatum, Aufnahmeort, Kamera und Dauer mit ein.
3. **Vorschlag erstellen:** Der Textanfang (und bei Bildern eine kleine Vorschau) geht an die KI. Sie erkennt Absender, Thema, Datum, Steuer-Relevanz und schlägt einen klaren Dateinamen samt Zielordner vor.
4. **Vorschau anzeigen:** Alle Vorschläge landen übersichtlich in einer Tabelle. Bis hierhin ist noch keine einzige Datei verändert worden.

Falls gerade keine Internetverbindung besteht oder kein KI-Zugang eingerichtet ist, springt automatisch eine einfachere Erkennung nach festen Regeln ein. Du erkennst das an einem entsprechenden Hinweis in der Zeile.

### Die Vorschau-Tabelle verstehen und anpassen

| Spalte | Was du hier siehst und tun kannst |
| --- | --- |
| Haken links | Nur angehakte Zeilen werden beim Anwenden ausgeführt |
| Ursprüngliche Datei | Der bisherige Dateiname und wo die Datei aktuell liegt |
| Neuer Name | Der Namensvorschlag – klicke einfach hinein, um ihn frei zu ändern |
| Zielordner | Der vorgeschlagene Ordner – ebenfalls frei änderbar |
| KI-Erkennung | Kurze Zusammenfassung, erkannte Art, Absender, Datum und Hinweise |

Wichtige Kennzeichen in der Tabelle:

- **Neue Kategorie – wird angelegt (gelb):** Im Modus „Ablage“ passt keiner deiner vorhandenen Ordner. Lässt du den Haken stehen, legt das Programm diesen neuen Ordner an. Möchtest du stattdessen einen bestehenden Ordner nutzen, trage ihn einfach im Feld **Zielordner** ein.
- **Projekt – nach „02 Projekte“:** Die Datei passt zu einem deiner laufenden Projekte und wird dorthin vorgeschlagen.
- **Steuer mit Jahr:** Die KI hat erkannt, dass der Beleg für deine Steuererklärung relevant sein könnte (z. B. Arztrechnung, Spendenquittung, Handwerkerrechnung), und markiert ihn mit dem passenden Steuer-Tag.
- **Cache:** Diese Datei wurde schon einmal analysiert. Das Ergebnis kommt aus dem Zwischenspeicher und kostet keine neuen Credits.

### Vorschläge anwenden

1. Gehe die Tabelle kurz durch, korrigiere bei Bedarf einzelne Namen oder Ordner und entferne den Haken bei Dateien, die du noch nicht verschieben willst.
2. Wähle die gewünschten Optionen:
   - **macOS Finder-Tags & Spotlight-Kommentar setzen:** Hängt Schlagwörter wie Absender, Dokumentart, Jahr und ggf. `Steuer 2026` an die Datei und speichert eine kurze Zusammenfassung im Spotlight-Kommentar. Damit findest du die Datei später auch über die Mac-Suche (Spotlight) sofort wieder.
   - **Kopieren (statt Verschieben):** Ideal, wenn du erst sicher sein willst – die Originaldateien bleiben unberührt am alten Ort, und im Ziel entstehen die umbenannten Kopien.
3. Klicke auf **Jetzt anwenden** und bestätige die Rückfrage.

> Hinweis: Existiert am Ziel schon eine Datei mit exakt demselben Namen, hängt Dateien_Aktionen automatisch `_1`, `_2` usw. an. Bestehende Dateien werden niemals überschrieben.

### Neu analysieren

Hast du in den Einstellungen den Namensstil geändert oder neue Kategorien angelegt, klicke auf **Neu analysieren (Cache ignorieren)**. Dann fragt das Programm die KI erneut an (das verbraucht wieder Credits).

### Welcher Namensstil passt zu dir?

Das Datum steht immer im Format `JJJJ-MM-TT` ganz vorn. Der große Vorteil: Im Finder sortieren sich alle Rechnungen, Briefe und Fotos automatisch perfekt zeitlich – egal ob im Januar oder Dezember.

| Namensstil | Beispiel | Wann sinnvoll |
| --- | --- | --- |
| **Schema** | `2026-03-14_Telekom_Rechnung_Mobilfunk.pdf` | Klassisch mit Unterstrichen, ohne Umlaute – ideal, wenn Dateien oft weitergegeben oder in andere Systeme hochgeladen werden |
| **Lesbar** | `2026-03-14 Telekom Mobilfunk März.pdf` | Wie ein normaler Satz mit Leerzeichen und Umlauten – sehr angenehm zu lesen im Finder |

Den Stil wählst du jederzeit unter **Einstellungen**.

## 7. Das Ordnungssystem

Viele Menschen scheitern beim Ordnung-Halten nicht an Faulheit, sondern weil sie zu viele komplizierte Ordner haben („Rechnungen 2023“, „Wichtig“, „Steuer“, „Telekom“). Nach einem halben Jahr weiß niemand mehr, wo eine Datei hingehört. Das Ordnungssystem von Dateien_Aktionen löst dieses Problem mit einer einfachen Idee aus dem Alltag.

### Die Idee: wie eine aufgeräumte Wohnung

Stell dir deine digitalen Dokumente wie eine Wohnung mit genau vier festen Orten vor:

| Ordner | Vergleich aus dem Alltag | Was hineinkommt |
| --- | --- | --- |
| `01 Eingang` | Dein Briefkasten | Alles Neue, das noch sortiert werden muss: Downloads, Scans, E-Mail-Anhänge |
| `02 Projekte` | Dein Schreibtisch | Dinge, an denen du gerade aktiv arbeitest (z. B. Umzug, Urlaub, Hauskauf) |
| `03 Ablage` | Deine Schränke und Ordner | Dauerhafte Themenbereiche wie Finanzen, Versicherung, Wohnen, Auto, Arzt |
| `Archiv` | Dein Keller | Abgeschlossene Projekte und alte Unterlagen, die du aufbewahren willst, aber kaum noch brauchst |

> Beispiel für den Lebensweg einer Datei: Du lädst deine neue Kfz-Versicherungspolice herunter. Sie landet im Briefkasten (`01 Eingang`). Mit einem Klick auf **2. KI-Vorschau** erkennt das Programm den Inhalt und legt sie sauber benannt als `2026-04-02_HUK_Kfz_Versicherung.pdf` in deinen Schrank `03 Ablage/Auto` (oder `03 Ablage/Versicherung`).

### Fünf einfache Regeln, die alles leicht machen

1. **Themen statt Firmennamen:** Ein Ordner heißt `Versicherung` oder `Auto`, nicht `Allianz` oder `VW`. Wechselst du den Anbieter, bleibt deine Ordnung trotzdem gleich.
2. **Keine Jahresordner:** Das Jahr steht schon am Anfang jedes Dateinamens (`2026-...`). Du musst nie wieder überlegen, ob der Vertrag im Ordner 2024 oder 2026 liegt.
3. **Kein eigener Ordner „Steuer“:** Eine Arztrechnung gehört in den Ordner `Arzt` – und bekommt zusätzlich das unsichtbare Etikett `Steuer 2026`. So liegt jede Datei nur einmal auf dem Mac und taucht trotzdem im Bereich **Steuer** auf.
4. **Klare Namen ohne Ballast:** Liegt ein Dokument im Ordner `Anschaffungen`, reicht `2026-05-10 Waschmaschine Bosch.pdf`.
5. **Datum immer vorn:** Mit `JJJJ-MM-TT` stimmt die Reihenfolge im Finder immer automatisch.

### In 2 Minuten einrichten

1. Klicke oben rechts auf **Einstellungen** und scrolle zum Abschnitt **Ordnungssystem**.
2. Klicke bei **Basisordner** auf **Wählen...** und wähle einen zentralen Ort – sehr empfehlenswert ist ein neuer Ordner in **iCloud Drive** (dann hast du deine Dokumente auch auf iPhone und iPad dabei) oder im Ordner **Dokumente**.
3. Entscheide, ob die bewährten Start-Kategorien gleich mit angelegt werden sollen (Anschaffungen, Arbeit, Arzt, Auto, Finanzen, Versicherung, Wohnen).
4. Klicke auf **Grundstruktur anlegen** und bestätige.

Bestehende Dateien werden dabei nicht angerührt. Das Programm schaltet automatisch in den Sortiermodus **Ablage** und merkt sich `01 Eingang` für den Autopiloten (ohne ihn ungefragt zu starten).

### Der Einrichtungsassistent (maßgeschneiderte Kategorien)

Wenn du dir nicht sicher bist, welche Ordner zu deinem Leben passen, entwirft ein kleiner Assistent einen persönlichen Vorschlag für dich:

1. Wähle in den **Einstellungen** unter **Ordnungssystem** deinen Basisordner.
2. Klicke auf **Assistent starten**.
3. Beantworte fünf kurze Fragen zu deinem Alltag (Beruf, Familie/Wohnen, typische Unterlagen, Hobbys und wie fein du unterteilen möchtest).
4. Klicke auf **Vorschlag erstellen**.
5. Prüfe den Ordnerbaum und entferne einfach den Haken bei Ordnern, die du nicht brauchst. Darunter siehst du direkt Beispiel-Dateinamen.
6. Klicke auf **Ausgewählte Ordner anlegen**.

> Hinweis: Der Assistent sendet deine fünf Antworten einmalig an den eingestellten KI-Anbieter. Ohne KI bekommst du einen festen Standardvorschlag.

Du kannst deine Kategorien später jederzeit ganz normal im Finder umbenennen, ergänzen oder löschen. Dateien_Aktionen orientiert sich immer live an den Ordnern, die aktuell in `03 Ablage` liegen.

### Die beiden Sortiermodi

| Modus | Was passiert beim Sortieren |
| --- | --- |
| **Frei** | Die KI erfindet passende Unterordner direkt innerhalb des Ordners, den du gerade scannst. Gut zum einmaligen Aufräumen eines fremden Ordners. |
| **Ablage** | Die KI sortiert strikt in deine festen Kategorien unter `03 Ablage` (oder in ein laufendes Projekt) – egal ob du Downloads, Schreibtisch oder Eingang scannst. |

### Dein entspannter Alltag mit dem Ordnungssystem

1. Alles Neue (Downloads, Scans, Anhänge) legst du einfach in `01 Eingang` ab.
2. Einmal pro Woche klickst du im Bereich **Dateien** auf den gelben Knopf **Eingang** (die Zahl zeigt dir, wie viele Dateien warten) und dann auf **2. KI-Vorschau**.
3. Kurz prüfen, **Jetzt anwenden** klicken – fertig. Dein Briefkasten ist wieder leer.

## 8. Projekte

Ein Projekt ist alles, was einen Anfang und irgendwann ein Ende hat: ein Umzug, eine Urlaubsreise, eine Küchenrenovierung, eine Hochzeit oder eine Bewerbung. Alle Projekte liegen ordentlich beisammen in `02 Projekte`.

### Ein Projekt anlegen

1. Klicke ganz oben in der Leiste auf **Projekte**.
2. Gib einen kurzen, klaren Namen ein, zum Beispiel `Umzug` oder `Sommerurlaub Italien`.
3. Optional: Trage ein Zieldatum (Termin) ein, falls das Vorhaben einen festen Stichtag hat.
4. Klicke auf **Projekt anlegen**.

Mit Termin benennt das Programm den Ordner automatisch mit Datum vorn (z. B. `2026-12-05_Umzug`), sodass das dringendste Projekt immer oben steht. Ohne Termin entsteht ein einfacher Ordner wie `Küchenrenovierung`.

### Wie Dateien ins Projekt kommen

Solange ein Projekt aktiv in `02 Projekte` liegt, kennt die KI es automatisch. Scannst du eine Datei, die eindeutig dazu gehört (z. B. den Mietvertrag oder das Angebot der Umzugsfirma), schlägt die KI-Vorschau direkt deinen Projektordner als Ziel vor. Natürlich kannst du auch jederzeit im Finder selbst Dateien hineinziehen.

### Projekt abschließen, wenn es vorbei ist

Ist der Urlaub vorbei oder der Umzug geschafft, räumst du deinen „Schreibtisch“ mit drei Klicks wieder frei:

1. Klicke beim fertigen Projekt auf **Abschließen…**.
2. Wähle aus, was mit dem gesamten Projektordner passieren soll:
   - **Archiv:** Das Projekt ist erledigt, du möchtest die Unterlagen aber sicher aufbewahren (Standard für die meisten Projekte).
   - **Ablage:** Du brauchst die Unterlagen dauerhaft im Alltag und ordnest den Ordner einer Kategorie in `03 Ablage` zu (z. B. `Wohnen`).
   - **Papierkorb:** Wird gar nicht mehr gebraucht.
3. Klicke auf **Verschieben** und bestätige.

> Beispiel: Nach deiner Küchenrenovierung liegen 25 Angebote, Pläne und Rechnungen im Projekt `2026-06-01_Kueche`. Nach Abschluss schiebst du den ganzen Ordner mit einem Klick ins `Archiv` oder unter `03 Ablage/Wohnen`.

## 9. Steuer

Zur Steuererklärung beginnt bei vielen das große Suchen in zehn verschiedenen Ordnern. Dateien_Aktionen löst das ohne doppelte Dateien:

### Das Prinzip: Etiketten (Tags) statt Extra-Ordner

Jeder Beleg bleibt in dem Ordner, in den er inhaltlich gehört – die Zahnarztrechnung bei `Arzt`, die Kfz-Versicherung bei `Auto`, die Handwerkerrechnung bei `Wohnen`. Gleichzeitig bekommt die Datei ein unsichtbares Etikett (Finder-Tag) wie `Steuer 2026`.

- **Automatisch durch die KI:** Beim Sortieren erkennt die KI steuerrelevante Belege und setzt das Tag automatisch (sofern der Haken **macOS Finder-Tags & Spotlight-Kommentar setzen** aktiv ist). Dabei zählt immer das Steuerjahr, zu dem der Beleg gehört – eine im Januar 2026 erhaltene Bescheinigung für 2025 bekommt also `Steuer 2025`.
- **Jederzeit von Hand ergänzbar:** Im Finder einfach Rechtsklick auf eine Datei -> **Tags…** und `Steuer 2026` eintippen. Das Programm findet diese Dateien genauso.

> Hinweis: Die Markierung durch die KI ist eine praktische Vorsortierung, ersetzt aber keine Steuerberatung. Prüfe die Liste vor der Abgabe selbst.

### Steuererklärung in 2 Minuten vorbereiten

1. Klicke ganz oben in der Leiste auf **Steuer**.
2. Wähle das gewünschte Steuerjahr aus. Du siehst sofort alle gefundenen Belege dieses Jahres samt Ordner. Mit **Im Finder** springst du bei Fragen direkt zur Datei.
3. Klicke auf **In Ordner kopieren…** und wähle ein Ziel (z. B. deinen Schreibtisch oder einen USB-Stick).

Das Programm erstellt dort einen Ordner `Steuer-Belege` mit dem gewählten Jahr, sauber nach Kategorien sortiert. Es handelt sich um Kopien – deine Originale bleiben ordentlich in deiner Ablage liegen. Diesen Ordner kannst du direkt an deine Steuerberatung weitergeben oder für ELSTER nutzen.

## 10. Autopilot

Der Autopilot ist dein automatischer Assistent im Hintergrund: Er schaut regelmäßig in ausgewählte Ordner und sortiert neue Dateien selbstständig ein – **ohne dass du vorher eine Vorschau bestätigen musst**.

> Tipp für Einsteiger: Nutze zuerst ein paar Tage lang die normale **2. KI-Vorschau**. Erst wenn du merkst, dass dir die Vorschläge fast immer gefallen, schalte den Autopiloten ein.

### Autopilot sicher einrichten und testen

1. Klicke oben auf **Dateien** und dann auf den Unterreiter **Autopilot / Wächter**.
2. Trage unter **Überwachte Ordner** den oder die Ordner ein, die beobachtet werden sollen (am besten beginnst du nur mit `01 Eingang`). Über **Ordner hinzufügen...** wählst du ihn bequem aus.
3. Klicke auf **Autopilot-Einstellungen speichern**.
4. Teste zuerst gefahrlos mit **Jetzt sofort prüfen**: Der Autopilot macht genau einen Durchlauf und bleibt danach aus. Im Bereich **Verlauf** kannst du sofort prüfen, was er getan hat – und es bei Bedarf rückgängig machen.
5. Wenn alles passt, klicke auf **Autopilot starten**.

### Die Einstellungen verständlich erklärt

| Einstellung | Bedeutung |
| --- | --- |
| Überwachte Ordner | Nur Dateien direkt auf der obersten Ebene dieser Ordner werden sortiert, keine Unterordner |
| Zentraler Zielordner | Leer lassen, wenn das Ordnungssystem (`03 Ablage`) genutzt werden soll |
| Prüf-Intervall | Alle wie viele Sekunden nach neuen Dateien geschaut wird |
| Mindestalter Datei | Sicherheits-Wartezeit (in Sekunden), damit laufende Downloads nicht zu früh angefasst werden |
| Finder-Tags setzen | Hängt automatisch Schlagwörter und Steuer-Tags an |
| System-Mitteilung | Zeigt oben rechts am Mac eine kurze Meldung, sobald eine Datei einsortiert wurde |
| Kopieren statt Verschieben | Lässt die Originaldatei zusätzlich im überwachten Ordner liegen |

### Was passiert mit unklaren Dateien?

Im Modus **Ablage** legt der Autopilot **niemals eigenmächtig neue Kategorien** an. Passt eine neue Datei in keinen deiner bestehenden Ordner, lässt der Autopilot sie einfach sicher im Eingang liegen und zeigt dir an, wie viele Dateien dort auf deine manuelle Prüfung warten.

> Achtung: Wenn du auch deinen Ordner **Downloads** in die Liste aufnimmst, räumt der Autopilot jede heruntergeladene Datei nach Ablauf der Wartezeit automatisch in deine Ablage. Füge **Downloads** nur hinzu, wenn du das ausdrücklich möchtest.

### Hintergrunddienst (läuft auch bei geschlossenem Fenster)

Wenn du im Bereich **Autopilot / Wächter** den **macOS Hintergrunddienst** aktivierst, startet der Dienst automatisch beim Einschalten deines Mac – du musst das Fenster von Dateien_Aktionen dann nicht einmal geöffnet lassen. Derselbe Dienst führt auch deine geplanten Sicherungen aus (Kapitel 11). Der Autopilot sortiert darin aber nur, solange du ihn auch wirklich gestartet hast.

## 11. Sicherung

Die Sicherung kopiert Ordner oder einzelne Dateien an einen zweiten Ort. Die Originale werden nie verändert.

> Wichtig: Die Sicherung ist nicht verschlüsselt und ersetzt kein Time Machine. Sie sichert die Ordner, die du auswählst, nicht das ganze System.

### Die Ziele

| Ziel | So trägst du es ein |
| --- | --- |
| Externe Festplatte oder USB-Stick | Ordner unter `/Volumes/Name der Platte` |
| NAS | Eingebundene Freigabe unter `/Volumes/Name der Freigabe` |
| Google Drive, OneDrive, iCloud Drive | Der Ordner, den das Programm des Dienstes auf dem Mac anlegt |
| Nextcloud mit Nextcloud-Programm | Der Nextcloud-Ordner auf dem Mac |
| Nextcloud ohne Nextcloud-Programm | Ziel „Nextcloud direkt“ |

Bei Cloud-Ordnern kopiert Dateien_Aktionen in den Ordner, und das Programm des Dienstes lädt die Dateien hoch. Im Ziel entsteht immer ein Ordner `Dateien_Aktionen-Sicherung` mit einem Unterordner je Auftrag.

### Die zwei Arten

| | Spiegel | ZIP-Archiv |
| --- | --- | --- |
| Was entsteht | Die Dateien einzeln, in gleicher Ordnerstruktur | Je Lauf eine gepackte Datei mit Datum im Namen |
| Was ein Lauf kopiert | Nur Neues und Geändertes | Jedes Mal alles |
| Ältere Stände | Ersetzte und gelöschte Dateien in „Frühere Versionen“ | Die letzten Archive |
| Aufräumen | Frühere Versionen nach einstellbaren Tagen | Ältere Archive über der eingestellten Anzahl |
| Geeignet für | Große Ordner, häufige Läufe | Kleinere Ordner, Weitergabe, platzsparendes Aufbewahren |

Beim Spiegel liegt der aktuelle Stand im Unterordner „Aktuell“. Wird eine Datei geändert oder gelöscht, wandert die bisherige Fassung nach „Frühere Versionen“ in einen Ordner mit Datum und Uhrzeit. Beim ZIP-Archiv entsteht kein neues Archiv, wenn sich seit dem letzten nichts geändert hat.

### Einen Auftrag anlegen

1. Reiter „Sicherung“ öffnen.
2. „Neuer Auftrag“ klicken.
3. Einen **Namen** vergeben, zum Beispiel „Ablage auf NAS“. Er ist zugleich der Ordnername im Ziel.
4. Bei **Was soll gesichert werden?** die Quellen eintragen, eine pro Zeile. „Ordner hinzufügen...“ öffnet den Auswahldialog, „Ordnungssystem“ trägt deinen Basisordner ein.
5. Bei **Wohin?** „Ordner“ oder „Nextcloud direkt“ wählen und das Ziel eintragen.
6. Die **Art** wählen: Spiegel oder ZIP-Archiv.
7. Festlegen, wie lange frühere Versionen bleiben (Spiegel) oder wie viele Archive (ZIP).
8. Den **Zeitplan** wählen.
9. Optional „mit Prüfsumme kontrollieren“ anhaken.
10. „Auftrag speichern“ klicken.
11. Mit „Jetzt sichern“ den ersten Lauf starten.

> Hinweis: Name und Art lassen sich nach dem ersten Lauf nicht mehr ändern. Lege dafür einen neuen Auftrag an.

### Der Zeitplan

| Zeitplan | Wann gesichert wird |
| --- | --- |
| Nur von Hand | Wenn du „Jetzt sichern“ klickst |
| Stündlich | Zu jeder vollen Stunde |
| Täglich | Zur gewählten Uhrzeit |
| Wöchentlich | An den gewählten Wochentagen zur gewählten Uhrzeit |

**Verpasste Termine werden nachgeholt:** War der Mac aus oder das Ziel nicht erreichbar, läuft die Sicherung bei der nächsten Gelegenheit.

Geplante Sicherungen laufen, solange das Programm geöffnet ist. Sollen sie auch ohne geöffnetes Fenster laufen, aktiviere im Reiter „Sicherung“ unter „Zeitplan im Hintergrund“ den Hintergrunddienst.

> Hinweis: Der Hintergrunddienst braucht eventuell die Erlaubnis, auf deine Ordner, externe Platten und Netzlaufwerke zuzugreifen. Scheitern geplante Läufe mit „nicht lesbar“, erlaube den Zugriff in den Systemeinstellungen unter „Datenschutz & Sicherheit“.

### Schritt für Schritt: externe Festplatte

1. Die Festplatte anschließen.
2. Neuen Auftrag anlegen, bei „Wohin?“ „Ordner“ wählen.
3. Bei „Zielordner“ auf „Wählen...“ klicken und die Festplatte oder einen Ordner darauf wählen.
4. Optional anhaken: „Zusätzlich sichern, sobald das Laufwerk angeschlossen wird“.
5. Speichern und „Jetzt sichern“.

Ist die Platte nicht angeschlossen, schreibt das Programm nichts und zeigt „Ziel nicht erreichbar“. Mit einem Zeitplan wartet der Auftrag, bis die Platte wieder da ist.

### Schritt für Schritt: NAS

1. Die Freigabe im Finder verbinden: „Gehe zu“ → „Mit Server verbinden…“, Adresse eingeben, anmelden und das Passwort im Schlüsselbund sichern.
2. Neuen Auftrag anlegen, Ziel „Ordner“, und die Freigabe unter `/Volumes` wählen.
3. Bei „NAS automatisch verbinden“ die Adresse eintragen, etwa `smb://nas.local/Sicherung`. Das Programm bindet die Freigabe dann vor jedem Lauf selbst ein.
4. Speichern und „Jetzt sichern“.

Das Passwort speichert Dateien_Aktionen nicht. Es kommt aus dem Schlüsselbund des Mac.

### Schritt für Schritt: Google Drive, OneDrive, iCloud Drive

1. Das Programm des Dienstes muss auf dem Mac eingerichtet sein, sodass sein Ordner im Finder erscheint.
2. Neuen Auftrag anlegen, Ziel „Ordner“.
3. Als Zielordner den Ordner des Dienstes wählen, am besten einen Unterordner wie „Sicherungen“.
4. Speichern und „Jetzt sichern“.

Das Hochladen übernimmt das Programm des Dienstes. Eine Sicherung ist erst wirklich in der Cloud, wenn dieses Programm fertig ist.

### Schritt für Schritt: Nextcloud direkt

1. In der Nextcloud im Browser anmelden, „Einstellungen“ → „Sicherheit“ öffnen und unter „Geräte & Sitzungen“ ein **App-Passwort** erstellen.
2. Im Reiter „Sicherung“ unter „Nextcloud direkt verbinden“ die Adresse (mit `https://`), den Benutzernamen und das App-Passwort eintragen.
3. „Verbindung testen“ klicken, danach „Speichern“.
4. Neuen Auftrag anlegen, bei „Wohin?“ „Nextcloud direkt“ wählen.
5. Bei „Ordner in der Nextcloud“ einen Ordner eintragen, zum Beispiel „Sicherungen“.
6. Speichern und „Jetzt sichern“.

> Hinweis: Verwende ein App-Passwort, nicht dein normales Passwort. Es lässt sich in der Nextcloud jederzeit einzeln widerrufen. Sehr große einzelne Dateien können an einer Größengrenze des Servers scheitern.

### Während einer Sicherung

Oben im Reiter zeigt der Balken den Fortschritt der aktuellen Phase. Beim Packen eines ZIP-Archivs zählt die App Dateien. Beim Hochladen in die Nextcloud zeigt sie die gesendete Datenmenge. Danach wartet sie auf die Bestätigung der Nextcloud. Das Ergebnis des abgeschlossenen Auftrags steht unter **Letzte Läufe**. „Abbrechen“ beendet den Lauf; bereits Gesichertes bleibt. Es läuft immer nur eine Sicherung zur selben Zeit.

### Wiederherstellen

Für Sicherungen in einen Ordner:

1. Beim Auftrag auf „Wiederherstellen“ klicken.
2. Oben den Stand wählen: „Aktueller Stand“, eine frühere Version oder ein Archiv.
3. Durch die Ordner klicken, bis du die Datei oder den Ordner siehst.
4. Wählen:
   - **Zurücklegen:** an den ursprünglichen Ort.
   - **In Ordner…:** in einen Ordner deiner Wahl.

Vorhandene Dateien werden nie überschrieben. Liegt am Ziel schon eine Datei mit dem Namen, bekommt die wiederhergestellte einen Zähler (`_1`). Finder-Tags werden wieder gesetzt. Der Schritt steht im Protokoll und lässt sich zurücknehmen.

Sicherungen mit „Nextcloud direkt“ stellst du in der Nextcloud selbst wieder her. Die Dateien liegen dort unverändert.

### Was die Sicherung schützt

- **Laufwerk nicht angeschlossen:** Es wird nichts geschrieben. Die Daten landen nicht versehentlich auf der internen Platte.
- **Quelle nicht erreichbar:** Ihre Sicherung bleibt unangetastet. Der Lauf gilt als nicht erledigt und wird wiederholt.
- **Aufräumen nur im eigenen Ordner:** Das Programm löscht ausschließlich in seinem Ordner `Dateien_Aktionen-Sicherung`.
- **Finder-Tags:** Viele Platten und Cloud-Ordner speichern keine Tags. Sie werden deshalb zusätzlich in einer Begleitdatei gesichert.
- **Auftrag löschen:** Entfernt nur den Auftrag. Die gesicherten Dateien bleiben im Ziel.

### Das Protokoll der Läufe

Unter „Letzte Läufe“ steht zu jedem Lauf Zeitpunkt, Auslöser, Dauer und Ergebnis. Konnte eine Datei nicht gesichert werden, steht sie dort mit dem Grund.

## 12. Speicherplatz

Der Reiter **Speicherplatz** zeigt, was auf deiner Festplatte den Platz belegt, und gibt ihn auf Wunsch frei. Er sucht auch in versteckten Ordnern, die der Finder nicht anzeigt – dort liegen oft die größten Brocken.

> Hinweis: Das Programm räumt nur in deinem Benutzerordner auf. Alles außerhalb wird angezeigt, aber nie gelöscht.

### Freigaben einrichten

macOS speichert deine Freigaben für die App. Beim Wechsel von einer älteren Ausgabe auf die mit der Entwickler-ID signierte App kann macOS erneut fragen.

1. Öffne die installierte App aus „Programme“.
2. Öffne **Speicherplatz**.
3. Klicke unter **Freigaben einrichten** auf **Festplattenvollzugriff öffnen**.
4. Füge **Dateien_Aktionen** über das Pluszeichen hinzu, falls sie in der Liste fehlt.
5. Aktiviere den Schalter für **Dateien_Aktionen**.
6. Beende die App vollständig.
7. Öffne sie erneut aus „Programme“.

Wenn macOS gesondert nach Fotos fragt, führt **Fotos-Freigabe öffnen** zur passenden Einstellung. Erteile dort den gewünschten Zugriff, wenn die App aufgeführt ist. Einzelne Ordner können auch mit Festplattenvollzugriff gesperrt bleiben.

### Die Systemfestplatte untersuchen

1. Öffne **Speicherplatz**.
2. Klicke auf **Systemfestplatte**.
3. Wähle bei **Größte Dateien ab** die gewünschte Mindestgröße.
4. Klicke auf **Durchsuchen**.
5. Öffne **Programme** oder **Größte Dateien**, um die größten Treffer zuerst zu sehen.

Die Suche misst das Datenvolume deines Mac. Dort liegen unter anderem die Benutzerordner und die installierten Programme. Das Kuchendiagramm zeigt die größten gemessenen Einträge der obersten Ebene. Kleinere Einträge sind unter **Weitere gemessene Daten** zusammengefasst. Bei der Systemfestplatte zeigt das Diagramm auch **Frei** und **Belegt, nicht zugeordnet**. Übersteigt die Summe der gemessenen Größen den belegten Platz, zeigt das Diagramm nur die Verteilung der Messwerte. Der Ring oben bezieht sich auf die gesamte Kapazität des Laufwerks.

### Einen Ordner durchsuchen

1. Öffne den Reiter **Speicherplatz**.
2. Wähle oben einen der Knöpfe – **Benutzerordner**, **Downloads**, **Schreibtisch**, **Filme**, **Bilder**, **Dokumente** – oder klicke **Anderer Ordner …** und suche einen Ordner aus.
3. Stelle bei **Größte Dateien ab** ein, ab welcher Größe eine einzelne Datei in der Liste erscheinen soll. Voreingestellt sind 100 MB.
4. Klicke **Durchsuchen**.

Während der Suche siehst du, wie viele Ordner und Dateien schon gezählt sind und wo das Programm gerade liest. Mit **Abbrechen** hörst du jederzeit auf – es wird dabei nichts verändert. Der ganze Benutzerordner kann ein paar Minuten dauern.

Ganz oben steht, wie viel Platz die Festplatte insgesamt hat, wie viel belegt und wie viel frei ist.

### Warum die Größe von der Anzeige im Finder abweicht

Das Programm misst die Speicherblöcke der lesbaren Dateien. Gemeinsam genutzte Blöcke und lokale Schnappschüsse können dazu führen, dass beim Löschen weniger Platz frei wird. Der Finder rechnet bei Ordnern oft anders und zählt zum Beispiel Dateien doppelt, die mehrfach verknüpft sind. Darum kann der Finder für denselben Ordner eine viel größere Zahl nennen. Unter dem Ergebnis steht immer, wie gemessen wurde.

### Große Bilder und Videos zum Sichern finden

1. Wähle bei **Größte Dateien ab** die Mindestgröße. Mit **1 MB** findest du auch kleinere Fotos.
2. Klicke auf **Durchsuchen**.
3. Klicke unter **Große Dateien nach Art** auf **Bilder** oder **Videos**.
4. Öffne einen Fund mit **Im Finder**.
5. Kopiere die gewünschten Dateien auf ein separates Laufwerk.
6. Prüfe die gesicherten Dateien, bevor du die lokalen Originale entfernst.

Die Karten zeigen Anzahl und belegten Platz aller passenden Einzeldateien ab der gewählten Größe. Je Art siehst du bis zu 300 Treffer, die größten zuerst. Die Zuordnung erfolgt über die Dateiendung. Inhalte von Programmen und Mediatheken zählen als Paket.

> Wichtig: In einem synchronisierten Nextcloud-Ordner kann das Löschen einer Datei auch die Kopie auf dem Server entfernen. Ob dort eine vollständige Kopie liegt, zeigt der lokale Suchlauf nicht.

### Ordner, größte Dateien und Programme

- **Ordner:** Ein Baum, nach Größe sortiert. Ein Klick auf das Dreieck klappt einen Ordner auf und zeigt seine größten Unterordner und Dateien. Versteckte Ordner sind mit **versteckt** gekennzeichnet. Programme und Mediatheken zählen als ein Eintrag, so wie sie im Finder erscheinen.
- **Größte Dateien:** Bis zu 300 der größten Dateien und Pakete ab der eingestellten Größe, mit Pfad, Größe, Änderungsdatum und Art.

- **Programme:** Bis zu 300 der größten Programmpakete ab der eingestellten Größe.

Mit **Im Finder** an jedem Eintrag schaust du hinein, bevor du etwas löschst.

### Die Einordnung in der Ordneransicht

**Unproblematisch** zeigt beim Suchlauf der Systemfestplatte den Umfang der geprüften, wiederherstellbaren Zwischenspeicher. Über **Sicher aufräumen** kannst du die einzelnen Funde prüfen.

**Mit Bedacht** kennzeichnet Dateien und Ordner, deren Inhalt du selbst beurteilst. Das gilt auch für Ordner mit Namen wie „Cache“. **Nicht löschen** kennzeichnet geschützte Orte wie die Library mit deinen Programmdaten, Programme und Fotomediatheken. Auch versteckte Ordner direkt im Benutzerordner und typische Cloud-Ordner wie Nextcloud und HiDrive stehen unter diesem Schutz. Bei anders benannten Sync-Ordnern prüfe selbst, ob sich eine Änderung auf die Cloud auswirkt.

### Sicher aufräumen

Die Suche erkennt die Netzwerk-Zwischenspeicher einzelner Programme anhand ihrer Datenbankstruktur. Bei Chrome, Edge, Brave und Chromium prüft sie außerdem die Grafik-Zwischenspeicher in den Standardprofilen. Der Browser baut diese Grafikdaten bei Bedarf neu auf. Netzwerkdaten müssen gegebenenfalls erneut geladen werden.

1. Beende die Programme, die du bereinigen möchtest.
2. Klicke auf **Sicher aufräumen**.
3. Prüfe zu jedem Fund Programm, Pfad, Größe und Erklärung.
4. Setze einen Haken bei den gewünschten Einträgen.
5. Klicke auf **Auswahl in den Papierkorb legen**.
6. Bestätige die angezeigten Pfade.

### Eine App deinstallieren

Du kannst ein Programm aus „Programme“ oder deinem persönlichen Programme-Ordner entfernen. Bei eindeutig zugeordneten Daten entscheidest du einzeln, was ebenfalls in den Papierkorb soll. Gemeinsame Herstellerordner, Erweiterungen und Hintergrunddienste können zurückbleiben. Für solche Programme ist der Deinstallierer des Herstellers vorgesehen.

1. Beende das Programm.
2. Klicke auf **App deinstallieren**.
3. Gib den Namen unter **Programme suchen** ein.
4. Klicke auf die Kachel des gewünschten Programms.
5. Prüfe die zusätzlichen Einträge. Einstellungen, private App-Ordner und Programmdaten können Konten, Dokumente oder Projekte enthalten.
6. Hake nur die Daten an, die du zusammen mit dem Programm entfernen möchtest.
7. Klicke auf **Auswahl in den Papierkorb legen**.
8. Klicke nach Prüfung der Pfade auf **In den Papierkorb legen**.

> Hinweis: Findet die App einen passenden Deinstallierer, zeigt sie seinen Ort an. Öffne ihn im Finder. Programme von Apple, Dateien_Aktionen und mehrfach gefundene Programme mit derselben Kennung stehen nicht zur Auswahl.

### Installationsdateien, die nicht mehr gebraucht werden

Eine DMG- oder PKG-Datei brauchst du nur zum Installieren. Ist das Programm erst einmal installiert, liegt die Datei oft jahrelang in „Downloads“ und belegt mehrere hundert Megabyte.

1. Klicke in der Karte **Installationsdateien, deren Programm schon installiert ist** auf **Jetzt suchen**.
2. Das Programm durchsucht „Downloads“ und den Schreibtisch und vergleicht jede gefundene Datei mit deinen installierten Programmen.
3. Gefunden wird nur, was eindeutig zu einem installierten Programm gehört. Zu jedem Fund steht, welches Programm es ist und welche Version installiert ist.
4. Hake an, was weg soll, und gib es unten wie gewohnt frei.

> Hinweis: Enthält die Datei eine **neuere** Version als das installierte Programm, steht „Bitte prüfen“ daneben – vielleicht hast du das Update noch nicht eingespielt.

Installationsdateien von Programmen, die du gar nicht installiert hast, bleiben unangetastet; am Fuß der Liste steht, wie viele das waren. Das Programm selbst wird nie angerührt, nur die Installationsdatei.

### Platz frei machen

1. Setze bei den Einträgen, die weg sollen, einen Haken. Unten erscheint eine Leiste mit der Größe deiner Auswahl.
2. Klicke auf **Vorschau anzeigen**.
3. Prüfe die angezeigten Pfade und Größen.
4. Klicke auf **In den Papierkorb legen**.

### Papierkorb leeren

Die Kachel **Papierkorb leeren** öffnet die Bestätigung für den gesamten Mac-Papierkorb. Nach erfolgreichem Leeren wird auch die Auswahl in der schwarzen Leiste aufgehoben. Dateien, die du nur angehakt hast, bleiben an ihrem Ort. Der Ring oben zeigt den belegten Anteil des Laufwerks.

1. Klicke auf **Papierkorb leeren**.
2. Klicke auf **Endgültig leeren**, wenn du den gesamten Inhalt entfernen möchtest.

> Achtung: Das betrifft auch Dateien anderer Programme und eingebundener Laufwerke. Nach dem Leeren kannst du diese Dateien nicht zurückholen.

### Alles zurückholen

1. Öffne **Protokoll & Rückgängig**.
2. Suche den Eintrag zur Bereinigung oder Deinstallation.
3. Klicke auf **Rückgängig machen**.

Zum Zurückholen muss der Eintrag noch im Papierkorb und sein ursprünglicher Platz frei sein.

### Was der Reiter nicht tut

- Der Autopilot löscht nie von selbst etwas.
- Doppelte Dateien sucht der Reiter **Duplikate-Manager**; dort findest du auch ähnliche Fotos.

## 13. Fotos (Mediathek)

Apple Fotos auf dem Mac zeigt zwar alle deine iPhone- und iCloud-Fotos an, macht aber viele alltägliche Aufräum-Aufgaben sehr mühsam: nach Dateigröße oder niedriger Auflösung filtern, alle Bilder ohne Album finden, in einem bestimmten Umkreis um einen Urlaubsort suchen, falsche GPS-Orte korrigieren oder Originale geordnet auf eine externe Festplatte kopieren. Genau dafür gibt es oben in der Leiste den eigenen Bereich **Fotos**.

> Voraussetzung: Beim ersten Einlesen fragt macOS einmalig nach der Freigabe für deine Fotos-Mediathek. Bestätige diese Abfrage mit **Erlauben**. Hast du zuvor abgelehnt, öffne **Systemeinstellungen -> Datenschutz & Sicherheit -> Fotos** und aktiviere dort Dateien_Aktionen.

> Hinweis zu iCloud-Fotos („Mac-Speicher optimieren“): Wenn deine Originale in der iCloud liegen, um Speicherplatz auf dem Mac zu sparen, bleibt das auch so. Beim Einlesen, Filtern, Anzeigen der Galerie, bei der Duplikat-Suche und beim Ändern von Alben, Favoriten oder Orten lädt das Programm **keine Originale** auf deinen Mac herunter. Nur beim gezielten Kopieren auf ein externes Laufwerk oder in einen Ordner lädt es die ausgewählten Originale direkt ins Ziel.

### Schritt 1: Mediathek einlesen

1. Klicke ganz oben in der Bereichs-Leiste auf **Fotos**.
2. Klicke oben rechts auf **Mediathek einlesen**.
3. Warte kurz, bis alle Fotos, Videos und Alben erfasst sind. Das Programm merkt sich diesen Stand lokal, sodass danach jedes Filtern und Suchen in Sekundenbruchteilen reagiert.

Nach größeren Änderungen direkt in der Apple Fotos-App kannst du jederzeit erneut auf **Mediathek einlesen** klicken, um den Stand aufzufrischen.

### Die Bildkarten verstehen (was du auf einen Blick siehst)

Jedes Bild in der Galerie zeigt dir alle wichtigen Angaben direkt auf seiner Karte:

- **Kästchen oben links:** Ein Klick auf die Karte markiert das Bild für Massenaktionen (Löschen, Album, Ort, Kopieren). Tipp: Halte die **Umschalttaste (Shift)** gedrückt und klicke auf ein zweites Bild, um alle Bilder dazwischen auf einen Schlag mit zu markieren.
- **Herz oben rechts:** Ein direkter Klick schaltet den Favoriten sofort in Apple Fotos um – ohne das Bild vorher auszuwählen.
- **Lupe oben rechts:** Öffnet das Bild groß und zeigt Aufnahmedatum, Größe, Pixel-Auflösung, Alben und GPS-Koordinaten. Dort kannst du es ebenfalls als Favorit markieren, löschen oder Apple Fotos öffnen.
- **Angaben unter dem Bild:** Dateiname, Aufnahmedatum, Dateigröße, Pixel-Auflösung (z. B. `4032×3024 px`) sowie ein farbiges Schild für den Album-Status (blauer Albumname, wenn es bereits einsortiert ist, oder gelbes Schild **Kein Album**, wenn es noch unsortiert ist).
- **Auswahl schnell aufheben:** Klicke oben in der Aktionsleiste auf **Alle demarkieren** oder drücke einfach die **Esc-Taste** auf deiner Tastatur.

### Alle Filtermöglichkeiten im Überblick

Oben über der Galerie stehen zuerst sechs **Schnellfilter-Karten** für die häufigsten Fragen: **Alle Medien**, **Screenshots**, **Videos** (größte zuerst), **Ohne Album**, **Favoriten** und **Speicherfresser** (`> 20 MB`).

Darunter kannst du alle Filter fein kombinieren:

- **Medienart und Album:** Wähle zum Beispiel **Nur Fotos**, **Nur Videos**, **Screenshots**, **Live Photos** oder ein bestimmtes Album (oder **In keinem Album**). Wenn du **Medienart** oder **Album** umstellst, werden vorherige Filter automatisch zurückgesetzt, damit du immer alle passenden Bilder der neuen Auswahl siehst.
- **Zeitraum und Alter:** Filtere nach exaktem Start- und Enddatum (**Von – Bis**), nach **Älter als** (z. B. 30 Tage oder 1 Jahr) oder gezielt nach **Ohne Aufnahmedatum**.
- **Ort und Umkreis:** Tippe eine Stadt, Insel oder Region ein (z. B. `Gardasee`), wähle den Radius (5 bis 250 km) und klicke auf das Ortssymbol. Darunter findest du außerdem klickbare Schaltflächen für deine häufigsten Aufnahmeorte. Über **GPS-Status** findest du auch alle Bilder ohne Ortsangabe.
- **Größe MB (≥ / ≤):** Mit **≥ Min** findest du große Speicherfresser (z. B. `50` für Videos ab 50 MB). Mit **≤ Max** findest du sehr kleine Dateien (z. B. `0,5` für Bilder bis 500 KB).
- **Auflösung (Qualität):** Findet gezielt Bilder mit geringer Pixelzahl (`< 0,5 MP`, `< 1 MP`, `< 2 MP`, `< 5 MP`). Das ist die sicherste Methode, um winzige Vorschaubilder, alte Handyfotos oder stark verkleinerte Web-Bilder zu erkennen – auch bei reinen iCloud-Fotos.

### Praxisbeispiel 1: Alte Screenshots aufräumen

1. Klicke im Bereich **Fotos** auf die Schnellfilter-Karte **Screenshots**.
2. Wähle bei **Älter als** zum Beispiel **3 Monate** oder **1 Jahr**.
3. Überfliege die Treffer. Klicke auf **Seite wählen** (oder **Alle Treffer wählen**) und nimm per Klick einzelne Screenshots heraus, die du noch behalten willst.
4. Klicke auf **Löschen** und bestätige. macOS fragt noch einmal nach und verschiebt die Screenshots in **Zuletzt gelöscht** (30 Tage wiederherstellbar; über iCloud verschwinden sie automatisch auch vom iPhone).

### Praxisbeispiel 2: Alle Urlaubsfotos von einem Ort in ein neues Album legen

1. Tippe bei **Nach Ort & Umkreis suchen** dein Reiseziel ein (z. B. `Mallorca`), stelle den Umkreis auf **50 km** und klicke auf das Ortssymbol.
2. Grenze bei Bedarf über **Zeitraum (Von – Bis)** auf deine Reisewoche ein.
3. Klicke auf **Alle Treffer wählen** und dann auf **In Album**.
4. Gib unter **Neues Album anlegen** einen Namen wie `Mallorca 2026` ein (oder wähle ein bestehendes Album) und klicke auf **Zu Album hinzufügen**.

> Hinweis: Wenn du ein **bestehendes Album** auswählst, prüft das Programm sofort, welche der markierten Fotos bereits darin liegen, und fügt nur die neuen hinzu.

### Praxisbeispiel 3: Falschen GPS-Ort korrigieren

Manchmal speichern Handys in Gebäuden, Schluchten oder Flugzeugen ohne GPS-Empfang den letzten alten Standort – dann tauchen Fotos aus Arizona plötzlich bei San Francisco auf.

1. Markiere die betroffenen Fotos per Klick.
2. Klicke in der Aktionsleiste auf **Ort ändern**.
3. Gib den richtigen Ort ein (z. B. `Antelope Canyon, Page, Arizona`) und klicke auf **Prüfen**, um den gefundenen Ort samt GPS-Koordinaten kurz zu kontrollieren.
4. Klicke auf **Ort speichern**. Die neuen Koordinaten werden direkt in Apple Fotos geschrieben und über iCloud synchronisiert. Über **Ort entfernen** kannst du falsche Ortsangaben auch komplett löschen.

### Praxisbeispiel 4: Fotos und Videos auf eine externe Festplatte kopieren

Mit **Kopieren / Verschieben** kannst du ein ganzes Album oder einzelne Aufnahmen sichern. Beim Kopieren bleiben die Medien in Apple Fotos erhalten.

1. Schließe die Festplatte an.
2. Wähle unter **Album** das gewünschte Album.
3. Hebe eine frühere Auswahl bei Bedarf mit **Alle demarkieren** auf.
4. Klicke auf **Alle Treffer wählen**.
5. Klicke auf **Kopieren / Verschieben**.
6. Wähle das Laufwerk oder über **Durchsuchen…** einen Zielordner.
7. Wähle die **Ordnerstruktur am Ziel**.
8. Wähle unter **Dateiformat** die gewünschte Fassung.
   - **Original unverändert (inkl. Live Photos)** kopiert die ursprünglichen Dateien. Bei einem Live Photo erhältst du das Bild und das zugehörige Video. Änderungen aus Apple Fotos wie ein Bildzuschnitt sind im Original nicht enthalten.
   - **Kompatibles JPEG (Bilder als .jpg)** wandelt Bilder in JPEG um. Bei Live Photos erhältst du dabei nur das Standbild. Eigenständige Videos bleiben im Originalformat.
9. Klicke auf **Kopieren und prüfen**.

Das Programm schätzt den Platzbedarf und prüft den freien Speicher vor dem Kopieren. Originale aus iCloud brauchen eine Internetverbindung. Während des Kopierens siehst du die Datei, die Datenmenge und nach Möglichkeit die geschätzte Restzeit. Das Programm liest jede neue Kopie zur Kontrolle erneut und vergleicht ihre Prüfsumme mit den empfangenen Daten. Ein Medium kann mehrere Dateien enthalten.

**Identische Dateien nach Prüfung überspringen** spart doppelte Kopien bei gleichem Namen und Inhalt. Für die Prüfung wird vorübergehend Platz für die neue Datei benötigt. Bei unterschiedlichem Inhalt oder ausgeschalteter Option bekommt die neue Datei eine Nummer. Vorhandene Dateien bleiben erhalten.

### Originale erst nach der Prüfung aus Apple Fotos entfernen

Mit **Verschieben vorbereiten** legst du eigene, geschützte Originalkopien an. Diese lassen sich über den Verlauf nicht entfernen. Der Export enthält keine Alben und keinen Bearbeitungsverlauf.

1. Folge der Anleitung zum Kopieren bis zur Wahl der Ordnerstruktur.
2. Aktiviere **Verschieben vorbereiten**. Das Dateiformat wechselt automatisch zum Original.
3. Klicke auf **Kopieren und prüfen**.
4. Warte auf **Geprüft – Originale noch in Apple Fotos**.
5. Kontrolliere die Dateien auf dem Laufwerk.
6. Klicke nur dann auf **Originale in Apple Fotos löschen…**, wenn du die geprüften Medien aus der Mediathek entfernen möchtest.
7. Prüfe Anzahl und Ziel im Bestätigungsfenster.
8. Bestätige das Löschen, wenn beides stimmt.

> Achtung: Bei iCloud-Fotos betrifft das Löschen auch deine anderen synchronisierten Geräte. Nach deiner Bestätigung werden die Dateien erneut geprüft. Lass das Laufwerk angeschlossen. Apple Fotos kann nochmals nachfragen. Gelöschte Aufnahmen findest du in **Zuletzt gelöscht**. Ohne deine Bestätigung bleiben sie in der Mediathek.

### Unterbrochenen Export fortsetzen

1. Stelle die Verbindung zum Laufwerk und gegebenenfalls zu iCloud wieder her.
2. Öffne **Fotos**.
3. Klicke auf **Fortsetzen / Fehler erneut versuchen**.

Bereits geprüfte Dateien werden erneut kontrolliert. Fehlende, beschädigte und unvollständige Dateien werden neu kopiert. Ein abgebrochener Download beginnt für die betreffende Datei von vorn. Du kannst den letzten offenen Auftrag auch nach einem Neustart fortsetzen. Ein neuer Auftrag ersetzt diese Möglichkeit.

### Praxisbeispiel 5: Doppelte Fotos in der Mediathek finden und aufräumen

1. Klicke im Bereich **Fotos** oben rechts auf **Duplikate finden**.
2. Wähle die Genauigkeit:
   - **Exakte Duplikate & komprimierte Kopien (empfohlen):** Findet identische Bilder sowie Kopien in anderem Format oder geringerer Qualität (z. B. Original-HEIC und WhatsApp-JPEG).
   - **Auch sehr ähnliche Fotos & Serienbilder:** Findet zusätzlich kurz hintereinander aufgenommene Serienfotos mit fast gleichem Motiv.
3. Klicke auf **Duplikate suchen**. Beim ersten Mal berechnet das Programm visuelle Fingerabdrücke aller Fotos und speichert sie lokal ab – jeder spätere Suchlauf dauert dann nur wenige Sekunden.
4. In jeder gefundenen Gruppe markiert das Programm das beste Bild (Favorit, höchste Auflösung, größte Datei, bereits in einem Album) grün als **Original** und die übrigen Kopien als **Duplikat**.
5. Prüfe die Gruppen, klicke auf **Alle Duplikat-Vorschläge markieren** (oder wähle einzelne Bilder per Klick aus) und klicke auf **Markierte sicher löschen**. Alle gelöschten Kopien landen sicher für 30 Tage in **Zuletzt gelöscht**.

## 14. Protokoll & Rückgängig

Jede Aktion, die Dateien umbenennt, verschiebt oder kopiert, wird automatisch im Bereich **Verlauf** festgehalten: Anwenden aus der KI-Vorschau, Autopilot, Projekt abschließen, Steuer-Belege kopieren und Wiederherstellen aus einer Sicherung.

### Eine Aktion Schritt für Schritt zurücknehmen

1. Klicke ganz oben in der Bereichs-Leiste auf **Verlauf**.
2. Suche den gewünschten Eintrag – jeder Eintrag zeigt Datum, Uhrzeit, eine Beschreibung und die Anzahl der betroffenen Dateien.
3. Klicke auf **Rückgängig machen** und bestätige die Nachfrage.

Verschobene oder umbenannte Dateien landen sofort wieder an ihrem alten Platz mit ihrem alten Namen. Erstellte Kopien werden sauber wieder entfernt.

### Was sich nicht über den Verlauf zurücknehmen lässt

- **Verschieben vorbereiten** schützt die Kopien auf dem Laufwerk vor dem Rückgängigmachen. Bei einem normalen Fotoexport werden nur neu angelegte, unveränderte Kopien in den Papierkorb gelegt.
- **Papierkorb:** Gelöschte Dateien holst du direkt im Finder aus dem Papierkorb zurück (Rechtsklick -> **Zurücklegen**).
- **Apple Fotos „Zuletzt gelöscht“:** Gelöschte Fotos aus dem Bereich **Fotos** holst du innerhalb von 30 Tagen in der Apple Fotos-App unter **Zuletzt gelöscht** zurück.
- **Gesetzte Finder-Tags** bleiben an der Datei bestehen.
- **Dateien, die du danach selbst verschoben hast:** Das Programm findet sie am gespeicherten Ort nicht mehr und überspringt sie sicher.

## 15. Einstellungen

### KI-Provider

| Auswahl | Bedeutung |
| --- | --- |
| KI über NotionaryAtlas | Empfohlen. Läuft über dein Konto und dessen KI-Credits. |
| Eigener Google-Gemini-Schlüssel | Du nutzt einen eigenen Schlüssel von Google. |
| Lokaler KI-Server | Eine KI auf deinem Mac, etwa LM Studio oder Ollama. Nichts verlässt den Mac. |
| Offline-Heuristik | Ohne KI, mit festen Regeln. Schnell, aber grob. |

### Grenzen bei NotionaryAtlas

- Höchstens 4 MB je Anfrage.
- Höchstens 120 Anfragen pro Stunde je Zugangscode.
- Jede Analyse einer Datei und der Einrichtungsassistent verbrauchen Credits. Vorschläge aus dem Cache sind kostenlos.

### Ordnungssystem

Basisordner, Grundstruktur, Einrichtungsassistent und Sortiermodus. Siehe Kapitel 7.

### Namensstil

„Schema“ mit Unterstrichen und ohne Umlaute oder „Lesbar“ mit Leerzeichen und Umlauten. Siehe Kapitel 6.

### Scan-Verhalten

„Ohne Unterordner“ entspricht dem Haken in der Ordnerauswahl.

### Software-Aktualisierung

Zeigt die installierte Version und sucht auf Wunsch nach einer neueren. Siehe Kapitel 17.

## 16. Datenschutz und Sicherheit

### Was den Mac verlässt

| Vorgang | Was übertragen wird | Wohin |
| --- | --- | --- |
| KI-Analyse einer Datei | Dateiname, Anfang des erkannten Textes, Angaben wie Datum und Ort, bei Bildern eine verkleinerte Ansicht | Der eingestellte KI-Anbieter |
| Einrichtungsassistent | Deine fünf Antworten | Der eingestellte KI-Anbieter |
| Sicherung „Nextcloud direkt“ | Die gesicherten Dateien | Deine Nextcloud |
| Update-Suche und Direkt-Update | Eine Abfrage der neuesten Version; beim Direkt-Update der Download des neuen Programms | GitHub |

Mit „Lokaler KI-Server“ oder „Offline-Heuristik“ verlässt bei der Analyse nichts den Mac. Die Texterkennung läuft immer auf dem Mac.

### Wo deine Daten liegen

Einstellungen, Zugangscode, Verlauf und Sicherungsaufträge liegen in deinem Benutzerordner unter `~/Library/Application Support/Dateien_Aktionen/`, nicht im Programm. Deshalb überstehen sie jedes Update. Zugangscode, Schlüssel und App-Passwort stehen dort in einer Datei, die nur du lesen kannst.

### Was das Programm nie tut

- Dateien ohne Bestätigung umbenennen oder verschieben, außer im eingeschalteten Autopiloten.
- Vorhandene Dateien überschreiben.
- Der Autopilot leert den Papierkorb nicht. Du kannst ihn im Reiter **Speicherplatz** selbst leeren.

## 17. Updates

Das Programm prüft beim Start, ob eine neuere Version vorliegt. Gibt es eine, erscheint oben „Update verfügbar!“.

### Direkt im Programm aktualisieren

So bringst du das Programm mit wenigen Klicks auf den neuesten Stand, ohne etwas herunterzuladen und zu ziehen.

1. Auf „Update verfügbar!“ klicken. Es erscheinen die Neuerungen.
2. „Jetzt direkt updaten“ klicken.
3. Warten, bis „ist installiert. Das Programm startet jetzt neu …“ erscheint. Das kann eine Minute dauern.
4. Das Programm schließt sich und öffnet sich kurz darauf in der neuen Version.

> Hinweis: Das Programm lädt die neue Version von GitHub über eine geprüfte, sichere Verbindung und ersetzt sich dann selbst. Geht dabei etwas schief, bleibt die bisherige Version unverändert.

Der Knopf „Jetzt direkt updaten“ erscheint nur, wenn das Programm aus dem Ordner „Programme“ (oder einem anderen Ordner, in dem du schreiben darfst) gestartet wurde. Sonst bleibt nur der Download.

### Mit der DMG-Datei aktualisieren

1. Auf „Update verfügbar!“ klicken.
2. „Update herunterladen (.dmg)“ oder „Stattdessen herunterladen“ klicken.
3. Die heruntergeladene Datei öffnen und das Programm in „Programme“ ziehen, „Ersetzen“ wählen.
4. Das Programm neu starten.

In den Einstellungen kannst du mit „Auf GitHub nach Updates suchen“ jederzeit selbst nachsehen.

## 18. Problemlösungen

### Der Katalog oder die Vorschau findet keine Dateien

Meist ist „Ohne Unterordner“ angehakt, und die Dateien liegen in Unterordnern. Das passiert zum Beispiel bei „Downloads“, wenn dort schon früher einsortiert wurde: Auf der obersten Ebene liegt dann nichts mehr.

Das Programm zeigt in diesem Fall einen gelben Hinweis mit der Zahl der nicht durchsuchten Unterordner.

1. Im Hinweis auf „Mit Unterordnern einlesen“ klicken, oder den Haken „Ohne Unterordner“ oben entfernen.
2. Erneut „1. Katalogisieren“ klicken.

Der Haken wird gemerkt und gilt auch beim nächsten Start. Versteckte Dateien und Systemdateien wie `.DS_Store` zählen nie mit. Programme (`.app`) erscheinen im Katalog, in der KI-Vorschau aber nicht – sie werden nie umbenannt.

### Eine App lässt sich nicht entfernen

Lies den Grund unter den drei Kacheln. Bei einer laufenden App beende sie und starte die Suche erneut. Verweigert macOS den Zugriff, kannst du den betroffenen Eintrag über **Im Finder anzeigen** prüfen. Bei einem verwalteten Firmen-Mac kann dir deine IT-Verwaltung helfen.

### Die Systemreinigung findet nichts

Ist ein Ordner gesperrt, prüft die Suche die übrigen Speicherorte weiter. Unter **Nicht vollständig prüfbare Speicherorte** kannst du die ausgelassenen Pfade ansehen. Unter **Ausgelassene laufende Programme** siehst du bei Bedarf, welche Programme bei dieser Suche übersprungen wurden. Für eine erneute Prüfung kannst du diese Programme beenden und **Sicher aufräumen** erneut anklicken. Unbekannte Cache-Formate, Verknüpfungen und Datenbanken mit Begleitdateien werden ausgelassen. Der allgemeine Ordnerscan zeigt dir weitere Speicherbelegung.

### Der Speicherplatz zeigt weniger an, als die Festplatte belegt

Das schreibgeschützte macOS-System, lokale Schnappschüsse und ausgelassene Bereiche lassen sich keinem gemessenen Ordner zuordnen.

Unter **Leserechte** siehst du, welche Ordner die laufende App bei der Prüfung öffnen konnte. Auch mit erteiltem Festplattenvollzugriff kann macOS einzelne Ordner sperren. Unter dem Suchergebnis steht eine kurze Zusammenfassung mit der Anzahl je Grund. Fehlende Leserechte, andere Laufwerke und bewusst ausgelassene Orte wie der Papierkorb werden getrennt gezählt.

1. Klicke im Reiter **Speicherplatz** auf **Aktualisieren**.
2. Klappe **Leserechte** auf.
3. Prüfe die angezeigten Pfade. Falls du die Freigabe geändert hast, beende die App vollständig und öffne sie erneut.

Übersprungen werden außerdem Ordner, die auf einem anderen Laufwerk liegen – etwa eine eingebundene externe Platte. Sie zählen nicht mit; durchsuche sie bei Bedarf einzeln.

### Die KI liefert keine Vorschläge

- **Zugangscode fehlt oder ist ungültig:** In den Einstellungen „Verbindung testen“. Bei einem Fehler im Marketplace einen neuen Code erstellen.
- **Keine Credits mehr:** Im NotionaryAtlas-Konto nachsehen.
- **Zu viele Anfragen:** Nach 120 Anfragen in einer Stunde ist Pause. Später weitermachen oder weniger Dateien auf einmal wählen.
- **Keine Internetverbindung:** Die Zeilen sind dann als einfache Erkennung gekennzeichnet.

### „Zugriff verweigert“

In den Systemeinstellungen unter „Datenschutz & Sicherheit“ → „Dateien und Ordner“ den Zugriff erlauben. Für Netzlaufwerke und externe Platten gilt das ebenso.

### Der Text eines Scans wird nicht erkannt

Oben zeigt ein Feld, ob die Texterkennung bereit ist. Sehr schlechte Scans oder Handschrift erkennt sie nur teilweise. Im Katalog zeigt ein Klick auf die Datei, welcher Text gelesen wurde.

### Dateien in iCloud

Liegt eine Datei nur in iCloud und nicht auf dem Mac, lädt das Programm sie bei Bedarf. Das kann dauern und braucht eine Internetverbindung.

### Der Autopilot sortiert nichts

- Ist er gestartet? Der Reiter zeigt „Aktiv“.
- Stehen die richtigen Ordner in der Liste, und wurde gespeichert?
- Liegen die Dateien direkt im Ordner und nicht in einem Unterordner?
- Im Modus „Ablage“: Vielleicht passt keine Kategorie. Der Reiter zeigt dann, wie viele Dateien warten.
- Steht im Reiter ein „Letzter Fehler“? Der Text nennt die Ursache.

### Die Sicherung läuft nicht

- **„Ziel nicht erreichbar“:** Platte anschließen oder Freigabe verbinden. Der Auftrag holt den Lauf nach.
- **Geplante Läufe bleiben aus:** Ist das Programm geöffnet oder der Hintergrunddienst aktiv?
- **„Im Ziel gibt es schon einen Ordner …“:** Im Ziel liegt ein gleichnamiger Ordner, der nicht von dieser Sicherung stammt. Gib dem Auftrag einen anderen Namen oder wähle ein anderes Ziel.
- **„Zu wenig Platz“:** Im Ziel Platz schaffen oder die Aufbewahrung verkürzen.
- **Nextcloud lehnt die Anmeldung ab:** Benutzername und App-Passwort prüfen, bei Bedarf ein neues App-Passwort erstellen.

### Das Direkt-Update meldet einen Fehler

- **„Keine Schreibrechte …“:** Das Programm darf seinen eigenen Ordner nicht ändern. Das Update mit „Stattdessen herunterladen“ über die DMG-Datei installieren.
- **„Die sichere Verbindung zu GitHub konnte nicht geprüft werden“ oder „GitHub ist nicht erreichbar“:** Internetverbindung prüfen und es noch einmal versuchen, sonst die DMG-Datei verwenden.

In allen Fällen bleibt die bisherige Version unverändert und funktioniert weiter.

### Nach einem Update läuft noch die alte Version

Das Programm vollständig beenden und neu starten.

### Probleme im Bereich „Fotos (Mediathek)“

- **Kein Zugriff auf Apple Fotos:** Öffne **Systemeinstellungen -> Datenschutz & Sicherheit -> Fotos**, aktiviere den Schalter für Dateien_Aktionen und starte das Programm bei Bedarf einmal neu.
- **Ein Foto taucht am falschen Ort auf:** Manche Handys speichern bei fehlendem GPS-Empfang (z. B. in Schluchten oder Gebäuden) einen veralteten Standort. Klicke auf die Lupe des Fotos, prüfe die angezeigte GPS-Koordinate und korrigiere sie direkt über **Ort ändern**.
- **Ein Foto zeigt nur wenige KB, sieht aber scharf aus:** Prüfe die Pixel-Anzeige direkt auf der Bildkarte (z. B. `4032×3024 px`). Einfarbige Screenshots lassen sich extrem klein komprimieren, und bei einzelnen iCloud-Fotos meldet Apple lokal manchmal nur die Größe einer kleinen Begleitdatei. Für wirklich schlechte Bildqualität nutze den Filter **Auflösung (Qualität)** mit `< 1 MP`.
- **Export unvollständig** zeigt die betroffenen Dateien und den Fehler an. Prüfe, ob das Laufwerk angeschlossen und beschreibbar ist, ob genügend Platz frei ist und ob du iCloud erreichst. Mit **Fortsetzen / Fehler erneut versuchen** kannst du den letzten offenen Auftrag wieder aufnehmen.
- **Originale in Apple Fotos löschen…** erscheint nur nach einem vollständig geprüften Auftrag mit **Verschieben vorbereiten**. Fehlt eine Datei oder wurde eine Kopie verändert, stoppt die Prüfung. Prüfe die Meldung vor einem neuen Versuch.

## 19. Begriffe

| Begriff | Erklärung |
| --- | --- |
| Ablage | Der Ordner „03 Ablage“ mit den dauerhaften Kategorien |
| App-Passwort | Ein eigenes Passwort nur für ein Programm, in der Nextcloud erstellt und einzeln widerrufbar |
| Belegter Platz | Was eine Datei auf der Festplatte wirklich belegt – und beim Löschen frei wird |
| Bild-Fingerabdruck | Kurzer visueller Vergleichswert eines Fotos, mit dem doppelte und komprimierte Kopien blitzschnell erkannt werden |
| Cache | Zwischenspeicher. Programme merken sich beispielsweise geladene Inhalte oder Grafikdaten. Der KI-Cache speichert frühere Analyseergebnisse und spart Credits. |
| Credits | Guthaben im NotionaryAtlas-Konto für KI-Anfragen |
| Datenvolume | Der Teil der Systemfestplatte, auf dem Programme, Benutzerdaten und veränderliche Systemdaten liegen |
| Duplikat | Datei oder Foto mit identischem oder nahezu gleichem Inhalt |
| Eingang | Der Ordner „01 Eingang“ für alles Neue |
| Finder-Tag | Schlagwort an einer Datei, im Finder sichtbar und durchsuchbar |
| GPS-Koordinaten | Längen- und Breitengrad, an dem ein Foto aufgenommen wurde |
| Hintergrunddienst | Läuft ab der Anmeldung am Mac ohne geöffnetes Fenster |
| iCloud-Fotos | Apples Cloud-Speicher, der Fotos automatisch zwischen iPhone, iPad und Mac abgleicht |
| Live Photo | Eine Aufnahme mit Standbild und kurzem Video |
| Original | Die ursprüngliche Aufnahme ohne spätere Bearbeitungen in Apple Fotos |
| Prüfsumme | Ein aus den Dateidaten berechneter Wert, mit dem sich Übertragungsfehler erkennen lassen |
| Megapixel (MP) | Maß für die Bildauflösung (1 MP entspricht rund einer Million Bildpunkte; normale iPhone-Fotos haben 12 bis 48 MP, kleine Thumbnails unter 0,5 MP) |
| NAS | Netzwerkspeicher, ein Laufwerk im eigenen Netz |
| Spiegel | Sicherungsart, die die Dateien einzeln in gleicher Struktur ablegt |
| Texterkennung | Liest Text aus Scans und Fotos, auch OCR genannt |
| Versteckter Ordner | Ordner, dessen Name mit einem Punkt beginnt; der Finder zeigt ihn normalerweise nicht |
| Vorschau | Zeigt geplante Änderungen, bevor etwas passiert |
| Zugangscode | Code aus dem NotionaryAtlas-Marketplace, der die KI freischaltet |
| Zuletzt gelöscht | Sicherheitsordner in Apple Fotos, in dem gelöschte Fotos und Videos 30 Tage lang wiederherstellbar bleiben |
| Zwischenspeicher | Daten, die ein Programm jederzeit neu anlegen kann; Löschen kostet höchstens Zeit |

## 20. Für Fortgeschrittene: die Kommandozeile

Alle Kernfunktionen gibt es auch im Terminal. Die Befehle führst du im Programmordner aus.

| Befehl | Wirkung |
| --- | --- |
| `python3 main.py catalog <Ordner>` | Ordner einlesen, Typen und Duplikate anzeigen |
| `python3 main.py preview <Ordner>` | Vorschläge anzeigen, ohne etwas zu ändern |
| `python3 main.py run <Ordner>` | Umbenennen und sortieren nach Bestätigung |
| `python3 main.py undo` | Die letzte Aktion zurücknehmen |
| `python3 main.py watch <Ordner>` | Autopilot im Terminal starten |
| `python3 main.py dienst` | Hintergrunddienst: Autopilot, sofern eingeschaltet, und geplante Sicherungen |
| `python3 main.py ocr-test <Datei>` | Texterkennung an einer Datei prüfen |
| `python3 main.py config` | Aktuelle Einstellungen anzeigen |

Mit `--without-subfolders` lesen `catalog` und `preview` nur die Hauptebene. Mit `--target-dir` und `--copy` sortiert `run` in einen anderen Ordner und kopiert statt zu verschieben.
