# PROJEKTSTAND — Relaunch Evangelische Kirchengemeinde Eschwege

**Stand:** 1. Dezember 2026  
**Live-Vorschau (GitHub Pages):** https://jxkxb30.github.io/ekeschwege-website/  
**Status:** ✅ Phase 1, Phase 2 & Phase 3 komplett umgesetzt, verifiziert (Z1–Z16 alle grün) & live auf GitHub Pages

---

## Umgesetzte Phasen & Workstreams

| Phase / Workstream | Zuständigkeit | Status | Ergebnis |
|---|---|---|---|
| **Phase 1 · Fundament & MVP** | Koordinator + 3× `gpt-6.2-sol` | ✅ Fertig | Live-Audit `ekeschwege.de`, WP-Sync (74 Termine, 6 Beiträge), lokale OFL-Webfonts (`Newsreader`, `Plus Jakarta Sans`), `AGENTS.md`, `docs/CONTRACT.md` |
| **Phase 2 · Mobile UX & Smart-Kalender** | Koordinator + 3× `gpt-6.2-sol` | ✅ Fertig | Sticky-Header, Monatsgruppen, Chip-Zähler, Teilen/Kopieren, interaktive SVG-Standortkarte, `@media print`, `favicon.svg` |
| **Phase 3 · WS 1 (Daten & Volltexte)** | GPT-6.2 (`gpt-6.2-sol`) | ✅ Fertig | Volltexte (`description`/`body`), keine falschen `…` bei ungekürzten Texten, echte Chor-Probenzeiten & Kita-Details aus `wp_pages.json`, TelefonSeelsorge, Stadtteile, Porträts, 27 `+49`-Nummern, 11 Bildnachweise, Radio-RFM-Faktencheck |
| **Phase 3 · WS 2 (Safari/Button/CLS & Modals)** | GPT-6.2 (`gpt-6.2-sol`) | ✅ Fertig | Stretched-Link Kirchenkarten, Zero-CLS Mobile-Menü/Filter/`A+` (122 %), iOS-Zoom-Fix (≥ 16 px), 44-px-SVG-Touch-Targets + 5 Standort-Pills, lokales `<dialog>` für Termine & News inkl. `#termin-<id>` Deep-Link, Heiligabend-Tafel, Stadtteil-Finder, zentrale `#live-status`-Region |
| **Phase 3 · WS 3 (12 Seiten, OG & QA)** | GPT-6.2 (`gpt-6.2-sol`) | ✅ Fertig | Alle **12 HTML-Seiten** inkl. `impressum.html` & `404.html`, OpenGraph (`og-eschwege.jpg`), `apple-touch-icon.png`, `manifest.webmanifest`, JSON-LD (`Organization`/`Church`), Font-Preloads, `width`/`height` auf allen `<img>`, QA-Suite Z1–Z16 |
| **Phase 3 · Medien, E2E-QA & Live-Deploy** | Koordinator | ✅ Fertig | Echtes Auferstehungskirchen-Foto (Kirschblüte & Rampe), warmer Kreuzkirchen-Beschnitt, 5 Porträts + Raum der Stille, 1200×630-OG-Bild, 96× Chrome-Viewport-Checks, GitHub Pages Live-Deploy & HTTP-200-Prüfung |

---

## Überprüfbare Abnahmeziele (Z1–Z16) — Messergebnisse

| # | Zielbereich | Status | Geprüfter Messwert / Nachweis |
|---|---|---|---|
| **Z1** | **Echte Live-Daten & Volltexte** | ✅ Erfüllt | **74 Termine** (`52` Gottesdienst, `5` Kirchenmusik, `10` Kinder & Familie, `7` Gemeindeleben) & **6 Beiträge** inkl. bereinigter Volltexte (`description`/`body`), **0** HTML-Tags/Entities, **0** falsche `…` bei ungekürzten Auszügen, Zeitzone `Europe/Berlin`. |
| **Z2** | **Nächster Gottesdienst & `.ics`** | ✅ Erfüllt | Live-Spotlight `#next-service` mit statischem `Anfahrt zur Kirche`-Link (0 CLS), Safari-sicherem `.ics`-Export (kurze `UID`, `TZID=Europe/Berlin`, `DESCRIPTION`-Fallback) & lokalem Teilen. |
| **Z3** | **Smart-Kalender 2.0** | ✅ Erfüllt | **4 Monatsgruppen**, Kategorie-Chips mit Zählern, **5 Zeitraum-Chips** (`Alle`, `Diese Woche`, `Wochenende`, `Diesen Monat`, `Weihnachten`), Ort, Live-Suche (entprelltes `replaceState` mit `try/catch`), `Übersicht drucken`-Button. |
| **Z4** | **Vollständige Gemeinde-Inhalte** | ✅ Erfüllt | Alle **12 Seiten** (inkl. `impressum.html` & `404.html`), alle 4 Kirchen mit Steckbrief-Leiste & Breadcrumbs, 4 Pfarrämter mit Porträts & Stadtteil-Finder, TelefonSeelsorge, echte Chor-Probenzeiten, 4 Kitas mit E-Mail/Plätzen/Mittagessen/Tags, Klinikseelsorge mit *Raum der Stille* & `tel:`. |
| **Z5** | **Link-, Asset- & Code-Integrität** | ✅ Erfüllt | `verify_site.py` + `node --check dist/site.js` + Chrome-Konsole: **0** defekte Links/Anker, **0** fehlende Assets, **0** JS-Fehler, alle **27** `tel:`-Links im `+49`-Format. |
| **Z6** | **Responsive & Mobile UX** | ✅ Erfüllt | **96/96** Headless-Chrome-Viewport-Checks (12 Seiten × 320 / 390 / 768 / 1440 px × Normal & `A+` 122 %): überall **0 px** Überlauf. |
| **Z7** | **Barrierefreiheit & Print** | ✅ Erfüllt | WCAG 2.1 AA Kontraste, zentrale `#live-status`-Region (0 Einzelbutton-`aria-live`), WCAG-2.5.3-konformes `A+` (**122 %**), `#back-to-top` mit `safe-area-inset-bottom`, `@media print` + `Übersicht drucken`-Buttons. |
| **Z8** | **Performance & DSGVO** | ✅ Erfüllt | **0** externe Requests; Startseitengewicht **778,8 KiB** auf Disk (≤ 800 KiB Budget) bzw. **681,4 KiB** realer Browser-Transfer (13 Requests). |
| **Z9** | **Reproduzierbarer Build** | ✅ Erfüllt | `sync_wp.py --from-cache && build.py && node --check dist/site.js && verify_site.py` Exit-Code **0**. |
| **Z10** | **0 tote Buttons & 0 iOS-Zoom** | ✅ Erfüllt | Stretched-Link auf allen 4 Kirchenkarten (`ctaClickable: true`), `#ort`/`#suche` `16 px` (0 iOS-Zoom), SVG `.map-hit` ≥ 44 px + 5 `.map-pill`-Buttons. |
| **Z11** | **Zero Layout Shift (CLS)** | ✅ Erfüllt | Synchrones `<head>`-Inline-Script für `.js` & `font-large`, `#event-filters` ohne `hidden`, 100 % der `<img>` mit `width`/`height`, 3 Font-Preloads. |
| **Z12** | **Kein Medienbruch (Modals & Teilen)** | ✅ Erfüllt | Lokales `<dialog id="detail-modal">` für alle Termine (inkl. Deep-Link `#termin-<id>`) & News-Beiträge (2.235 Zeichen Volltext geprüft); **100 %** der `.share-button` teilen die neue Website. |
| **Z13** | **Heiligabend- & Such-Erlebnis** | ✅ Erfüllt | Festliche `.christmas-band` mit allen **8 Heiligabend-Gottesdiensten** auf der Startseite; Suche nach *„Heiligabend“* liefert alle Treffer (9 inkl. Probe); *Weihnachten*-Chip aktiv. |
| **Z14** | **WhatsApp-Sharing & PWA-Ready** | ✅ Erfüllt | 12/12 Seiten mit `og:title`, `og:description`, `og:image` (`og-eschwege.jpg` 1200×630), `twitter:card`, `apple-touch-icon.png`, `manifest.webmanifest`, JSON-LD (`Organization` & `Church`), `404.html`. |
| **Z15** | **Budget & DSGVO eingehalten** | ✅ Erfüllt | Alle neuen Porträts & Gemeinde-Fotos lokal optimiert (5–25 KiB WebP), Startseite **778,8 KiB ≤ 800 KiB**, 0 externe Tracker. |
| **Z16** | **Live-Deploy & CI komplett grün** | ✅ Erfüllt | GitHub Actions (inkl. täglichem Live-Sync, `node --check`, `verify_site.py`) & GitHub Pages (`https://jxkxb30.github.io/ekeschwege-website/`) live mit `HTTP 200` für alle Seiten & Medien geprüft. |

---

## Offene Punkte vor einem offiziellen Domain-Go-Live (`ekeschwege.de`)
1. **Redaktionelle Freigabe durch die Gemeinde:** Bestätigung von Öffnungszeiten, neuer Besetzung/Vertretung für Pfarramt 3 & Gemeindebüro, finaler Impressum-/Datenschutzfassung sowie ausdrückliche Fotofreigabe der übernommenen `ekeschwege.de`-Porträts & Kirchenfotos.
2. **Domain & Indexierung:** `ALLOW_INDEX=1` erst nach Freigabe für die offizielle Hauptdomain (`ekeschwege.de` vs. `ev-kirche-in-eschwege.de`) aktivieren und 301-Weiterleitungen für alte Pfade einrichten.
