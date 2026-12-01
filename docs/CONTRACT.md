# Shared Data & Frontend Contract (Evangelische Kirchengemeinde Eschwege)

All 3 parallel workstreams MUST strictly follow this contract so `data/*.json`, `src/build.py`, `dist/style.css`, and `dist/site.js` integrate cleanly on the first build.

---

## 1. File Ownership (Strictly Disjoint)

- **Workstream A (Data & Sync):** `scripts/sync_wp.py`, `data/events.json`, `data/posts.json`, `data/churches.json`, `data/contacts.json`, `data/life_events.json`, `data/ministries.json`, `data/credits.json`
- **Workstream B (Design & JS):** `dist/style.css`, `dist/site.js`
- **Workstream C (HTML Generator & QA):** `src/build.py`, `scripts/verify_site.py`

---

## 2. JSON Schemas (`data/*.json`)

### `data/events.json`
```json
{
  "synced_at": "2026-12-01T18:37:00+01:00",
  "source": "https://ekeschwege.de/wp-json/tribe/events/v1/events",
  "timezone": "Europe/Berlin",
  "events": [
    {
      "id": "12345",
      "title": "Christvesper mit Kantorei Eschwege",
      "raw_title": "Marktkirche – Christvesper mit Kantorei Eschwege",
      "date": "2026-12-24",
      "start_time": "18:00",
      "end_time": "19:00",
      "start_iso": "2026-12-24T18:00:00+01:00",
      "end_iso": "2026-12-24T19:00:00+01:00",
      "venue": "Marktkirche",
      "church_slug": "marktkirche",
      "category": "Gottesdienst",
      "excerpt": "Kurzer, bereinigter Beschreibungstext ohne HTML-Entities (optional, leerer String falls nicht vorhanden).",
      "url": "https://ekeschwege.de/veranstaltung/..."
    }
  ]
}
```
Rules for `events.json`:
- Sorted chronologically by `start_iso`.
- `category` MUST be one of: `"Gottesdienst"`, `"Kirchenmusik"`, `"Kinder & Familie"`, `"Gemeindeleben"`.
- `church_slug` MUST be one of: `"marktkirche"`, `"neustaedter-kirche"`, `"kreuzkirche"`, `"auferstehungskirche"`, or `""` (for Gemeindehaus Rosengasse / other locations).
- Canonical `venue` names for the 4 main churches: `"Marktkirche"`, `"Neustädter Kirche"`, `"Kreuzkirche"`, `"Auferstehungskirche"` (plus clean names like `"Gemeindehaus Rosengasse"`, `"Gemeindehaus Kreuzkirche"`, `"Gemeinderaum Auferstehungskirche"`, `"Eschwege"`).
- ZERO raw HTML tags or unescaped HTML entities (`&#8211;`, `&amp;`, `&nbsp;`, etc.) in any string field!

### `data/posts.json`
```json
{
  "synced_at": "2026-12-01T18:37:00+01:00",
  "posts": [
    {
      "id": 999,
      "date": "2026-10-23",
      "date_label": "23. Oktober 2026",
      "title": "Herzlich Willkommen zur Einführung unseres neuen Kantors Maximilian Göllner",
      "excerpt": "Bereinigter 1-2 Sätze Auszug (max 220 Zeichen, ohne HTML-Entities oder 'View/Edit/-->').",
      "category": "Kirchenmusik",
      "url": "https://ekeschwege.de/..."
    }
  ]
}
```
Include the 4–6 most relevant/recent posts.

### `data/churches.json`
Array of 4 church objects:
```json
[
  {
    "slug": "marktkirche",
    "filename": "marktkirche.html",
    "name": "Marktkirche St. Dionys",
    "short_name": "Marktkirche",
    "venue_filter": "Marktkirche",
    "district": "Altstadt",
    "address": "Kirchgasse 3, 37269 Eschwege",
    "street": "Kirchgasse 3",
    "image": "marktkirche",
    "image_alt": "Innenraum der Marktkirche St. Dionys mit historischer Barockorgel und Gewölbe",
    "image_caption": "Marktkirche St. Dionys · Altstadt",
    "image_position": "50% 45%",
    "tagline": "Die älteste Kirche Eschweges mitten in der Altstadt.",
    "summary": "2-3 authentische Sätze aus den offiziellen Quellen.",
    "highlights": ["Historische Barockorgel", "Westturm aus dem 13. Jahrhundert", "Offene Stadtkirche"],
    "opening_hours": "Täglich 10–18 Uhr (laut Tourist-Info) bzw. zu Gottesdiensten und Veranstaltungen",
    "accessibility": "Hinweis zur Erreichbarkeit/Barrierefreiheit (nur verifizierte Infos, sonst sachlicher Hinweis auf Rückfrage im Gemeindebüro).",
    "directions": "Zentrale Lage in der Eschweger Altstadt, Fußweg ab Marktplatz ca. 2 Minuten.",
    "map_url": "https://www.openstreetmap.org/search?query=Kirchgasse%203%2C%2037269%20Eschwege",
    "official_url": "https://ekeschwege.de/kirchen/marktkirche/",
    "extra_link": {"label": "Mehr bei der Tourist-Info", "url": "https://www.werratal-tourismus.de/..."},
    "parish_office": {
      "label": "Pfarramt 1 · Bereich Marktkirche",
      "pastor": "Pfarrerin Sieglinde Repp-Jost",
      "address": "Bei der Marktkirche 5, 37269 Eschwege",
      "phone": "05651 3588",
      "phone_href": "+4956513588",
      "email": "pfarramt.eschwege1@ekkw.de"
    }
  }
]
```
The 4 `filename` values MUST be exactly:
- `marktkirche.html` (`slug`: `"marktkirche"`)
- `neustaedter-kirche.html` (`slug`: `"neustaedter-kirche"`)
- `kreuzkirche.html` (`slug`: `"kreuzkirche"`)
- `auferstehungskirche.html` (`slug`: `"auferstehungskirche"`)

### `data/contacts.json`
```json
{
  "leitbild": {
    "motto": "Geliebt – befreit – engagiert",
    "intro": "Aus der befreienden Liebe Gottes heraus ...",
    "fusion_note": "Seit dem 1. Januar 2025 bilden die früheren Gemeinden der Stadtkirche, Kreuzkirche und Auferstehungskirche gemeinsam die Evangelische Kirchengemeinde Eschwege.",
    "pillars": ["feiern wir Gottesdienste", "..."]
  },
  "gemeindebuero": {
    "title": "Gemeindebüro",
    "location": "Gemeindehaus Rosengasse",
    "address": "Rosengasse 1, 37269 Eschwege",
    "hours": "Dienstag und Donnerstag, 8:30–12:30 Uhr",
    "management": "Pfr. Joachim Meister",
    "staff": "Marina Fidora",
    "responsibilities": "Anfragen zu Kasualien (Taufe, Trauung, Bestattung), Patenscheine, Dimissoriale und allgemeine Gemeindeanfragen.",
    "phone": "",
    "phone_href": "",
    "email": "",
    "map_url": "https://www.openstreetmap.org/search?query=Rosengasse%201%2C%2037269%20Eschwege"
  },
  "kirchenbuero_ost": {
    "title": "Kirchenbüro Ost",
    "address": "Kirchstr. 2, 37276 Meinhard",
    "phone": "05651 3334690",
    "phone_href": "+4956513334690",
    "email": "kirchenbuero.grebendorf@ekkw.de",
    "responsibilities": "Anfragen zu Vermietungen von Gemeinderäumlichkeiten und Kirchenkreisbus.",
    "map_url": "https://www.openstreetmap.org/search?query=Kirchstr.%202%2C%2037276%20Meinhard"
  },
  "pfarraemter": [
    {
      "id": "pfarramt-1",
      "label": "Pfarramt 1",
      "area": "Bereich Marktkirche",
      "church_slug": "marktkirche",
      "pastor": "Pfarrerin Sieglinde Repp-Jost",
      "address": "Bei der Marktkirche 5, 37269 Eschwege",
      "phone": "05651 3588",
      "phone_href": "+4956513588",
      "email": "pfarramt.eschwege1@ekkw.de"
    }
  ],
  "kirchenvorstand": {
    "title": "Kirchenvorstand",
    "summary": "Authentische Beschreibung aus ekeschwege.de/kirchenvorstand/.",
    "members": ["..."],
    "official_url": "https://ekeschwege.de/kirchenvorstand/"
  }
}
```

### `data/life_events.json`
Array of 7 objects (`id` values: `"taufe"`, `"konfirmation"`, `"trauung"`, `"bestattung"`, `"seelsorge"`, `"patenschein"`, `"vermietung"`):
```json
[
  {
    "id": "taufe",
    "eyebrow": "Willkommen im Leben",
    "title": "Taufe",
    "summary": "Warme, klare Einführung in 1–2 Sätzen.",
    "steps": [
      "Wunschtermin und Kirche überlegen",
      "Im Gemeindebüro oder zuständigen Pfarramt melden",
      "Taufgespräch mit Ihrer Pfarrerin oder Ihrem Pfarrer führen"
    ],
    "contact_label": "Gemeindebüro (Rosengasse 1) oder zuständiges Pfarramt",
    "contact_hint": "Di & Do 8:30–12:30 Uhr · Patenscheine stellt ebenfalls das Gemeindebüro aus.",
    "action_label": "Kontakt & Pfarrämter ansehen",
    "action_href": "kontakt.html#pfarraemter"
  }
]
```

### `data/ministries.json`
```json
{
  "kirchenmusik": {
    "title": "Kirchenmusik & Chöre",
    "intro": "...",
    "lead": "Bezirkskantor Maximilian Göllner & Profilkantorin Juliane Baumann-Kremzow",
    "groups": [
      {"name": "Kantorei & Chorarbeit", "summary": "...", "url": "https://ekeschwege.de/musik/kantorei/"}
    ]
  },
  "kitas": {
    "title": "Evangelische Kindertagesstätten",
    "intro": "...",
    "items": [
      {"name": "Kindertagesstätte Am Schwanenteich", "address": "...", "phone": "...", "summary": "...", "url": "https://ekeschwege.de/kitas/am-schwanenteich/"}
    ]
  },
  "forum": {
    "title": "Evangelisches Forum",
    "summary": "...",
    "url": "https://ekeschwege.de/ev-forum/ueber-uns/",
    "contact_url": "https://ekeschwege.de/ev-forum/kontakt/"
  },
  "klinikseelsorge": {
    "title": "Klinikseelsorge & Grüne Damen",
    "summary": "...",
    "url": "https://ekeschwege.de/klinikseelsorge/"
  },
  "jugend": {
    "title": "Kinder- & Jugendarbeit",
    "summary": "...",
    "url": "https://www.wemeetju.info/"
  },
  "mediathek": [
    {"name": "Gemeindebriefe", "summary": "Aktuelle Ausgaben und Archiv zum Lesen & Herunterladen.", "url": "https://ekeschwege.de/mediathek/gemeindebriefe/"},
    {"name": "Formulare", "summary": "Wichtige Unterlagen für Anmeldung und Gemeindealltag.", "url": "https://ekeschwege.de/mediathek/formulare/"},
    {"name": "Podcasts", "summary": "Impulse und Stimmen aus der Gemeinde zum Nachhören.", "url": "https://ekeschwege.de/mediathek/podcasts/"}
  ]
}
```

### `data/credits.json`
```json
{
  "photos": [
    {"name": "Marktkirche St. Dionys", "author": "Tilman2007", "file": "Marktkirche_Eschwege_20220301_0031.jpg", "license": "CC BY-SA 4.0", "license_url": "https://creativecommons.org/licenses/by-sa/4.0/deed.de"}
  ],
  "fonts": [
    {"name": "Newsreader", "author": "Production Type", "license": "SIL Open Font License 1.1"},
    {"name": "Plus Jakarta Sans", "author": "Tokotype", "license": "SIL Open Font License 1.1"}
  ]
}
```

---

## 3. Shared HTML / CSS / JS Contract

### Fonts in `dist/fonts/` (self-hosted, 0 external requests!)
- `fonts/newsreader-latin-wght-normal.woff2`
- `fonts/newsreader-latin-ext-wght-normal.woff2`
- `fonts/newsreader-latin-wght-italic.woff2`
- `fonts/newsreader-latin-ext-wght-italic.woff2`
- `fonts/plus-jakarta-sans-latin-wght-normal.woff2`
- `fonts/plus-jakarta-sans-latin-ext-wght-normal.woff2`

### Global Shell & Accessibility Controls
- `<a class="skip" href="#inhalt">Zum Inhalt springen</a>`
- `<header class="masthead">` containing `.wrap.bar`:
  - `.brand` (with `.brand-mark`, `Evangelische Kirche` + `<span class="brand-town">in Eschwege</span>`)
  - `.header-tools` containing:
    - `<button id="font-size-toggle" class="font-toggle" type="button" aria-pressed="false" aria-label="Schriftgröße vergrößern">A+</button>` (toggles `html.font-large` and persists in `localStorage` key `ekeschwege_font_large`)
    - `<button id="nav-toggle" class="menu-button" type="button" aria-expanded="false" aria-controls="site-nav" hidden>Menü</button>`
  - `<nav id="site-nav" aria-label="Hauptnavigation">` with 5 clear links + primary CTA:
    - `index.html` („Start“)
    - `termine.html` („Termine“)
    - `index.html#kirchen` („Kirchen“)
    - `lebensstationen.html` („Für Sie da“)
    - `gemeindeleben.html` („Gemeindeleben“)
    - `<a class="button button-outline nav-cta" href="kontakt.html">Kontakt</a>`
- `<main id="inhalt">`
- `<footer class="footer">` with `.wrap.footer-grid` (Gemeinde-Info, Schnellzugriff-Links, Rechtliches/Bildnachweise).

### Homepage (`index.html`) Key Sections & Classes
1. **Hero (`.wrap.hero`)**:
   - `.hero-copy`: `.eyebrow`, `<h1>`, `.hero-summary`, `.actions` (`Gottesdienste finden`, `Kontakt & Pfarrämter`)
   - `.hero-visual`: `<figure class="hero-image">` (Kirchenfenster-Bogen)
   - **Next Service Spotlight (`.spotlight-band` / `.next-service-card`)** right below hero or integrated in hero column:
     - Container `#next-service` with `data-next-service`
     - Contains `#next-service-date`, `#next-service-time`, `#next-service-title`, `#next-service-venue`, `#next-service-link`, and `.ics-button` (`#next-service-ics`) with `data-ics-title`, `data-ics-start`, `data-ics-end`, `data-ics-venue`, `data-ics-url`, `data-ics-description`
     - Also embeds `<script id="next-services-data" type="application/json">[...upcoming Gottesdienste...]</script>` so `site.js` can automatically advance to the next non-expired Gottesdienst based on current `Europe/Berlin` time!
2. **Diese Woche (`.week`)**: `.wrap.week-layout`, `.week-intro`, `<ol class="events">` with `.event` items (each having `.date`, `.event-content`, `.event-category`, `<h3>`, `.event-meta`, and `.ics-button`).
3. **Unsere Kirchen (`#kirchen`, `.section.wrap`)**: `.church-grid` with 4 `.church` cards linking directly to each of the 4 church detail pages (`marktkirche.html`, `neustaedter-kirche.html`, `kreuzkirche.html`, `auferstehungskirche.html`).
4. **Leitbild (`.motto-band`)**: Warm editorial highlight featuring „Geliebt – befreit – engagiert“, fusion note (01.01.2025), and the 5 pillars (`.motto-pillars`).
5. **Für besondere Momente / Kasualien (`.section.wrap.life-preview`)**: `.life-grid` compact cards for Taufe, Konfirmation, Trauung, Bestattung, Seelsorge, Patenschein/Vermietung linking to `lebensstationen.html#<id>`.
6. **Gemeindeleben (`.community`)**: `.community-grid` with `.community-links` pointing to `gemeindeleben.html#kirchenmusik`, `gemeindeleben.html#kitas`, `gemeindeleben.html#forum`, `gemeindeleben.html#klinikseelsorge`, `gemeindeleben.html#mediathek`.
7. **Aktuelles aus der Gemeinde (`.section.wrap.news-section`)**: `.news-grid` with 3–4 `.news-card` items from `data/posts.json`.
8. **Kontakt-Überblick (`#kontakt`, `.section.wrap`)**: `.contact-grid` showing Gemeindebüro, Kirchenbüro Ost, and link card to all 4 Pfarrämter (`kontakt.html`).

### Smart Calendar (`termine.html`) Contract
- `<form class="filters" id="event-filters" aria-label="Termine filtern">` (visible with JS progressive enhancement; NO `hidden` needed if controls work gracefully, or `hidden` removed by JS on load):
  - **Category Chips**: `<div class="chip-group" role="group" aria-label="Terminart" id="category-chips">` with buttons `<button type="button" class="chip" data-filter-category="" aria-pressed="true">Alle</button>`, plus one `.chip` per category (`Gottesdienst`, `Kirchenmusik`, `Kinder & Familie`, `Gemeindeleben`).
  - **Timeframe Tabs**: `<div class="chip-group" role="group" aria-label="Zeitraum" id="timeframe-chips">` with buttons `<button type="button" class="chip" data-filter-time="alle" aria-pressed="true">Alle Termine</button>`, `data-filter-time="woche"` („Diese Woche“), `data-filter-time="monat"` („Diesen Monat“).
  - **Venue `<select id="ort" name="ort">`**
  - **Search `<input id="suche" name="q" type="search" placeholder="z. B. Orgel, Krippenspiel, Trauer …">`**
  - **Reset `<button class="button button-outline" type="reset" id="filter-reset">Filter zurücksetzen</button>`**
- Status: `<p id="event-status" role="status" aria-live="polite"></p>`
- Event list: `<ol class="events" id="event-results">` where each `<li class="event">` has:
  - `data-category="..."`
  - `data-venue="..."`
  - `data-church="..."` (canonical church slug or `""`)
  - `data-date="YYYY-MM-DD"`
  - `data-search="lowercase searchable text"`
  - Inside each `.event`: `.ics-button` with `type="button"`, `data-ics-title`, `data-ics-start`, `data-ics-end`, `data-ics-venue`, `data-ics-url`, `data-ics-description`.
- Empty state: `<div id="event-empty" class="empty" hidden>` with clear German message and `<button type="button" class="button button-outline" data-reset-filters>Alle Termine anzeigen</button>`.

### Church Detail Pages (`marktkirche.html`, `neustaedter-kirche.html`, `kreuzkirche.html`, `auferstehungskirche.html`)
- `.wrap.hero.church-hero` with `<h1>`, `.hero-summary`, `.actions`, `.hero-image`
- `.visit` with `.visit-layout` (Geschichte/Charakter, `.highlight-list`, `.visit-data` for Adresse, Öffnungszeiten, Anfahrt, Barrierefreiheit, zuständiges Pfarramt with `tel:` & `mailto:`)
- `#kirchentermine.section.wrap.calendar` showing filtered `.events` for that church (or friendly fallback if currently 0 events!) + button to `termine.html?ort=...`
- `.section.wrap.other-churches` showing links to the other 3 churches.

### Life Events (`lebensstationen.html`), Community (`gemeindeleben.html`), Contact (`kontakt.html`)
- `lebensstationen.html`: `.subhead`, `.anchor-pills` jump bar, `.life-detail-list` with `<article id="<id>" class="life-card">` showing `.eyebrow`, `<h2>`, summary, `<ol class="step-list">` (3 steps), `.life-contact` box.
- `gemeindeleben.html`: `.subhead`, `.anchor-pills` jump bar, sections `#kirchenmusik`, `#kitas` (`.kita-grid` with 4 `.info-card`s), `#forum`, `#klinikseelsorge`, `#jugend`, `#mediathek` (`.media-grid`).
- `kontakt.html`: `.subhead`, `.contact-grid` (Gemeindebüro + Kirchenbüro Ost), `#pfarraemter` (`.pastor-grid` with all 4 Pfarrämter cards), `#standorte` (`.map-card` containing an inline, accessible, privacy-friendly SVG map of the 5 Eschwege locations + legend), `#kirchenvorstand` card.

---

## 4. Phase-2 Upgrade Contract (Polish, Mobile UX & Interactivity)

### Global Additions (all 10 HTML pages)
- `<link rel="icon" href="favicon.svg" type="image/svg+xml">` and `<meta name="theme-color" content="#17271f">`
- Sticky `.masthead` (`position: sticky; top: 0; z-index: 30;`) gaining `.is-scrolled` via `site.js` when `window.scrollY > 12`.
- Mobile navigation panel: outside click closes `#site-nav` cleanly when open.
- Back-to-top button before `</footer>`: `<button id="back-to-top" class="back-to-top" type="button" aria-label="Nach oben scrollen" hidden>↑ Nach oben</button>` (shown when `window.scrollY > 480`, smooth-scrolls to top respecting `prefers-reduced-motion`).
- `@media print` in `dist/style.css` hiding nav, filters, action buttons, back-to-top, and formatting events/contacts cleanly in black-on-white.

### Homepage Symmetry & Upgrades (`index.html`)
- **Spotlight (`#next-service`):** Keep `#next-service-link`, `#next-service-ics`, and add `<button type="button" class="share-button" data-share-title="..." data-share-text="..." data-share-url="...">Teilen</button>`.
- **4 Church Cards (`#kirchen`):** Include `<span class="church-badge">X Termine</span>` (when > 0) and `<span class="text-link church-cta">Kirche entdecken</span>`.
- **7 Life Events (`.life-grid`):** 6 cards in 3×2 grid + 7th card (`vermietung`) has additional class `.life-preview-wide` (`grid-column: 1 / -1` on desktop/tablet) so there are zero orphan cards!
- **6 Community Areas (`#gemeindeleben`):** All 6 areas including `jugend`, each `<a>` containing `<strong>Title</strong><span>Kurze Beschreibung</span>`.
- **Aktuelles (`.news-grid`):** Display the **3** latest posts (perfect 3-column symmetry) + link below (`<p class="section-more"><a class="text-link" href="https://ekeschwege.de/aktuelles/">Alle Beiträge auf ekeschwege.de</a></p>`).
- **Kontakt (`#kontakt`):** 3rd card (*Pfarrämter*) includes a helpful summary listing all 4 areas (Marktkirche, Neustädter Kirche, Auferstehungskirche, Kreuzkirche) + link to `kontakt.html#pfarraemter`.

### Smart Calendar Upgrades (`termine.html`)
- Category chips include count badge `<span class="chip-count">52</span>` (updated dynamically or static totals).
- `#event-results` wraps `<section class="month-group" data-month="YYYY-MM">` blocks, each containing `<h3 class="month-heading">Dezember 2026</h3>` and `<ol class="events">` with `<li class="event" ...>` rows!
  - `site.js` queries `.event` inside `#event-results` (still works seamlessly!) AND hides any `.month-group` whose `.event` children are all `hidden`!
  - `verify_site.py` checks `descendants(container, "event")` which works recursively across `.month-group > ol.events > li.event`!
- Each event row on `termine.html` (and church pages) shows optional cleaned `excerpt` (`.event-excerpt`) when non-empty and provides `.event-actions` containing `.ics-button` and `.share-button` (`data-share-title`, `data-share-text`, `data-share-url`).

### Church Detail Pages (4 pages)
- Add `<nav class="wrap breadcrumb" aria-label="Brotkrümelnavigation"><a href="index.html">Start</a> <span aria-hidden="true">/</span> <a href="index.html#kirchen">Kirchen</a> <span aria-hidden="true">/</span> <span aria-current="page">...</span></nav>` right above `.hero.church-hero`.
- In `.visit-data` and/or hero actions, provide direct clickable `tel:` link (`Pfarramt anrufen`) and `.copy-button` for the Pfarramt email.

### Interactive Eschwege Map & Copy Buttons (`kontakt.html`)
- Each map marker in the SVG uses `<g class="map-spot" role="button" tabindex="0" data-map-spot="<id>" aria-pressed="false" aria-label="...">` (IDs: `marktkirche`, `neustaedter-kirche`, `auferstehungskirche`, `kreuzkirche`, `gemeindehaus`).
- Embed `<script id="map-spots-data" type="application/json">[...5 spot objects with id, number, title, subtitle, address, hours_or_note, phone, phone_href, detail_url, detail_label, map_url...]</script>` inside `.map-card`.
- Include `<div id="map-detail" class="map-detail" aria-live="polite">` pre-populated with spot #1 (`marktkirche`), updated by `site.js` on click or `Enter`/`Space` on any `[data-map-spot]` (marking active marker with `.is-active` and `aria-pressed="true"`).
- Add `<button type="button" class="copy-button" data-copy-text="email@ekkw.de" aria-label="E-Mail-Adresse kopieren">Kopieren</button>` next to email addresses in `kontakt.html` (uses `navigator.clipboard.writeText` with fallback and shows `"Kopiert ✓"` for 2s).

---

## 5. Phase-3 Upgrade Contract (Button/Safari Fixes, Zero Media-Break, Creative Polish)

### 5.1 Global Shell & Technical Fixes (all 12 HTML pages: 10 existing + `impressum.html` + `404.html`)
- **Base URL:** Configurable via `SITE_BASE_URL` env var, defaulting to `https://jxkxb30.github.io/ekeschwege-website/`.
- **Zero-CLS Inline `<head>` script** (before `<link rel="stylesheet">`):
  `<script>document.documentElement.classList.add("js");try{if(localStorage.getItem("ekeschwege_font_large")==="true")document.documentElement.classList.add("font-large");}catch{}</script>`
- **Font Preloads (3 core Latin fonts):**
  `fonts/plus-jakarta-sans-latin-wght-normal.woff2`, `fonts/newsreader-latin-wght-normal.woff2`, `fonts/newsreader-latin-wght-italic.woff2` with `<link rel="preload" as="font" type="font/woff2" crossorigin>`.
- **Social / PWA Meta Tags on every page:**
  - `<link rel="apple-touch-icon" href="apple-touch-icon.png">`
  - `<link rel="manifest" href="manifest.webmanifest">`
  - `og:title`, `og:description`, `og:type="website"`, `og:locale="de_DE"`, `og:url` (absolute), `og:image` (`<BASE_URL>img/og-eschwege.jpg`), `og:image:width="1200"`, `og:image:height="630"`, `twitter:card="summary_large_image"`.
  - Structured data `<script type="application/ld+json">` (`Organization` on `index.html`, `Church` on the 4 church pages).
- **Central Live Region (replaces per-button `aria-live`):**
  `<div id="live-status" class="sr-only" role="status" aria-live="polite"></div>`
- **Accessible Font Toggle (`#font-size-toggle`):**
  - Visible text `A+` (`<span aria-hidden="true">A+</span>` or clear text) with `aria-label="A+ Größere Schrift"` (constant accessible name matching visible `A+`, toggling ONLY `aria-pressed="true"/"false"`, WCAG 2.5.3 compliant!).
  - `html.font-large { font-size: 122%; }`
- **Back-to-Top (`#back-to-top`):** Uses `.is-visible` class toggle (NOT `hidden` attribute fighting `[hidden] { display: none !important }`, so opacity fade works smoothly!) + `bottom: calc(1rem + env(safe-area-inset-bottom, 0px))` + focuses `#inhalt` cleanly.
- **Footer:** Links to local `impressum.html` (instead of external `ekeschwege.de/impressum/`).
- **All `<img>` tags** MUST carry explicit integer `width` and `height` attributes.
- **All `tel:` links** MUST use international `+49` format (`tel:+49...`).

### 5.2 Local Detail Modal (`<dialog id="detail-modal">`) & Zero Media-Break
- Pages with events or posts (`index.html`, `termine.html`, 4 church pages) include:
  - `<dialog id="detail-modal" class="detail-modal" aria-labelledby="detail-modal-title">` with `.detail-modal-inner`, `.detail-modal-head` (eyebrow `#detail-modal-eyebrow`, `<h2 id="detail-modal-title">`, `<button type="button" class="modal-close" data-close-modal aria-label="Dialog schließen">Schließen</button>`), `#detail-modal-meta`, `#detail-modal-body`, `#detail-modal-actions`.
  - `<script id="events-detail-data" type="application/json">{ "<id>": { id, title, date_label, time_label, end_time, venue, church_slug, church_url, map_url, category, description, start_iso, end_iso, share_url, source_url } }</script>` (only events present on that page!).
  - On `index.html`, also `<script id="posts-detail-data" type="application/json">{ "<id>": { id, title, date_label, category, body, source_url } }</script>`.
- Clicking `<button type="button" class="event-trigger" data-open-event="<id>">` (inside `.event h3`) or `<button type="button" class="news-trigger" data-open-post="<id>">` (inside `.news-card h3`) opens `#detail-modal` locally!
- Deep-linking: Visiting `termine.html#termin-<id>` opens `#detail-modal` directly for that event!
- **All `.share-button` `data-share-url`** MUST be relative local URLs pointing to the new website (`termine.html#termin-<id>`), resolved by `site.js` via `new URL(rawUrl, location.href).href`! NEVER share `ekeschwege.de`!

### 5.3 Homepage (`index.html`) Phase-3 Additions
- **Church Cards (`#kirchen`):** `.church` uses `position: relative;` and `.church h3 a::after { content: ""; position: absolute; inset: 0; }` (stretched link!) so the entire card including `.church-cta` („Kirche entdecken →“) is clickable! Badge count matches exact `church_slug` count on the church page!
- **Christmas Spotlight Band (`.christmas-band`):** Rendered right below `#next-service` whenever `events.json` contains Dec 24–26 services! Displays heading *„Heiligabend & Weihnachten in Eschwege“*, compact time-sorted table/grid of all **8 Heiligabend (24.12.) services** across the 4 churches (each with `.event-trigger`, `.ics-button`, `.share-button`), plus CTA `Alle Weihnachtstermine ansehen` -> `termine.html?zeit=weihnachten`.
- **„Diese Woche“ (`.week`):** Each `.event` carries `data-start="<start_iso>"` (so `site.js` hides expired events gracefully) AND includes `.share-button` alongside `.ics-button` inside `.event-actions`.
- **Spotlight (`#next-service`):** Renders `<a id="next-service-directions" class="text-link" href="...">Anfahrt zur Kirche</a>` statically in HTML (no JS DOM injection CLS!) and handles expired-all state cleanly.

### 5.4 Smart Calendar 2.0 (`termine.html`) Phase-3 Additions
- `#event-filters` rendered WITHOUT `hidden` attribute (CSS hides it ONLY via `html:not(.js) #event-filters { display: none; }` → 0 CLS!).
- `#ort, #suche, .filters select` MUST have `font-size: max(1rem, 16px)` (prevents iOS Safari auto-zoom!).
- Timeframe chips (`#timeframe-chips`): `alle` („Alle Termine“), `woche` („Diese Woche“), `wochenende` („Wochenende“), `monat` („Diesen Monat“), `weihnachten` („Weihnachten“, matches Dec 24–26!).
- `data-search` on every `.event` includes German date tokens (`24.12.`, `24. dezember`) and seasonal keywords (`heiligabend`, `weihnachten` for Dec 24–26; `silvester` for Dec 31; `neujahr` for Jan 1) so searching `"Heiligabend"` matches all 8 Dec-24 services!
- Visible Print Button in `.calendar-heading`: `<button type="button" class="button button-outline print-button" data-print-page>Übersicht drucken</button>`.

### 5.5 Churches, Lebensstationen, Gemeindeleben & Kontakt Phase-3 Additions
- **4 Church pages:** Add `.church-facts` (3-item fact strip from `church["facts"]`) in `.visit` and add direct `Anfahrt auf OpenStreetMap öffnen` link inside `.visit-data` under „Anfahrt & Barrierefreiheit“.
- **`lebensstationen.html`:** Add `.emergency-box` inside `#seelsorge` with clickable TelefonSeelsorge links (`0800 111 0 111` / `0800 111 0 222`), clickable `tel:+4956513334690` in `#vermietung`, and `#patenschein` CTA -> `kontakt.html#bueros`.
- **`gemeindeleben.html`:**
  - Feature card `.music-lead-card` with `img/kantor-goellner.webp` (400×400) for Bezirkskantor Maximilian Göllner & Profilkantorin Juliane Baumann-Kremzow.
  - Choir cards show `rehearsal`, `contact`, clickable `tel:+49...` & `mailto:` when present in `ministries.json`.
  - 4 Kita cards show `.kita-tags` badges (`Krippe`, `Kita`, `Hort`), `places`, `lunch`, clickable `tel:+49...`, `mailto:` + `.copy-button`, and OpenStreetMap link.
  - Klinikseelsorge card features `img/raum-der-stille.webp` (640×420) and clickable `tel:+495651821315`.
- **`kontakt.html`:**
  - `#pfarraemter` includes **interactive Stadtteil-Finder** (`.district-finder` with buttons `Alle`, `Altstadt`, `Neustadt`, `Heuberg`, `Struth` using `data-district-filter="..."`) highlighting matching `.pastor-card[data-district="..."]`!
  - Each `.pastor-card` shows `.district-badge` (`Altstadt` etc.) and `.pastor-portraits` (circular portraits from `contacts.json` where available: Pfarramt 1, 2, 4).
  - `#standorte` SVG markers each contain `<circle class="map-hit" r="44" fill="transparent"/>` for ≥ 44 px mobile touch targets, PLUS `<div class="map-pills" role="group" aria-label="Standort direkt auswählen">` with 5 `<button type="button" class="chip map-pill" data-map-select="<id>" aria-pressed="...">1 Marktkirche</button>` synchronized with the SVG markers!
  - Visible `Übersicht drucken` button (`data-print-page`) in subhead/contact header.

### 5.6 New Local Pages
- `dist/impressum.html` – Local Impressum & Datenschutz page based on verified `ekeschwege.de` details with clear editorial notice for final parish review before go-live.
- `dist/404.html` – Friendly German 404 page (`Seite nicht gefunden`) with quick buttons to Start, Termine and Kontakt.
