from collections import Counter
from datetime import date, datetime
from html import escape
from itertools import groupby
import json
import os
from pathlib import Path
import re
from urllib.parse import quote, urlencode
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
SITE = "https://ekeschwege.de"
BASE_URL = os.environ.get("SITE_BASE_URL", "https://jxkxb30.github.io/ekeschwege-website/").rstrip("/") + "/"
ALLOW_INDEX = os.environ.get("ALLOW_INDEX") == "1"
CATEGORIES = ("Gottesdienst", "Kirchenmusik", "Kinder & Familie", "Gemeindeleben")
WEEKDAYS = ("Mo", "Di", "Mi", "Do", "Fr", "Sa", "So")
WEEKDAYS_FULL = ("Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag")
MONTHS = (
    "Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
    "September", "Oktober", "November", "Dezember",
)
MONTH_SHORT = ("Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez")
SEASONAL_KEYWORDS = {
    (12, 24): "heiligabend weihnachten christfest",
    (12, 25): "weihnachten feiertag",
    (12, 26): "weihnachten feiertag",
    (12, 31): "silvester jahreswechsel",
    (1, 1): "neujahr",
}
CHURCH_IMAGE_SIZES = {
    "marktkirche": (960, 639),
    "neustaedter-kirche": (920, 548),
    "kreuzkirche": (900, 542),
    "auferstehungskirche": (860, 645),
}
FONT_PRELOADS = (
    "plus-jakarta-sans-latin-wght-normal",
    "newsreader-latin-wght-normal",
    "newsreader-latin-wght-italic",
)
PRINT_BUTTON = '<button type="button" class="button button-outline print-button" data-print-page>Übersicht drucken</button>'
SPOTLIGHT_FIELDS = ("id", "title", "start_iso", "end_iso", "venue", "church_slug", "url", "excerpt")
AREA_LINKS = (
    ("kirchenmusik", "Kirchenmusik & Chöre"),
    ("kitas", "Kindertagesstätten"),
    ("forum", "Evangelisches Forum"),
    ("klinikseelsorge", "Klinikseelsorge"),
    ("jugend", "Kinder- & Jugendarbeit"),
    ("mediathek", "Mediathek"),
)
AREA_DESCRIPTIONS = {
    "kirchenmusik": "Chöre, Posaunenchor und Musikalische Vespern",
    "kitas": "Vier evangelische Kitas in Eschwege",
    "forum": "Vorträge und Gespräche zu Glauben und Gesellschaft",
    "klinikseelsorge": "Begleitung im Klinikum und Grüne Damen",
    "jugend": "Angebote für Kinder und Jugendliche bei WeMeetJu",
    "mediathek": "Gemeindebriefe, Formulare und Podcasts",
}


def load_data(name):
    return json.loads((ROOT / "data" / f"{name}.json").read_text(encoding="utf-8"))


def script_json(data):
    # Protect the raw JSON script body without encoding its JSON syntax.
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).translate({
        ord("<"): r"\u003c", ord(">"): r"\u003e", ord("&"): r"\u0026",
    })


def link(url, label, css=""):
    style = f' class="{css}"' if css else ""
    return f'<a{style} href="{escape(url)}">{escape(label)}</a>'


def text_list(items):
    return "".join(f"<li>{escape(item)}</li>" for item in items)


def paragraphs(*items):
    return "".join(f"<p>{escape(item)}</p>" for item in items if item)


def navigation(active):
    entries = (
        ("start", "index.html", "Start"),
        ("termine", "termine.html", "Termine"),
        ("kirchen", "index.html#kirchen", "Kirchen"),
        ("leben", "lebensstationen.html", "Für Sie da"),
        ("gemeinde", "gemeindeleben.html", "Gemeindeleben"),
        ("kontakt", "kontakt.html", "Kontakt"),
    )
    links = []
    for key, url, label in entries:
        current = ""
        if key == active:
            current = ' aria-current="true"' if key == "kirchen" else ' aria-current="page"'
        css = ' class="button button-outline nav-cta"' if key == "kontakt" else ""
        links.append(f'<a href="{url}"{css}{current}>{label}</a>')
    return f"""
    <header class="masthead">
      <div class="wrap bar">
        <a class="brand" href="index.html">
          <span class="brand-mark" aria-hidden="true"></span>
          <span>Evangelische Kirche<span class="brand-town"> in Eschwege</span></span>
        </a>
        <div class="header-tools">
          <button id="font-size-toggle" class="font-toggle" type="button" aria-pressed="false" aria-label="A+ Größere Schrift" title="Größere Schrift ein- oder ausschalten">A+</button>
          <button id="nav-toggle" class="menu-button" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Menü öffnen">Menü</button>
        </div>
        <nav id="site-nav" aria-label="Hauptnavigation">{''.join(links)}</nav>
      </div>
    </header>"""


def page(filename, title, description, active, body, *, structured_data=None):
    full_title = "Evangelische Kirche in Eschwege"
    if title:
        full_title = f"{title} · {full_title}"
    robots = "index, follow" if ALLOW_INDEX else "noindex, nofollow"
    preloads = "\n  ".join(
        f'<link rel="preload" href="fonts/{font}.woff2" as="font" type="font/woff2" crossorigin>'
        for font in FONT_PRELOADS
    )
    metadata = (
        f'<script type="application/ld+json">{script_json({"@context": "https://schema.org", **structured_data})}</script>'
        if structured_data else ""
    )
    return f"""<!doctype html>
<html lang="de">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="{robots}">
  <meta name="description" content="{escape(description)}">
  <meta name="theme-color" content="#17271f">
  <title>{escape(full_title)}</title>
  <script>document.documentElement.classList.add("js");try{{if(localStorage.getItem("ekeschwege_font_large")==="true")document.documentElement.classList.add("font-large");}}catch{{}}</script>
  {preloads}
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="apple-touch-icon.png">
  <link rel="manifest" href="manifest.webmanifest">
  <meta property="og:title" content="{escape(full_title)}">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="de_DE">
  <meta property="og:url" content="{escape(BASE_URL + filename)}">
  <meta property="og:image" content="{escape(BASE_URL)}img/og-eschwege.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  {metadata}
  <link rel="stylesheet" href="style.css">
  <script src="site.js" defer></script>
</head>
<body>
  <a class="skip" href="#inhalt">Zum Inhalt springen</a>
  <div id="live-status" class="sr-only" role="status" aria-live="polite"></div>
  {navigation(active)}
  <main id="inhalt" tabindex="-1">
    {body}
  </main>
  <footer class="footer">
    <div class="wrap footer-grid">
      <p>Evangelische Kirchengemeinde Eschwege</p>
      <nav aria-label="Schnellzugriff">
        <a href="termine.html">Termine</a>
        <a href="index.html#kirchen">Kirchen</a>
        <a href="kontakt.html">Kontakt &amp; Pfarrämter</a>
      </nav>
      <nav aria-label="Rechtliches und Quellen">
        <a href="impressum.html">Impressum &amp; Datenschutz</a>
        <a href="bildnachweise.html">Bildnachweise</a>
      </nav>
    </div>
    <button id="back-to-top" class="back-to-top" type="button" aria-label="Nach oben scrollen">↑ Nach oben</button>
  </footer>
</body>
</html>
"""


def subhead(title, description, *, printable=False):
    return f"""
<section class="wrap subhead">
  <h1>{escape(title)}</h1>
  <p>{escape(description)}</p>
  {PRINT_BUTTON if printable else ""}
</section>"""


def jump_links(items):
    links = "".join(link(f"#{key}", label) for key, label in items)
    return f'<nav class="wrap anchor-pills" aria-label="Auf dieser Seite">{links}</nav>'


def church_image(church, *, hero=False, lazy=False):
    load = 'fetchpriority="high"' if hero else 'decoding="async"'
    if lazy:
        load += ' loading="lazy"'
    default_width, default_height = CHURCH_IMAGE_SIZES[church["slug"]]
    width = church.get("image_width") or default_width
    height = church.get("image_height") or default_height
    alt = church["image_alt"] if hero else ""
    hidden = "" if hero else ' aria-hidden="true"'
    return (
        f'<img src="img/{escape(church["image"])}.webp" width="{width}" height="{height}" alt="{escape(alt)}"'
        f' style="object-position: {escape(church["image_position"])}" {load}{hidden}>'
    )


def hero_image(church):
    return f"""
  <div class="hero-visual">
    <figure class="hero-image">
      {church_image(church, hero=True)}
      <figcaption>{escape(church["image_caption"])}</figcaption>
    </figure>
  </div>"""


def church_card(church, *, event_count=None):
    url = escape(church["filename"])
    badge = ""
    if event_count is not None:
        unit = "Termin" if event_count == 1 else "Termine"
        badge = f'<span class="church-badge">{event_count} {unit}</span>'
    cta = '<span class="text-link church-cta" aria-hidden="true">Kirche entdecken</span>' if event_count is not None else ""
    return f"""
    <article class="church">
      <a href="{url}" class="church-photo" tabindex="-1" aria-hidden="true">{church_image(church, lazy=event_count is None)}</a>
      <div class="church-details">
        <h3>{link(church["filename"], church["name"])}</h3>
        <p>{escape(church["street"])} · {escape(church["district"])}</p>
        <p>{escape(church["tagline"])}</p>
        {badge}
        {cta}
      </div>
    </article>"""


def ics_button(event, button_id=""):
    id_attr = f' id="{button_id}"' if button_id else ""
    if not event:
        return f'<button{id_attr} class="ics-button" type="button" hidden>In den Kalender</button>'
    label = (
        "Nächsten Gottesdienst in den Kalender übernehmen" if button_id
        else f'{event["title"]} in den Kalender übernehmen'
    )
    fields = {
        "id": str(event["id"]),
        "title": event["title"],
        "start": event["start_iso"],
        "end": event["end_iso"],
        "venue": event["venue"],
        "url": event["url"],
        "description": event.get("excerpt", ""),
    }
    attrs = " ".join(f'data-ics-{name}="{escape(value)}"' for name, value in fields.items())
    return f'<button{id_attr} class="ics-button" type="button" aria-label="{escape(label)}" {attrs}>In den Kalender</button>'


def date_label(day):
    return f"{day.day}. {MONTHS[day.month - 1]} {day.year}"


def event_share_url(event):
    return f'termine.html#termin-{quote(str(event["id"]), safe="")}'


def share_button(event, button_id=""):
    id_attr = f' id="{button_id}"' if button_id else ""
    if not event:
        return f'<button{id_attr} class="share-button" type="button" hidden>Teilen</button>'
    day = event.get("date_label") or date_label(date.fromisoformat(event["date"]))
    time = event.get("time_label") or f'{event["start_time"]} Uhr'
    details = " · ".join(filter(None, (day, time, event["venue"])))
    title = escape(event["title"])
    return (
        f'<button{id_attr} class="share-button" type="button" aria-label="{title} teilen"'
        f' data-share-title="{title}" data-share-text="{escape(details)}"'
        f' data-share-url="{escape(event_share_url(event))}">Teilen</button>'
    )


def event_row(event, *, show_excerpt=False, anchor=False, css=""):
    day = date.fromisoformat(event["date"])
    excerpt = event.get("excerpt", "")
    search = " ".join((
        event["title"], event["raw_title"], event["venue"], event["category"], excerpt,
        day.strftime("%d.%m."), date_label(day), WEEKDAYS_FULL[day.weekday()],
        SEASONAL_KEYWORDS.get((day.month, day.day), ""),
    )).strip()
    event_id = escape(str(event["id"]))
    anchor_attr = f' id="termin-{event_id}"' if anchor else ""
    category = escape(event["category"])
    venue = escape(event["venue"])
    start = escape(event["start_iso"])
    time = escape(event["start_time"])
    description = f'<p class="event-excerpt">{escape(excerpt)}</p>' if show_excerpt and excerpt else ""
    return f"""
    <li class="event{css}"{anchor_attr} data-category="{category}" data-venue="{venue}"
        data-church="{escape(event["church_slug"])}" data-date="{day.isoformat()}" data-start="{start}" data-search="{escape(search.lower())}">
      <time class="date" datetime="{day.isoformat()}" aria-label="{date_label(day)}">
        <strong>{day.day:02}</strong><span>{WEEKDAYS[day.weekday()]}, {MONTH_SHORT[day.month - 1]}</span>
      </time>
      <div class="event-content">
        <p class="event-category">{category}</p>
        <h3><button type="button" class="event-trigger" data-open-event="{event_id}">{escape(event["title"])}</button></h3>
        <p class="event-meta"><time datetime="{start}">{time} Uhr</time> <span aria-hidden="true">·</span> {venue}</p>
        {description}
      </div>
      <div class="event-actions">{ics_button(event)}{share_button(event)}</div>
    </li>"""


def events_list(events, *, show_excerpt=False, anchor=False):
    rows = "".join(event_row(event, show_excerpt=show_excerpt, anchor=anchor) for event in events)
    return f'<ol class="events">{rows}</ol>'


def detail_modal(events, churches, *, posts=None):
    event_details = {}
    for event in events:
        church = churches.get(event["church_slug"], {})
        event_details[str(event["id"])] = {
            "id": event["id"],
            "title": event["title"],
            "date_label": date_label(date.fromisoformat(event["date"])),
            "time_label": f'{event["start_time"]} Uhr',
            "end_time": event["end_time"],
            "venue": event["venue"],
            "church_slug": event["church_slug"],
            "church_url": church.get("filename", ""),
            "map_url": church.get("map_url", ""),
            "category": event["category"],
            "description": event.get("description") or event["excerpt"],
            "start_iso": event["start_iso"],
            "end_iso": event["end_iso"],
            "share_url": event_share_url(event),
            "source_url": event["url"],
        }
    post_script = ""
    if posts is not None:
        post_details = {
            str(post["id"]): {
                "id": post["id"], "title": post["title"], "date_label": post["date_label"],
                "category": post["category"], "body": post.get("body") or post["excerpt"],
                "source_url": post["url"],
            }
            for post in posts
        }
        post_script = f'<script id="posts-detail-data" type="application/json">{script_json(post_details)}</script>'
    return f"""
<dialog id="detail-modal" class="detail-modal" aria-labelledby="detail-modal-title">
  <div class="detail-modal-inner">
    <header class="detail-modal-head">
      <p class="eyebrow" id="detail-modal-eyebrow"></p>
      <h2 id="detail-modal-title">Details</h2>
      <button type="button" class="modal-close" data-close-modal aria-label="Dialog schließen">Schließen</button>
    </header>
    <div id="detail-modal-meta"></div>
    <div id="detail-modal-body"></div>
    <div id="detail-modal-actions"></div>
  </div>
</dialog>
<script id="events-detail-data" type="application/json">{script_json(event_details)}</script>
{post_script}"""


def next_service(services, churches):
    upcoming = []
    for service in services:
        church = churches.get(service["church_slug"])
        church_url = f'{church["filename"]}#kirchentermine' if church else "termine.html?art=Gottesdienst"
        upcoming.append({
            **{key: service[key] for key in SPOTLIGHT_FIELDS},
            "date_label": date_label(date.fromisoformat(service["date"])),
            "time_label": f'{service["start_time"]} Uhr',
            "church_url": church_url,
            "share_url": event_share_url(service),
        })
    event = upcoming[0] if upcoming else None
    if event:
        start = escape(event["start_iso"])
        day = f'<time id="next-service-date" datetime="{start}">{escape(event["date_label"])}</time>'
        time = f'<time id="next-service-time" datetime="{start}">{escape(event["time_label"])}</time>'
        title = escape(event["title"])
        venue = escape(event["venue"])
        url = event["church_url"]
        detail_visibility = ""
    else:
        day = '<span id="next-service-date"></span>'
        time = '<span id="next-service-time"></span>'
        venue = ""
        title = "Aktuell ist kein weiterer Gottesdienst eingetragen."
        url = "termine.html?art=Gottesdienst"
        detail_visibility = " hidden"
    church = churches.get(event["church_slug"]) if event else None
    directions_url = f'{church["filename"]}#visit-title' if church else ""
    directions_hidden = "" if directions_url else " hidden"

    return f"""
<section class="spotlight-band" aria-labelledby="spotlight-title">
  <div class="wrap">
    <article id="next-service" class="next-service-card" data-next-service>
      <div class="next-service-copy">
        <h2 class="eyebrow" id="spotlight-title">Nächster Gottesdienst</h2>
        <h3 id="next-service-title">{title}</h3>
        <p class="next-service-meta"{detail_visibility}>
          {day} <span aria-hidden="true">·</span> {time}
          <span aria-hidden="true">·</span> <span id="next-service-venue">{venue}</span>
        </p>
      </div>
      <div class="next-service-actions">
        <a id="next-service-link" class="text-link" href="{escape(url)}">Termine ansehen</a>
        <a id="next-service-directions" class="text-link" href="{escape(directions_url or 'kontakt.html#standorte')}"{directions_hidden}>Anfahrt zur Kirche</a>
        {ics_button(event, "next-service-ics")}
        {share_button(event, "next-service-share")}
      </div>
    </article>
    <script id="next-services-data" type="application/json">{script_json(upcoming)}</script>
  </div>
</section>"""


def christmas_band(events):
    rows = "".join(event_row(event, css=" christmas-item") for event in events)
    listing = f'<ol class="events christmas-grid">{rows}</ol>' if rows else ""
    return f"""
<section class="christmas-band" aria-labelledby="christmas-title">
  <div class="wrap">
    <h2 id="christmas-title">Heiligabend &amp; Weihnachten in Eschwege</h2>
    {listing}
    <a class="button button-outline" href="termine.html?zeit=weihnachten">Alle Weihnachtstermine im Kalender</a>
  </div>
</section>"""


def phone_link(phone, phone_href="", css=""):
    dialing = re.sub(r"[^+0-9]", "", str(phone_href or phone))
    if dialing.startswith("0049"):
        dialing = "+" + dialing[2:]
    elif dialing.startswith("0"):
        dialing = "+49" + dialing[1:]
    if not re.fullmatch(r"\+49[1-9][0-9]+", dialing):
        return ""
    return link(f"tel:{dialing}", phone or dialing, css)


def office_address(office, *, allow_copy=False):
    lines = [escape(office[key]) for key in ("location", "pastor", "address") if office.get(key)]
    phone = phone_link(office.get("phone", ""), office.get("phone_href", ""))
    if phone:
        lines.append(phone)
    email = office.get("email")
    if email:
        email_line = link(f"mailto:{email}", email)
        if allow_copy:
            address = escape(email)
            email_line += (
                f' <button type="button" class="copy-button" data-copy-text="{address}"'
                f' aria-label="E-Mail-Adresse {address} kopieren">Kopieren</button>'
            )
        lines.append(email_line)
    return f'<address>{"<br>".join(lines)}</address>'


def office_card(office, heading="h3", *, brief=False, allow_copy=False):
    if brief:
        details = paragraphs(office.get("hours", ""))
        action = link("kontakt.html", f'{office["title"]} auf der Kontaktseite', "text-link")
    else:
        details = paragraphs(office.get("hours", ""), office["responsibilities"], office.get("fallback_note"))
        if office.get("management"):
            details += paragraphs(f'Leitung {office["management"]}')
        if office.get("staff"):
            details += paragraphs(f'Sekretariat {office["staff"]}')
        action = link(office["map_url"], "Standort auf OpenStreetMap öffnen", "text-link")
    return f"""
    <article class="info-card">
      <{heading}>{escape(office["title"])}</{heading}>
      {office_address(office, allow_copy=allow_copy)}
      {details}
      {action}
    </article>"""


def news_card(post):
    return f"""
    <article class="news-card">
      <p class="eyebrow">{escape(post["category"])}</p>
      <time class="news-date" datetime="{escape(post["date"])}">{escape(post["date_label"])}</time>
      <h3><button type="button" class="news-trigger" data-open-post="{escape(str(post["id"]))}">{escape(post["title"])}</button></h3>
      {paragraphs(post["excerpt"])}
      <span class="text-link" aria-hidden="true">Beitrag lesen</span>
    </article>"""


def home(churches, contacts, life_events, posts, events, now):
    market = churches["marktkirche"]
    upcoming = [event for event in events if datetime.fromisoformat(event["start_iso"]) >= now]
    services = [
        event for event in upcoming
        if event["category"] == "Gottesdienst" and datetime.fromisoformat(event["start_iso"]) > now
    ]
    week_events = upcoming[:6]
    week = events_list(week_events) if week_events else "<p>Aktuell sind keine weiteren Termine eingetragen.</p>"
    christmas_events = [event for event in events if event["date"][5:] in ("12-24", "12-25", "12-26")]
    christmas_eve = sorted(
        (event for event in christmas_events if event["date"].endswith("-12-24") and event["category"] == "Gottesdienst"),
        key=lambda event: (event["start_iso"], event["venue"]),
    )
    church_counts = Counter(event["church_slug"] for event in events)
    church_cards = "".join(
        church_card(church, event_count=church_counts[slug]) for slug, church in churches.items()
    )
    motto = contacts["leitbild"]
    life_links = []
    for item in sorted(life_events, key=lambda item: item["id"] == "vermietung"):
        wide = " life-preview-wide" if item["id"] == "vermietung" else ""
        life_links.append(
            f'<a class="life-preview-card{wide}" href="lebensstationen.html#{escape(item["id"])}">'
            f'<strong>{escape(item["title"])}</strong><span>{escape(item["eyebrow"])}</span></a>'
        )
    community_links = "".join(
        f'<a href="gemeindeleben.html#{key}"><strong>{escape(label)}</strong>'
        f'<span>{escape(AREA_DESCRIPTIONS[key])}</span></a>'
        for key, label in AREA_LINKS
    )
    latest_posts = sorted(posts, key=lambda post: post["date"], reverse=True)[:3]
    parish_areas = ", ".join(churches[office["church_slug"]]["short_name"] for office in contacts["pfarraemter"])
    return f"""
<section class="wrap hero" aria-labelledby="welcome">
  <div class="hero-copy">
    <p class="eyebrow">Evangelische Kirchengemeinde</p>
    <h1 id="welcome">Kirche mitten<br> in <em>Eschwege.</em></h1>
    <p class="hero-summary">Wir feiern Gottesdienste, machen Musik und bringen Menschen zusammen. Entdecken Sie, was in unserer Gemeinde los ist.</p>
    <div class="actions">
      <a class="button button-dark" href="termine.html?art=Gottesdienst">Gottesdienste finden</a>
      <a class="button button-outline" href="kontakt.html">Kontakt &amp; Pfarrämter</a>
    </div>
  </div>
  {hero_image(market)}
</section>
{next_service(services, churches)}
{christmas_band(christmas_eve) if christmas_events else ""}
<section class="week" aria-labelledby="week-title">
  <div class="wrap week-layout">
    <div class="week-intro">
      <h2 id="week-title">Diese Woche in Eschwege</h2>
      <a class="button button-light" href="termine.html">Alle Termine ansehen</a>
    </div>
    {week}
  </div>
</section>
<section id="kirchen" class="section wrap" aria-labelledby="kirchen-title">
  <div class="section-header"><h2 id="kirchen-title">Unsere vier Kirchen</h2></div>
  <div class="church-grid">{church_cards}</div>
</section>
<section class="motto-band" aria-labelledby="motto-title">
  <div class="section wrap">
    <p class="eyebrow">Unser Leitbild</p>
    <h2 id="motto-title">{escape(motto["motto"])}</h2>
    {paragraphs(motto["fusion_note"], motto["intro"])}
    <ul class="motto-pillars">{text_list(motto["pillars"])}</ul>
  </div>
</section>
<section class="section wrap life-preview" aria-labelledby="life-title">
  <div class="section-header"><h2 id="life-title">Für besondere Momente</h2></div>
  <div class="life-grid">{''.join(life_links)}</div>
</section>
<section id="gemeindeleben" class="community" aria-labelledby="community-title">
  <div class="wrap section community-grid">
    <div><h2 id="community-title">Gemeindeleben</h2>
      <p>Hier können Sie mitsingen, Menschen begegnen und sich im Alltag Unterstützung holen.</p>
    </div>
    <div class="community-links">{community_links}</div>
  </div>
</section>
<section class="section wrap news-section" aria-labelledby="news-title">
  <div class="section-header"><h2 id="news-title">Aktuelles aus der Gemeinde</h2></div>
  <div class="news-grid">{''.join(map(news_card, latest_posts))}</div>
  <p class="section-more"><a class="text-link" href="{SITE}/aktuelles/">Alle Beiträge auf ekeschwege.de</a></p>
</section>
<section id="kontakt" class="section wrap" aria-labelledby="kontakt-title">
  <div class="section-header"><h2 id="kontakt-title">Kontakt</h2></div>
  <div class="contact-grid">
    {office_card(contacts["gemeindebuero"], brief=True)}
    {office_card(contacts["kirchenbuero_ost"], brief=True, allow_copy=True)}
    <article class="info-card">
      <h3>Pfarrämter</h3>
      <p>Für die Seelsorgebezirke {escape(parish_areas)}.</p>
      <a class="text-link" href="kontakt.html#pfarraemter">Alle vier Pfarrämter ansehen</a>
    </article>
  </div>
</section>
{detail_modal([*christmas_eve, *week_events], churches, posts=latest_posts)}"""


def filter_chips(items, attribute, *, counts=None):
    chips = []
    for index, (value, label) in enumerate(items):
        badge = f' <span class="chip-count">{counts[value]}</span>' if counts is not None else ""
        chips.append(
            f'<button type="button" class="chip" data-filter-{attribute}="{escape(value)}" '
            f'aria-pressed="{str(index == 0).lower()}">{escape(label)}{badge}</button>'
        )
    return "".join(chips)


def calendar(events, churches):
    venues = {event["venue"] for event in events if event["venue"]}
    venues.update(church["venue_filter"] for church in churches.values())
    options = "".join(f'<option value="{escape(venue)}">{escape(venue)}</option>' for venue in sorted(venues))
    categories = [("", "Alle"), *((item, item) for item in CATEGORIES)]
    counts = Counter(event["category"] for event in events)
    counts[""] = len(events)
    timeframes = (
        ("alle", "Alle Termine"), ("woche", "Diese Woche"), ("wochenende", "Wochenende"),
        ("monat", "Diesen Monat"), ("weihnachten", "Weihnachten"),
    )
    months = []
    for month, month_events in groupby(events, key=lambda event: event["date"][:7]):
        year, month_number = month.split("-")
        heading = f"{MONTHS[int(month_number) - 1]} {year}"
        months.append(f"""
    <section class="month-group" data-month="{month}" aria-labelledby="month-{month}">
      <h3 class="month-heading" id="month-{month}">{heading}</h3>
      {events_list(month_events, show_excerpt=True, anchor=True)}
    </section>""")
    return f"""
{subhead("Termine in Eschwege", "Gottesdienste, Kirchenmusik und Gemeindeleben. Filtern Sie nach Terminart, Zeitraum oder Ort.")}
<section class="section wrap calendar" aria-label="Terminübersicht">
  <form class="filters" id="event-filters" aria-label="Termine filtern">
    <div class="chip-group" role="group" aria-label="Terminart" id="category-chips">{filter_chips(categories, "category", counts=counts)}</div>
    <div class="chip-group" role="group" aria-label="Zeitraum" id="timeframe-chips">{filter_chips(timeframes, "time")}</div>
    <div class="filter-row">
      <label for="ort">Ort
        <select id="ort" name="ort"><option value="">Alle Orte</option>{options}</select>
      </label>
      <label for="suche">Suche
        <input id="suche" name="q" type="search" placeholder="z. B. Orgel, Krippenspiel, Trauer …">
      </label>
      <button class="button button-outline" type="reset" id="filter-reset">Filter zurücksetzen</button>
    </div>
  </form>
  <div class="calendar-heading"><h2>Terminübersicht</h2><p id="event-status" role="status" aria-live="polite"></p>{PRINT_BUTTON}</div>
  <div id="event-results" class="month-groups">{''.join(months)}</div>
  <div id="event-empty" class="empty" hidden>
    <p>Für diese Auswahl gibt es keine Termine.</p>
    <button type="button" class="button button-outline" data-reset-filters>Alle Termine anzeigen</button>
  </div>
  <p class="source-note">Die Termine stammen aus dem <a href="{SITE}/veranstaltungen/">Veranstaltungskalender der Kirchengemeinde</a>.</p>
</section>
{detail_modal(events, churches)}"""


def church_facts(facts):
    rows = []
    for fact in facts:
        if isinstance(fact, dict):
            label, value = fact.get("label", ""), fact.get("value", "")
            rows.append(f"<li><strong>{escape(label)}</strong> <span>{escape(str(value))}</span></li>")
        else:
            rows.append(f"<li>{escape(fact)}</li>")
    return f'<ul class="church-facts">{"".join(rows)}</ul>' if rows else ""


def church_detail(church, churches, events):
    name = escape(church["name"])
    short_name = escape(church["short_name"])
    related_events = [event for event in events if event["church_slug"] == church["slug"]]
    calendar_link = "termine.html?" + urlencode({"ort": church["venue_filter"]})
    if related_events:
        listing = events_list(related_events, show_excerpt=True)
        calendar_label = "Diese Kirche im Kalender anzeigen"
    else:
        listing = "<p>Für diese Kirche sind aktuell keine Termine eingetragen. Im Kalender finden Sie Veranstaltungen an anderen Orten.</p>"
        calendar_link = "termine.html"
        calendar_label = "Alle Termine ansehen"
    parish = church["parish_office"]
    facts = church.get("facts")
    highlights = f'<ul class="highlight-list">{text_list(church["highlights"])}</ul>' if facts else ""
    extra = church.get("extra_link")
    more_link = link(extra["url"], extra["label"], "text-link") if extra else ""
    other_cards = "".join(church_card(item) for item in churches.values() if item is not church)
    return f"""
<nav class="wrap breadcrumb" aria-label="Brotkrümelnavigation">
  <a href="index.html">Start</a> <span aria-hidden="true">/</span>
  <a href="index.html#kirchen">Kirchen</a> <span aria-hidden="true">/</span>
  <span aria-current="page">{name}</span>
</nav>
<section class="wrap hero church-hero">
  <div class="hero-copy">
    <p class="eyebrow">{escape(church["district"])}</p>
    <h1>{name}</h1>
    <p class="hero-summary">{escape(church["tagline"])}</p>
    <div class="actions">
      <a class="button button-dark" href="#kirchentermine">Termine an dieser Kirche</a>
      {link(church["map_url"], "Anfahrt öffnen", "button button-outline")}
    </div>
  </div>
  {hero_image(church)}
</section>
<section class="visit" aria-labelledby="visit-title">
  <div class="section wrap visit-layout">
    <div>
      <h2 id="visit-title">Zu Besuch</h2>
      <p>{escape(church["summary"])}</p>
      {church_facts(facts or church["highlights"])}
      {highlights}
      {more_link}
    </div>
    <div class="visit-data">
      <h3>Adresse &amp; Öffnungszeiten</h3>
      {paragraphs(church["address"], church["opening_hours"])}
      <h3>Anfahrt &amp; Barrierefreiheit</h3>
      {paragraphs(church["directions"], church["accessibility"])}
      {link(church["map_url"], "Anfahrt auf OpenStreetMap öffnen", "text-link")}
      <h3>{escape(parish["label"])}</h3>
      {office_address(parish, allow_copy=True)}
    </div>
  </div>
</section>
<section id="kirchentermine" class="section wrap calendar" aria-labelledby="church-events-title">
  <div class="section-header"><h2 id="church-events-title">Termine · {short_name}</h2></div>
  {listing}
  {link(calendar_link, calendar_label, "button button-outline")}
</section>
<section class="section wrap other-churches" aria-labelledby="other-churches-title">
  <div class="section-header"><h2 id="other-churches-title">Die anderen Kirchen</h2></div>
  <div class="church-grid">{other_cards}</div>
</section>
{detail_modal(related_events, churches)}"""


def life_section(item):
    item_id = item["id"]
    emergency = ""
    phone = ""
    if item_id == "seelsorge":
        contact = item.get("emergency_contact") or {}
        label = contact.get("title", "TelefonSeelsorge")
        numbers = contact.get("numbers") or [{"label": "0800 111 0 111"}, {"label": "0800 111 0 222"}]
        links = "".join(f'<li>{phone_link(number["label"], number.get("href", ""))}</li>' for number in numbers)
        emergency = f"""
    <aside class="emergency-box" aria-label="{escape(label)}">
      <h3>{escape(label)}</h3>
      {paragraphs(contact.get("text"))}
      <ul>{links}</ul>
    </aside>"""
    elif item_id == "vermietung":
        phone = phone_link(item.get("contact_phone") or "05651 3334690", item.get("contact_phone_href", ""))
    action_href = "kontakt.html#bueros" if item_id == "patenschein" else item["action_href"]
    return f"""
  <article id="{escape(item_id)}" class="life-card">
    <p class="eyebrow">{escape(item["eyebrow"])}</p>
    <h2>{escape(item["title"])}</h2>
    <p>{escape(item["summary"])}</p>
    <ol class="step-list">{text_list(item["steps"])}</ol>
    <div class="life-contact">
      <p><strong>{escape(item["contact_label"])}</strong></p>
      {paragraphs(item["contact_hint"])}
      {f"<p>{phone}</p>" if phone else ""}
      {link(action_href, item["action_label"], "button button-outline")}
    </div>
    {emergency}
  </article>"""


def life_page(items):
    return f"""
{subhead("Für Sie da · Lebensstationen & Anliegen", "Hier finden Sie die nächsten Schritte und den passenden Kontakt, wenn Sie ein Fest vorbereiten oder in einer schwierigen Zeit ein Gespräch suchen.")}
{jump_links((item["id"], item["title"]) for item in items)}
<div class="section wrap life-detail-list">{''.join(map(life_section, items))}</div>"""


def lazy_image(image, default_src, default_alt, width, height):
    filename = Path(image.get("src") or default_src).name
    alt = image.get("alt") or default_alt
    return (
        f'<img src="img/{escape(filename)}" alt="{escape(alt)}"'
        f' width="{width}" height="{height}" loading="lazy" decoding="async">'
    )


def ministry_cards(items, *, kitas=False):
    cards = []
    for item in items:
        contact = item.get("contact", "")
        address = item.get("address", "")
        details = ""
        if contact or address or item.get("phone") or item.get("phone_href") or item.get("email"):
            details = office_address({**item, "pastor": contact}, allow_copy=kitas)
        tags = ""
        map_link = ""
        if kitas:
            labels = item.get("tags") or [
                label for label in ("Krippe", "Kita", "Hort") if label in item["summary"]
            ]
            if labels:
                badges = "".join(f'<li class="kita-tag">{escape(label)}</li>' for label in labels)
                tags = f'<ul class="kita-tags">{badges}</ul>'
            if address:
                map_url = item.get("map_url") or "https://www.openstreetmap.org/search?" + urlencode({"query": address})
                map_link = link(map_url, "Anfahrt auf OpenStreetMap öffnen", "text-link")
        places = item.get("places")
        places_label = f"{places} Betreuungsplätze" if type(places) is int else places
        rehearsal = item.get("rehearsal")
        music_meta = (
            f'<dl class="music-meta"><dt>Probe</dt><dd>{escape(rehearsal)}</dd></dl>' if rehearsal else ""
        )
        cards.append(f"""
      <article class="info-card">
        <h3>{link(item["url"], item["name"])}</h3>
        {tags}
        {paragraphs(item["summary"], places_label, item.get("lunch"))}
        {music_meta}
        {details}
        {map_link}
      </article>""")
    return "".join(cards)


def community_page(ministries):
    music, kitas = ministries["kirchenmusik"], ministries["kitas"]
    lead_image = lazy_image(music.get("lead_portrait") or {}, "kantor-goellner.webp", "Bezirkskantor Maximilian Göllner", 400, 400)
    details = []
    for key in ("forum", "klinikseelsorge", "jugend"):
        item = ministries[key]
        contact = link(item["contact_url"], "Kontakt zum Evangelischen Forum", "text-link") if item.get("contact_url") else ""
        chapel = ""
        if key == "klinikseelsorge":
            image = lazy_image(item.get("image") or {}, "raum-der-stille.webp", "Raum der Stille im Klinikum Eschwege", 640, 420)
            phone = phone_link(item.get("phone") or "05651 821315", item.get("phone_href", ""))
            devotions = item.get("devotions", [])
            times = f'<ul>{text_list(devotions)}</ul>' if devotions else ""
            chapel = f"""
    <div class="stille-card">
      {image}
      <div>
        <h3>Raum der Stille</h3>
        {times}
        <p>{phone}</p>
      </div>
    </div>"""
        details.append(f"""
  <section id="{key}" class="ministry-section">
    <h2>{escape(item["title"])}</h2>
    <p>{escape(item["summary"])}</p>
    {chapel}
    {link(item["url"], f'{item["title"]} auf der Website', "text-link")}
    {contact}
  </section>""")
    items = [
        (key, ministries[key]["title"] if key != "mediathek" else label)
        for key, label in AREA_LINKS
    ]
    return f"""
{subhead("Gemeindeleben & Arbeitsbereiche", "Entdecken Sie die Angebote in Eschwege von Chören und Kitas bis zur Klinikseelsorge und finden Sie die Menschen, die sie gestalten.")}
{jump_links(items)}
<div class="wrap">
  <section id="kirchenmusik" class="ministry-section">
    <h2>{escape(music["title"])}</h2>
    {paragraphs(music["intro"])}
    <div class="music-lead-card">
      {lead_image}
      <div><h3>Kirchenmusikalische Leitung</h3>{paragraphs(music["lead"])}</div>
    </div>
    <div class="music-grid">{ministry_cards(music["groups"])}</div>
  </section>
  <section id="kitas" class="ministry-section">
    <h2>{escape(kitas["title"])}</h2>
    <p>{escape(kitas["intro"])}</p>
    <div class="kita-grid">{ministry_cards(kitas["items"], kitas=True)}</div>
  </section>
  {''.join(details)}
  <section id="mediathek" class="ministry-section">
    <h2>Mediathek</h2>
    <div class="media-grid">{ministry_cards(ministries["mediathek"])}</div>
  </section>
</div>"""


def location_map(churches, office):
    # Hand-drawn orientation diagram, with exaggerated spacing between the city-center locations.
    positions = (
        ("marktkirche", 572, 151),
        ("neustaedter-kirche", 489, 285),
        ("auferstehungskirche", 82, 264),
        ("kreuzkirche", 226, 146),
        ("gemeindehaus", 406, 216),
    )
    spots = []
    pins = []
    pills = []
    legend = []
    for number, (slug, x, y) in enumerate(positions, 1):
        if slug == "gemeindehaus":
            spot = {
                "id": slug,
                "number": number,
                "title": office["location"],
                "subtitle": office["title"],
                "address": office["address"],
                "hours_or_note": office["hours"],
                "phone": office["phone"],
                "phone_href": office["phone_href"],
                "detail_url": "#bueros",
                "detail_label": "Zum Gemeindebüro",
                "map_url": office["map_url"],
            }
            label, detail = spot["title"], spot["address"]
        else:
            church = churches[slug]
            parish = church["parish_office"]
            spot = {
                "id": slug,
                "number": number,
                "title": church["name"],
                "subtitle": church["district"],
                "address": church["address"],
                "hours_or_note": church["opening_hours"],
                "phone": parish["phone"],
                "phone_href": parish["phone_href"],
                "detail_url": church["filename"],
                "detail_label": "Kirche entdecken",
                "map_url": church["map_url"],
            }
            label, detail = spot["subtitle"], spot["title"]
            if slug == "kreuzkirche":
                label, detail = detail, label
        spots.append(spot)
        active = " is-active" if number == 1 else ""
        pressed = "true" if number == 1 else "false"
        pins.append(f"""
      <g class="map-spot{active}" role="button" tabindex="0" data-map-spot="{spot["id"]}"
          aria-pressed="{pressed}" aria-label="Standort {number}: {escape(spot["title"])} auswählen"
          transform="translate({x} {y})">
        <circle class="map-hit" r="44" fill="transparent"/>
        <circle r="13" fill="#284c3c" stroke="#fffaf0" stroke-width="2"/>
        <text y="5" text-anchor="middle" fill="#fffaf0" font-size="14">{number}</text>
        <text x="19" y="6" fill="#20372c" font-size="16">{escape(label)}</text>
      </g>""")
        pill_label = churches[slug]["short_name"] if slug in churches else spot["title"]
        pills.append(
            f'<button type="button" class="chip map-pill" data-map-select="{slug}"'
            f' aria-pressed="{pressed}">{number} {escape(pill_label)}</button>'
        )
        legend.append(f'<li>{link(spot["map_url"], f"{label} · {detail} auf OpenStreetMap")}</li>')
    first = spots[0]
    phone = phone_link(first["phone"], first["phone_href"], "text-link")
    return f"""
  <figure class="map-card">
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 330" role="group"
        aria-labelledby="map-title map-desc" style="display: block; width: 100%; height: auto">
      <title id="map-title">Übersicht der kirchlichen Standorte in Eschwege</title>
      <desc id="map-desc">Schematische Darstellung der Werra und fünf nummerierter Standorte. Die Legende unterhalb der Karte nennt die Standorte und verlinkt auf OpenStreetMap.</desc>
      <rect width="720" height="330" rx="18" fill="#f3ebdc"/>
      <path d="M10 255Q120 222 173 208T337 165T510 141T708 97M131 325Q161 278 279 274T466 233T707 223"
            fill="none" stroke="#e6d9c2" stroke-width="17" stroke-linecap="round"/>
      <path d="M7 56C83 94 143 84 229 66S382 75 440 50S548 27 611 53S679 82 712 59"
            fill="none" stroke="#a8d1d8" stroke-width="28" stroke-linecap="round"/>
      <text x="293" y="57" fill="#25495b" font-size="17" font-style="italic">Werra</text>
      <g font-family="system-ui, sans-serif" font-weight="650">{''.join(pins)}</g>
    </svg>
    <div class="map-pills" role="group" aria-label="Standort direkt auswählen">{''.join(pills)}</div>
    <div id="map-detail" class="map-detail" aria-live="polite">
      <h3>{escape(first["title"])}</h3>
      <p>{escape(first["subtitle"])}</p>
      <address>{escape(first["address"])}</address>
      <p>{escape(first["hours_or_note"])}</p>
      <div class="map-detail-actions">
        {phone}
        {link(first["detail_url"], first["detail_label"], "text-link")}
        {link(first["map_url"], "Auf OpenStreetMap öffnen", "text-link")}
      </div>
    </div>
    <script id="map-spots-data" type="application/json">{script_json(spots)}</script>
    <figcaption>
      <p>Schematische Übersicht zur Orientierung. Für die Anfahrt öffnen Sie den jeweiligen Standort.</p>
      <ol class="map-legend">{''.join(legend)}</ol>
    </figcaption>
  </figure>"""


def contact_page(contacts, churches):
    office = contacts["gemeindebuero"]
    board = contacts["kirchenvorstand"]
    members = f'<ul>{text_list(board["members"])}</ul>' if board["members"] else ""
    pastor_cards = []
    filters = "".join(
        f'<button type="button" class="chip" data-district-filter="{label.lower()}"'
        f' aria-pressed="{str(label == "Alle").lower()}">{label}</button>'
        for label in ("Alle", "Altstadt", "Neustadt", "Heuberg", "Struth")
    )
    for office_data in contacts["pfarraemter"]:
        church = churches[office_data["church_slug"]]
        district = office_data.get("district") or church["district"]
        portraits = "".join(
            lazy_image(portrait, "", office_data["pastor"], 320, 320)
            for portrait in (office_data.get("portraits") or []) if portrait.get("src")
        )
        portrait_row = f'<div class="pastor-portraits">{portraits}</div>' if portraits else ""
        pastor_cards.append(f"""
    <article class="pastor-card" id="{escape(office_data["id"])}" data-district="{escape(district.lower())}">
      <div class="pastor-header">
        <h3>{escape(office_data["label"])}</h3>
        <span class="district-badge">{escape(district)}</span>
      </div>
      <p>{escape(office_data["area"])}</p>
      {portrait_row}
      {office_address(office_data, allow_copy=True)}
      {link(church["filename"], church["name"], "text-link")}
    </article>""")
    return f"""
{subhead("Kontakt, Pfarrämter & Standorte", "Hier finden Sie die Adressen und Ansprechpersonen für Ihr Anliegen.", printable=True)}
{jump_links((("bueros", "Gemeindebüros"), ("pfarraemter", "Pfarrämter"), ("standorte", "Standorte"), ("kirchenvorstand", "Kirchenvorstand")))}
<section id="bueros" class="section wrap" aria-label="Gemeindebüros">
  <div class="contact-grid">
    {office_card(office, "h2", allow_copy=True)}
    {office_card(contacts["kirchenbuero_ost"], "h2", allow_copy=True)}
  </div>
</section>
<section id="pfarraemter" class="section wrap" aria-labelledby="pastors-title">
  <div class="section-header"><h2 id="pastors-title">Pfarrämter</h2></div>
  <div class="district-finder" role="group" aria-label="Pfarramt nach Stadtteil finden">{filters}</div>
  <div class="pastor-grid">{''.join(pastor_cards)}</div>
</section>
<section id="standorte" class="section wrap" aria-labelledby="map-heading">
  <div class="section-header"><h2 id="map-heading">Standorte in Eschwege</h2></div>
  {location_map(churches, office)}
</section>
<section id="kirchenvorstand" class="section wrap" aria-labelledby="board-title">
  <article class="info-card">
    <h2 id="board-title">{escape(board["title"])}</h2>
    <p>{escape(board["summary"])}</p>
    {members}
    {link(board["official_url"], "Mehr zum Kirchenvorstand", "text-link")}
  </article>
</section>"""


def credits_page(credits):
    photos = []
    for photo in credits["photos"]:
        source = photo.get("source_url") or "https://commons.wikimedia.org/wiki/File:" + quote(photo["file"], safe="%")
        parts = [link(source, photo["name"])]
        if photo.get("author"):
            parts.append(escape(photo["author"]))
        if photo.get("license"):
            parts.append(link(photo["license_url"], photo["license"]) if photo.get("license_url") else escape(photo["license"]))
        if photo.get("note"):
            parts.append(escape(photo["note"]))
        photos.append(f'<li>{" · ".join(parts)}</li>')
    fonts = text_list(
        f'{font["name"]} · {font["author"]} · {font["license"]}' for font in credits["fonts"]
    )
    return f"""
{subhead("Bildnachweise", "Quellen und Lizenzen der Fotografien und Schriften auf dieser Website.")}
<div class="section wrap credits">
  <section>
    <h2>Fotografien</h2>
    <ul>{''.join(photos)}</ul>
    <p>Die Fotos wurden für die Webansicht verkleinert, ins WebP-Format konvertiert und im Layout teilweise beschnitten.</p>
  </section>
  <section>
    <h2>Schriften</h2>
    <ul>{fonts}</ul>
  </section>
  <p>{link("impressum.html", "Impressum & Datenschutz der Kirchengemeinde")}</p>
</div>"""


def legal_page(contacts):
    legal = contacts.get("impressum") or {}
    name = legal.get("name", "Evangelische Kirchengemeinde Eschwege")
    address = legal.get("address") or contacts["gemeindebuero"]["address"]
    official = legal.get("source_url") or f"{SITE}/impressum/"
    privacy = legal.get("privacy_url")
    heading = "Angaben aus dem veröffentlichten Impressum" if legal else "Kontakt zur Kirchengemeinde"
    return f"""
{subhead("Impressum & Datenschutz", "Angaben zur Evangelischen Kirchengemeinde Eschwege und zur Nutzung dieser Website.")}
<div class="section wrap credits">
  <section>
    <h2>{heading}</h2>
    <p>{escape(name)}</p>
    {office_address({**legal, "address": address}, allow_copy=True)}
    {paragraphs(f'Fax {legal["fax"]}' if legal.get("fax") else "", legal.get("representative"), legal.get("responsible"))}
    <p>{link(official, "Impressum der Kirchengemeinde auf ekeschwege.de", "text-link")}</p>
  </section>
  <section>
    <h2>Datenschutz</h2>
    <p>Diese Website verwendet keine Analyse- oder Tracking-Dienste. Schriften und Bilder werden lokal geladen.
      Die gewählte Schriftgröße wird im Browser gespeichert. Externe Dienste wie OpenStreetMap werden beim Öffnen eines Links aufgerufen.</p>
    {f'<p>{link(privacy, "Datenschutzhinweise der Kirchengemeinde", "text-link")}</p>' if privacy else ""}
  </section>
  <section>
    <h2>Prüfvermerk zur Vorschau</h2>
    {paragraphs(legal.get("editorial_note") or "Vor der Freigabe prüft die Kirchengemeinde das Impressum und die Datenschutzhinweise.")}
  </section>
</div>"""


def not_found_page():
    return f"""
{subhead("Seite nicht gefunden", "Die gesuchte Seite ist über diese Adresse nicht erreichbar.")}
<div class="wrap actions">
  {link("index.html", "Zur Startseite", "button button-dark")}
  {link("termine.html", "Termine", "button button-outline")}
  {link("kontakt.html", "Kontakt", "button button-outline")}
</div>"""


def main():
    event_data = load_data("events")
    events = sorted(event_data["events"], key=lambda event: datetime.fromisoformat(event["start_iso"]))
    now = datetime.now(ZoneInfo(event_data["timezone"]))
    churches = {church["slug"]: church for church in load_data("churches")}
    contacts = load_data("contacts")
    life_events = load_data("life_events")
    ministries = load_data("ministries")
    posts = load_data("posts")["posts"]
    credits = load_data("credits")

    pages = {
        "index.html": ("", "Gottesdienste, Kirchen und Gemeindeleben der Evangelischen Kirchengemeinde Eschwege.",
                       "start", home(churches, contacts, life_events, posts, events, now)),
        "termine.html": ("Termine", "Alle Termine der Evangelischen Kirchengemeinde Eschwege im Überblick.",
                         "termine", calendar(events, churches)),
        "lebensstationen.html": ("Lebensstationen & Anliegen", "Informationen und Kontakte für Lebensstationen und Anliegen.",
                                 "leben", life_page(life_events)),
        "gemeindeleben.html": ("Gemeindeleben", "Kirchenmusik, Kitas und weitere Angebote der Evangelischen Kirchengemeinde Eschwege.",
                               "gemeinde", community_page(ministries)),
        "kontakt.html": ("Kontakt", "Gemeindebüros, Pfarrämter und Standorte der Evangelischen Kirchengemeinde Eschwege.",
                         "kontakt", contact_page(contacts, churches)),
        "bildnachweise.html": ("Bildnachweise", "Quellen und Lizenzen der verwendeten Fotos und Schriften.",
                               "", credits_page(credits)),
        "impressum.html": ("Impressum & Datenschutz", "Angaben zur Herausgeberin und Datenschutzhinweise für diese Website.",
                           "", legal_page(contacts)),
        "404.html": ("Seite nicht gefunden", "Links zur Startseite, zu den Terminen und zum Kontakt.",
                     "", not_found_page()),
    }
    structured_data = {
        "index.html": {
            "@type": "Organization", "name": "Evangelische Kirchengemeinde Eschwege",
            "url": BASE_URL, "address": contacts["gemeindebuero"]["address"],
        },
    }
    for church in churches.values():
        filename = church["filename"]
        pages[filename] = (church["name"], church["tagline"], "kirchen", church_detail(church, churches, events))
        structured_data[filename] = {
            "@type": "Church", "name": church["name"], "url": BASE_URL + filename,
            "address": church["address"], "image": f'{BASE_URL}img/{church["image"]}.webp',
        }
    DIST.mkdir(exist_ok=True)
    for filename, fields in pages.items():
        markup = page(filename, *fields, structured_data=structured_data.get(filename))
        (DIST / filename).write_text(markup, encoding="utf-8")


if __name__ == "__main__":
    main()
