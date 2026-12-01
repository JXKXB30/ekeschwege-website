# Website-Relaunch der Evangelischen Kirchengemeinde Eschwege

**Projektstand vom 1. Dezember 2026** · Eine klickbare Designvorschau ist bereitgestellt. Dieses Paket enthält den vollständigen Quellstand der Vorschau für die Weiterentwicklung.

## Links

| Ressource | Link |
| --- | --- |
| Private, bereitgestellte Designvorschau | [Vorschau öffnen](https://eschwege-kirche-entwurf.jxkxb30.chatgpt.site/) |
| Bestehende Website | [ekeschwege.de](https://ekeschwege.de/) |
| Zweite Domain mit denselben Startseiteninhalten | [ev-kirche-in-eschwege.de](https://ev-kirche-in-eschwege.de/) |
| Öffentlicher Veranstaltungskalender | [Veranstaltungen](https://ekeschwege.de/veranstaltungen/) |
| Technischer Ausgangspunkt für die Kalenderanbindung | [The Events Calendar REST API](https://ekeschwege.de/wp-json/tribe/events/v1/) |
| Kirchenseite für die Marktkirche | [Kirchengemeinde](https://ekeschwege.de/kirchen/marktkirche/) · [Tourist-Info](https://www.werratal-tourismus.de/de/eschwege-und-mehr/sehenswertes/kirchen-tuerme-und-gaerten/kirchen/marktkirche-st-dionys.php) |
| Publizierte Kontaktdaten | [Pfarrämter](https://ekeschwege.de/pfarrerinnen/) · [Gemeindebüro auf der Startseite](https://ekeschwege.de/) |
| Bestandsinhalte für die Migration | [Chorarbeit](https://ekeschwege.de/musik/kantorei/) · [Evangelisches Forum](https://ekeschwege.de/ev-forum/ueber-uns/) · [Gemeindebriefe](https://ev-kirche-in-eschwege.de/mediathek/gemeindebriefe/) |

Die gehostete Vorschau erfordert das berechtigte ChatGPT-Konto. Die mitgelieferten Dateien starten lokal ohne Konto. Das ZIP enthält Quellcode, erzeugte Seiten und Bilder und lässt sich unabhängig weiterentwickeln.

## Ziel und Gestaltungsrichtung

Die Gemeinde hat vier Kirchenstandorte, eigene Veranstaltungen und mehrere Pfarrämter. Die Website soll einladend wirken und Besuchern ermöglichen, schnell einen Gottesdienst zu finden, den Veranstaltungsort zu prüfen oder die richtige Kontaktstelle zu erreichen.

Jakob hat gestalterisch freie Hand gegeben. Gewünscht ist ein **modernes, eigenständiges Design**, das zur Kirchengemeinde und zur Stadt passt. Die aktuelle Richtung kombiniert große Serifenschrift, klare Navigation, Cremeweiß, Tannengrün und Kupferrot mit echten Fotos. Der Bogen um das Titelbild nimmt die Form eines Kirchenfensters auf. Die Rubrik „Diese Woche in Eschwege“ ist auf dem Handy und auf dem Desktop ein zentraler Einstieg.

## Projekt lokal öffnen

**Voraussetzungen:** Python 3 und ein Browser. Für einen JavaScript-Syntaxcheck kann zusätzlich Node.js verwendet werden.

Diesen Befehl im entpackten Projektordner ausführen und [http://localhost:8000/](http://localhost:8000/) öffnen.

~~~sh
python3 -m http.server 8000 --directory dist
~~~

Die HTML-Seiten nach Änderungen an Daten, Texten, Navigation oder Vorlagen neu erzeugen.

~~~sh
python3 src/build.py
node --check dist/site.js
~~~

`src/build.py` überschreibt die vier HTML-Dateien. CSS, JavaScript und Bilder in `dist/` sind eigenständige Quelldateien. Änderungen am HTML deshalb im Generator vornehmen und `dist/` beim Neuaufbau erhalten.

| Datei oder Pfad | Zuständigkeit |
| --- | --- |
| `src/build.py` | Python-Generator mit Seitenvorlagen, Veranstaltungsdaten, Adressen, internen Links und Bildnachweisen |
| `dist/index.html` | Startseite mit Wochenvorschau, allen vier Kirchenstandorten, Gemeindeleben und Kontakt |
| `dist/termine.html` | Auswahl aus dem Kalender für Dezember 2026 |
| `dist/marktkirche.html` | Beispiel einer Kirchenseite mit Besuchsinfos und ortsbezogenen Terminen |
| `dist/bildnachweise.html` | Fotoquellen und Lizenzangaben |
| `dist/style.css` | Designvariablen, Layouts, Typografie, Responsive Breakpoints und Fokusstile |
| `dist/site.js` | Mobiles Menü, Kalenderfilter, leere Trefferliste und Filterzustand in der URL |
| `dist/img/*.webp` | Vier bereits optimierte, mitgelieferte Fotos |

Basis der Übergabe ist der Quellcommit `fbcbc5f2207784fb37f30edc1c64eb66b5b2f256`. Das Archiv enthält eine portable Kopie ohne Git-Historie, Hosting-Metadaten oder Zugangsdaten.

## Aktueller Funktionsstand

- Die Startseite und die Beispiel-Kirchenseite nutzen dieselbe Terminliste wie der Kalender. Die 14 Veranstaltungen sind ein fester, redaktionell ausgewählter Stand für Dezember 2026. Terminlinks führen zum offiziellen Tageskalender.
- `termine.html?art=Gottesdienst` zeigt nur Gottesdienste. `termine.html?ort=Marktkirche` filtert nach Veranstaltungsort. Beide Filter lassen sich kombinieren und zurücksetzen.
- Marktkirche St. Dionys hat eine eigene Detailseite. Die Karten für Neustädter Kirche, Kreuzkirche und Auferstehungskirche öffnen je eine gefilterte Kalenderansicht.
- Die Kontaktsektion nennt das Gemeindebüro mit Öffnungszeiten in der Rosengasse 1. Die daneben aufgeführte Telefonnummer und E-Mail gehören zum ausdrücklich so beschrifteten Pfarramt 2. Die Marktkirche verlinkt separat zum Pfarramt 1.
- Die Vorschau wurde auf **320, 390, 768 und 1440 Pixeln** auf den drei Hauptseiten auf horizontales Überlaufen geprüft. Das Menü wurde auf 320 und 390 Pixeln geprüft. Die Kalenderfilter, der Fall ohne Treffer, das Zurücksetzen, der Schnellzugriff zu Gottesdiensten und die Wege zur Marktkirche und zum Kontakt wurden im Browser geprüft. Das HTML wurde auf interne Links, Assets und Sprungmarken kontrolliert.
- Die Prüfung des Lighthouse-Ziels, eine umfassende Barrierefreiheitsprüfung, der Live-Datenbetrieb und die redaktionelle Abnahme stehen aus.

## Reihenfolge für die Weiterentwicklung

### 1. Vorschau vervollständigen

- Die drei fehlenden Kirchenseiten nach dem Muster der Marktkirche ergänzen. Für jeden Standort Adresse, Besuchsinformationen, Anfahrt, bestätigte Angaben zur Barrierefreiheit und korrekte Zuständigkeit zusammentragen. Angaben übernehmen, wenn die Gemeinde oder eine andere zuständige Stelle sie bestätigt hat.
- Eigene Einstiege für Taufe, Konfirmation, Trauung, Bestattung und Seelsorge entwerfen. Pro Anliegen den ersten Schritt und die passende Ansprechperson nennen. Die bisherigen Links zu Chorarbeit, Forum und Gemeindebriefen erhalten.
- Gestaltung auf 320 und 390 Pixeln prüfen. Sichtbare Fokusführung, Tastaturbedienung und verständliche Beschriftungen durchgehen.

### 2. Terminquelle und Redaktion anbinden

- Die öffentliche Website verwendet WordPress und The Events Calendar. Als nächsten technischen Schritt die Kalender-API auf einer Testumgebung prüfen. Veranstaltungskategorien, Veranstaltungsorte, wiederkehrende Termine und abgesagte oder verschobene Termine anhand tatsächlicher Daten abgleichen.
- Festlegen, ob die Vorlagen als eigenes WordPress-Theme in die bestehende Installation eingebunden werden. Für den schnellen Relaunch das Redaktionsteam beim bestehenden Kalender beginnen lassen, sofern sich die Daten zuverlässig auslesen lassen.
- Die Terminliste für Startseite, Kalender und Kirchenseiten aus **einer** redaktionellen Quelle speisen. Datum und Uhrzeit in `Europe/Berlin` verarbeiten. Für Veranstaltungen einen stabilen Ortsbezug verwenden, auch wenn Bezeichnungen oder Schreibweisen variieren.
- Mit einem Testtermin zeigen, dass Anlegen, Verschieben und Absagen in allen betroffenen Ansichten ankommen. Bei mehreren Ansichten auch den Fall eines Kirchenstandorts ohne anstehende Termine prüfen.

### 3. Für die offizielle Domain vorbereiten

- Alte Beiträge, Kirchenstandorte, Kalenderlinks und Downloads erfassen. Wichtige Adressen erhalten und geänderte Pfade auf ihre neuen Ziele weiterleiten. Mit dem Verantwortlichen die Hauptdomain klären.
- Öffnungszeiten, Kontaktdaten, Inhalte und Bildverwendung redaktionell abnehmen. Impressum und Datenschutz vor der offiziellen Veröffentlichung durch die zuständige Stelle bestätigen lassen.
- Auf einer separaten Testumgebung migrieren und prüfen. Für Änderungen an der offiziellen Website sind der dafür vorgesehene Zugang und die Freigabe der zuständigen Stelle nötig.

## Abnahmeziele

| Ziel | Prüfschritt |
| --- | --- |
| Nächster Gottesdienst | Ein Klick auf „Gottesdienste finden“ zeigt Datum, Uhrzeit und Ort des nächsten Gottesdienstes. Bei Live-Daten auch den Wechsel nach einem abgelaufenen Termin prüfen. |
| Kontakt | Ein Klick auf „Kontakt“ zeigt das Gemeindebüro. Nummern der zuständigen Pfarrämter sind anklickbar und korrekt beschriftet. |
| Kalender | Terminart und Ort lassen sich einzeln und kombiniert filtern. Leere Listen haben eine verständliche Meldung. Das Zurücksetzen stellt die vollständige Liste wieder her. |
| Mobile Nutzung | Die Hauptansichten passen bei 320, 390, 768 und 1440 Pixeln ohne horizontales Scrollen. Menü und Filter funktionieren per Tastatur. |
| Textkontrast | Normal große Texte erreichen in ihren jeweiligen Zuständen mindestens 4,5 zu 1. |
| Performance | Startseite und Kalender erreichen in jeweils drei mobilen Lighthouse-Läufen einen Median von mindestens 90 Punkten für Performance. |
| Redaktion | Ein einmal gepflegter Testtermin erscheint korrekt auf Startseite, Kalender und der zugehörigen Kirchenseite. Änderungen und Absagen kommen ebenfalls an. |
| Migration | Übernommene interne Links, Bildpfade und vereinbarte Weiterleitungen sind überprüft. |

## Fotos

Die vier eingebauten Fotos stammen aus Wikimedia Commons und wurden für diese Vorschau verkleinert und als WebP gespeichert. In der Website bleiben die Urheber- und Lizenzangaben unter „Bildnachweise“ erreichbar.

| Datei | Urheber und Original |
| --- | --- |
| `marktkirche.webp` | [Tilman2007 – Innenraum Marktkirche](https://commons.wikimedia.org/wiki/File:Marktkirche_Eschwege_20220301_0031.jpg) |
| `neustaedter.webp` | [ErwinMeier – St. Katharina](https://commons.wikimedia.org/wiki/File:Eschwege_St._Katharina_02.jpg) |
| `kreuzkirche.webp` | [GeorgDerReisende – Kreuzkirche](https://commons.wikimedia.org/wiki/File:Kreuzkirche,_3,_Eschwege,_Werra-Mei%C3%9Fner-Kreis.jpg) |
| `auferstehung.webp` | [GeorgDerReisende – Platz der Deutschen Einheit mit Auferstehungskirche](https://commons.wikimedia.org/wiki/File:Platz_der_Deutschen_Einheit,_17,_Eschwege,_Werra-Mei%C3%9Fner-Kreis.jpg) |

Alle vier mitgelieferten Fotos sind unter [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.de) gekennzeichnet.
