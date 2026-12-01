# AGENTS.md — Evangelische Kirchengemeinde Eschwege (`ekeschwege.de` Relaunch)

Leitfaden für alle KI-Agenten und Entwickler:innen in diesem Repository.

## Projektziel
Moderner, warmer, barrierefreier und extrem schneller Website-Relaunch für die **Evangelische Kirchengemeinde Eschwege** (Zusammenschluss seit 01.01.2025: Marktkirche St. Dionys, Neustädter Kirche St. Katharina, Kreuzkirche, Auferstehungskirche).

## Architektur & Single Source of Truth
- **Datenvertrag:** [`docs/CONTRACT.md`](docs/CONTRACT.md) definiert verbindlich alle JSON-Schemas, HTML-Klassen, IDs und `data-*`-Attribute.
- **Originaldaten-Cache:** `scripts/raw_cache/` enthält zwischengespeicherte REST-API-Antworten von `https://ekeschwege.de/`.
- **Live-Sync:** `scripts/sync_wp.py` synchronisiert und normalisiert echte Termine (`The Events Calendar`) und Beiträge (`WordPress REST API`) nach `data/events.json` und `data/posts.json`.
- **Redaktionelle Daten:** `data/*.json` (`churches.json`, `contacts.json`, `life_events.json`, `ministries.json`, `credits.json`, `events.json`, `posts.json`).
- **Generator:** `src/build.py` erzeugt alle 10 HTML-Seiten unter `dist/`. **Niemals erzeugte HTML-Dateien in `dist/` manuell dauerhaft patchen** – Änderungen immer in `src/build.py` oder `data/*.json` vornehmen!
- **Eigenständige Frontend-Quellen:** `dist/style.css`, `dist/site.js`, `dist/img/*.webp`, `dist/fonts/*.woff2`.

## Verbindliche Befehle
```sh
# 1. Live-Daten aktualisieren (oder offline aus Cache mit --from-cache)
python3 scripts/sync_wp.py --from-cache

# 2. Website bauen
python3 src/build.py

# 3. JavaScript-Syntax prüfen
node --check dist/site.js

# 4. Automatisierte QA & Zielprüfung (Z1–Z8)
python3 scripts/verify_site.py

# 5. Lokal starten
python3 -m http.server 8000 --directory dist
```

## Nicht verhandelbare Regeln (Guardrails)
1. **Faktentreue:** Alle Adressen, Telefonnummern, E-Mails, Namen, Öffnungszeiten und Termine müssen aus `ekeschwege.de` (oder bestätigten offiziellen Quellen) stammen. Keine Fakten erfinden.
2. **DSGVO / Zero External Requests:** Schriften (`Newsreader`, `Plus Jakarta Sans`) liegen lokal in `dist/fonts/`. Keine externen Google-Fonts-, CDN-, Analytics- oder Tracking-Aufrufe in HTML oder CSS.
3. **Barrierefreiheit (WCAG 2.1 AA):**
   - Exakt ein `<h1>` pro Seite, logische Überschriftenhierarchie.
   - Farbkontrast ≥ 4,5:1 für normalen Text, ≥ 3:1 für großen Text.
   - Sichtbare `:focus-visible`-Ringe, vollständige Tastaturbedienung, `prefers-reduced-motion`, funktionierender `A / A+`-Schriftgrößen-Schalter.
   - Beschreibende `alt`-Texte für alle Inhaltsbilder; rein dekorative Bilder sauber per `aria-hidden="true"`.
4. **Zeitzone & Datenhygiene:** Alle Termine in `Europe/Berlin`, keine ungeparsten HTML-Entities (`&#8211;`, `&amp;`), keine geleakten WordPress-Fragmente (`View`, `Edit`, `-->`).
5. **Responsive ohne Überlauf:** 0 px horizontales Scrollen auf 320 px, 390 px, 768 px und 1440 px.
6. **Kein ungenehmigtes Live-Deployment:** Änderungen an der offiziellen Domain `ekeschwege.de` / `ev-kirche-in-eschwege.de` erfolgen erst nach ausdrücklicher Freigabe durch die Gemeinde.

## Status & Koordination
- Aktueller Fortschritt, geprüfte Messwerte und offene Punkte werden laufend in [`PROJEKTSTAND.md`](PROJEKTSTAND.md) gepflegt.
- Ursprüngliche Übergabedokumentation liegt in [`docs/PROJEKT_UEBERGABE.md`](docs/PROJEKT_UEBERGABE.md).
