# PROJEKTSTAND — Relaunch Evangelische Kirchengemeinde Eschwege

**Stand:** 1. Dezember 2026  
**Status:** ✅ Phase 1 + Phase 2 komplett umgesetzt & verifiziert (alle 9 Abnahmeziele Z1–Z9 inkl. verschärftem Phase-2-QA-Vertrag erfüllt)

---

## Umgesetzte Phasen & Workstreams

| Phase / Workstream | Zuständigkeit | Status | Ergebnis |
|---|---|---|---|
| **Phase 1 · Fundament & MVP** | Koordinator + 3× `gpt-6.2-sol` | ✅ Fertig | Live-Audit `ekeschwege.de`, WP-Sync (74 Termine, 6 Beiträge), alle 10 HTML-Seiten, lokale OFL-Webfonts (`Newsreader`, `Plus Jakarta Sans`), WebP-Optimierung (−66 %, 360,9 KiB), `AGENTS.md`, `docs/CONTRACT.md` |
| **Phase 2 · WS 1 (CSS/JS Polish)** | GPT-6.2 (`gpt-6.2-sol`) | ✅ Fertig | Sticky-Header mit Scroll-Schatten, mobiles Menü (inkl. Außenklick-Schließen), kompakterer Mobile-Hero, `#back-to-top`, Monatsgruppen-Filter, dynamische Chip-Zähler, Teilen (`navigator.share` + Clipboard-Fallback), Kopieren, interaktive SVG-Standortkarte, `@media print` |
| **Phase 2 · WS 2 (`src/build.py`)** | GPT-6.2 (`gpt-6.2-sol`) | ✅ Fertig | `favicon.svg` + `theme-color`, `#back-to-top`, Startseiten-Symmetrie (3×2 + breite 7. Lebensstation, 3 News-Karten + Archivlink, alle 6 Gemeindeleben-Bereiche mit Untertitel, Termin-Badges auf 4 Kirchenkarten, vollständige Pfarrämter-Karte), Monatsgruppen auf `termine.html`, Breadcrumbs auf 4 Kirchenseiten, 5 interaktive SVG-Kartenmarker + `#map-detail` |
| **Phase 2 · WS 3 (Sync & QA)** | GPT-6.2 (`gpt-6.2-sol`) | ✅ Fertig | Präzisere Musik-Kategorisierung (5 Kirchenmusik-Termine), saubere Satz-Auszüge, erweiterte `scripts/verify_site.py` inkl. hartem **≤ 800 KiB**-Budget-Check und Prüfung aller Phase-2-Features |
| **Integration & E2E-Abnahme** | Koordinator | ✅ Fertig | Vollständiger Integrationsbuild + Headless-Chrome-E2E-Suite über alle 10 Seiten, Desktop & Mobile |

---

## Überprüfbare Abnahmeziele (Z1–Z9) — Aktuelle Messergebnisse (Phase 2)

| # | Zielbereich | Status | Geprüfter Messwert / Nachweis |
|---|---|---|---|
| **Z1** | **Echte Live-Daten** | ✅ Erfüllt | **74 echte Termine** (`52` Gottesdienst, `5` Kirchenmusik, `10` Kinder & Familie, `7` Gemeindeleben) & **6 Beiträge** aus `ekeschwege.de` synchronisiert. **0** HTML-Entities, **0** HTML-Tags, saubere Auszüge, Zeitzone `Europe/Berlin` (`verify_site.py`: `Z1 OK`). |
| **Z2** | **Nächster Gottesdienst & `.ics`** | ✅ Erfüllt | Startseiten-Spotlight `#next-service` inkl. `.ics`-Export (RFC 5545, `TZID=Europe/Berlin`) und **Teilen-Button**; wechselt automatisch zum nächsten anstehenden Gottesdienst (`verify_site.py`: `Z2 OK`). |
| **Z3** | **Smart-Kalender 2.0** | ✅ Erfüllt | **4 Monatsgruppen** auf `termine.html`, Kategorie-Chips mit Zähler-Badges (`Alle 74`, `Gottesdienst 52`, `Kirchenmusik 5`, `Kinder & Familie 10`, `Gemeindeleben 7`), Zeitraum-Tabs, Ort, Live-Suche, URL-Persistenz, automatisches Ausblenden leerer Monate (`4 → 1 → 4`), Teilen & `.ics` pro Termin. |
| **Z4** | **Vollständige Gemeinde-Inhalte** | ✅ Erfüllt | Alle **10 Seiten**, alle **4 Kirchen** (mit Breadcrumbs & Termin-Badges), alle **4 Pfarrämter** (inkl. aktuellem Stand zu Pfr. Joachim Meister), Gemeindebüro, Kirchenbüro Ost, **interaktive SVG-Standortkarte** (5 klick-/tastaturwählbare Marker + `#map-detail`), Kopier-Buttons, **4 Kitas**, **6 Gemeindeleben-Bereiche**, **7 Lebensstationen** ohne Waisenkarten (`verify_site.py`: `Z4 OK`). |
| **Z5** | **Link-, Asset- & Code-Integrität** | ✅ Erfüllt | `verify_site.py` (`Z5 OK`) + `node --check dist/site.js` (Exit 0) + Chrome-Konsole: **0** defekte interne Links/Anker, **0** fehlende Assets, `favicon.svg` (487 Byte) auf allen 10 Seiten, **0** JS-Konsolenfehler, **0** geleakte WP-Kommentare. |
| **Z6** | **Responsive & Mobile UX** | ✅ Erfüllt | **0 px** horizontales Überlaufen in allen Viewport-Checks (320 bis 1440 px, normal & `A+`). Sticky-Header, mobiles Menü (Außenklick & `Escape`), kompakter Mobile-Hero (Hero + Bogen + Spotlight direkt sichtbar), `#back-to-top` ab > 480 px Scrolltiefe. |
| **Z7** | **Barrierefreiheit & Print** | ✅ Erfüllt | WCAG 2.1 AA Kontraste (**≥ 6,09:1** neue UI-Elemente, **≥ 9,32:1** auf Tannengrün, **> 10:1** Back-to-Top), exakt 1 `<h1>`/Seite, Tastaturbedienung inkl. SVG-Karte, `A / A+`-Schalter, `@media print` Schaukasten-Druckansicht (`verify_site.py`: `Z7 OK`). |
| **Z8** | **Performance & DSGVO** | ✅ Erfüllt | **0** externe Requests (Chrome Network Audit). Startseiten-Transfer im Browser: **622,6 KiB** (11 Requests); hartes Disk-Budget inkl. `latin-ext`-Fonts & Favicon: **716,1 KiB ≤ 800 KiB** (`verify_site.py`: `Z8 OK`). |
| **Z9** | **Reproduzierbarer Build** | ✅ Erfüllt | `python3 scripts/sync_wp.py --from-cache && python3 src/build.py && node --check dist/site.js && python3 scripts/verify_site.py` läuft reproduzierbar mit Exit-Code **0** durch. |

---

## Offene Punkte vor einem späteren Live-Gang (Phase 3 / Go-Live)
1. **Redaktionelle Abnahme** durch die Gemeinde (Öffnungszeiten, Vertretung Pfarramt 3 / Geschäftsführung Gemeindebüro, Barrierefreiheitsangaben pro Kirche, ggf. sonnige Originalfotos für Kreuzkirche & Auferstehungskirche).
2. **Domain & Rechtliches:** Hauptdomain klären (`ekeschwege.de` vs. `ev-kirche-in-eschwege.de`), Impressum & Datenschutz lokal einbinden, `noindex, nofollow` erst zum Go-Live entfernen, 301-Weiterleitungen anlegen.
3. **Produktivbetrieb:** Dauerhaftes Hosting oder Integration als schlankes WordPress-Child-Theme (oder Auto-Rebuild-Webhook auf Basis von `scripts/sync_wp.py`).
