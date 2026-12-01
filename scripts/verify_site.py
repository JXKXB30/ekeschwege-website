"""Prüft die Daten und die ausgelieferte Website vom Repository aus."""

from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DIST = (ROOT / "dist").resolve()
CHURCH_SLUGS = {"marktkirche", "neustaedter-kirche", "kreuzkirche", "auferstehungskirche"}
PAGES = (
    "index.html", "termine.html", *sorted(f"{slug}.html" for slug in CHURCH_SLUGS),
    "lebensstationen.html", "gemeindeleben.html", "kontakt.html", "bildnachweise.html",
)
LIFE_IDS = {"taufe", "konfirmation", "trauung", "bestattung", "seelsorge", "patenschein", "vermietung"}
COMMUNITY_IDS = ("kirchenmusik", "kitas", "forum", "klinikseelsorge", "jugend", "mediathek")
MAP_IDS = CHURCH_SLUGS | {"gemeindehaus"}
MAP_TEXT_FIELDS = (
    "id", "title", "subtitle", "address", "hours_or_note", "phone", "phone_href",
    "detail_url", "detail_label", "map_url",
)
CATEGORIES = {"Gottesdienst", "Kirchenmusik", "Kinder & Familie", "Gemeindeleben"}
DATA_TYPES = {
    "events": dict, "posts": dict, "churches": list, "contacts": dict,
    "life_events": list, "ministries": dict, "credits": dict,
}
EVENT_FIELDS = {
    "id", "title", "raw_title", "date", "start_time", "end_time", "start_iso",
    "end_iso", "venue", "church_slug", "category", "excerpt", "url",
}
ICS_FIELDS = {
    "title": "title", "start": "start_iso", "end": "end_iso", "venue": "venue",
    "url": "url", "description": "excerpt",
}
VOID_ELEMENTS = set("area base br col embed hr img input link meta param source track wbr".split())
LINK_ASSET_RELS = {
    "stylesheet", "preload", "modulepreload", "prefetch", "icon", "apple-touch-icon",
    "manifest", "preconnect", "dns-prefetch",
}
LEAKED_MARKUP = re.compile(r"-->|\bview(?:\s*/\s*|\s+)edit\b", re.IGNORECASE)
DATA_MARKUP = re.compile(r"</?[a-z][^>]*>|<!--|&#(?:x[0-9a-f]+|[0-9]+);|&[a-z][a-z0-9]+;", re.IGNORECASE)
EXCERPT_ARTIFACT = re.compile(r"\b(?:view|edit|weiterlesen|read more)[.!…\s]*$", re.IGNORECASE)
EXCERPT_END = re.compile(r'[.!?…][»“”"’\)\]]*$')
CSS_COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)
PRINT_MEDIA = re.compile(r"@media\s+print\b[^{}]*\{", re.IGNORECASE)
CSS_URL = re.compile(r"""\burl\(\s*(?:"([^"]*)"|'([^']*)'|([^)'"]*))\s*\)""", re.IGNORECASE)
CSS_IMPORT = re.compile(r"""@import\s*(?:"([^"]+)"|'([^']+)')""", re.IGNORECASE)


def unique_object(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"Doppelter JSON-Schlüssel: {key}")
        result[key] = value
    return result


def invalid_constant(value):
    raise ValueError(f"Ungültiger JSON-Wert: {value}")


def parse_json(raw):
    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=invalid_constant)


def normalized(value):
    return " ".join(value.split())


@dataclass
class Element:
    tag: str
    attrs: dict
    line: int
    parent: "Element" = field(default=None, repr=False)
    content: list = field(default_factory=list, repr=False)

    def has_class(self, name):
        return name in self.attrs.get("class", "").split()

    def inside(self, element):
        parent = self.parent
        while parent is not None:
            if parent is element:
                return True
            parent = parent.parent
        return False

    def text(self, *, accessible=False):
        parts = []
        for child in self.content:
            if isinstance(child, str):
                parts.append(child)
            elif child.tag in {"br", "hr"}:
                parts.append(" ")
            elif child.tag not in {"script", "style", "template"}:
                if accessible and ("hidden" in child.attrs or child.attrs.get("aria-hidden") == "true"):
                    continue
                if accessible and child.tag == "img":
                    parts.append(child.attrs.get("alt", ""))
                else:
                    parts.append(child.text(accessible=accessible))
                if child.tag in {"article", "div", "h1", "h2", "h3", "li", "p", "section"}:
                    parts.append(" ")
        return "".join(parts)


class Document(HTMLParser):
    def __init__(self, path, markup):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.markup = markup
        self.elements = []
        self.ids = {}
        self.duplicate_ids = set()
        self.stack = []
        self.feed(markup)
        self.close()

    def add_element(self, tag, attrs):
        parent = self.stack[-1] if self.stack else None
        element = Element(tag, {key: value or "" for key, value in attrs}, self.getpos()[0], parent)
        self.elements.append(element)
        if parent:
            parent.content.append(element)
        if "id" in element.attrs:
            key = element.attrs["id"]
            if key in self.ids:
                self.duplicate_ids.add(key)
            self.ids[key] = element
        return element

    def handle_starttag(self, tag, attrs):
        element = self.add_element(tag, attrs)
        if tag not in VOID_ELEMENTS:
            self.stack.append(element)

    def handle_startendtag(self, tag, attrs):
        self.add_element(tag, attrs)

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                break

    def handle_data(self, data):
        if self.stack:
            self.stack[-1].content.append(data)

    def name(self, element):
        labels = element.attrs.get("aria-labelledby", "").split()
        label = " ".join(self.ids[key].text(accessible=True) for key in labels if key in self.ids)
        for value in (label, element.attrs.get("aria-label", ""), element.text(accessible=True),
                      element.attrs.get("title", "")):
            if normalized(value):
                return normalized(value)
        return ""

    def descendants(self, element, css):
        return [item for item in self.elements if item.has_class(css) and item.inside(element)]


class Report:
    def __init__(self):
        self.errors = {goal: [] for goal in ("Z1", "Z2", "Z4", "Z5", "Z7", "Z8")}

    def check(self, condition, goal, message):
        if not condition:
            self.errors[goal].append(message)
        return bool(condition)


def records(items, report, location):
    if not report.check(isinstance(items, list), "Z1", f"{location} muss eine Liste sein."):
        return []
    report.check(all(isinstance(item, dict) for item in items), "Z1", f"{location} enthält ungültige Einträge.")
    return [item for item in items if isinstance(item, dict)]


def iso_range(start_value, end_value):
    try:
        start, end = datetime.fromisoformat(start_value), datetime.fromisoformat(end_value)
    except (ValueError, TypeError):
        return None
    if start.tzinfo is None or end.tzinfo is None or end <= start:
        return None
    return start, end


def text_fields(value, path=""):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from text_fields(item, f"{path}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from text_fields(item, f"{path}[{index}]")
    elif isinstance(value, str):
        yield path, value


def check_excerpt(record, limit, report, location):
    value = record.get("excerpt")
    valid = isinstance(value, str) and len(value) <= limit and (
        not value or (EXCERPT_END.search(value) and not EXCERPT_ARTIFACT.search(value))
    )
    report.check(valid, "Z1", f"{location} hat einen ungültigen Auszug (max. {limit} Zeichen mit Satzende).")


def check_events(payload, report):
    events = records(payload.get("events"), report, "events.json → events")
    report.check(len(events) >= 50, "Z1", f"events.json enthält {len(events)} Termine (mindestens 50 erforderlich).")
    report.check(payload.get("timezone") == "Europe/Berlin", "Z1", "events.json → timezone muss Europe/Berlin sein.")
    valid_events = []
    dates = []
    for index, event in enumerate(events):
        loc = f"events.json → events[{index}]"
        if not report.check(all(isinstance(event.get(key), str) for key in EVENT_FIELDS), "Z1",
                            f"{loc} fehlen Textfelder gemäß Datenvertrag."):
            continue
        for path, value in text_fields(event):
            report.check(not (DATA_MARKUP.search(value) or LEAKED_MARKUP.search(value)), "Z1",
                         f"{loc}{path} enthält HTML, eine HTML-Entität oder einen Redaktionstext.")
        check_excerpt(event, 260, report, loc)
        times = iso_range(event["start_iso"], event["end_iso"])
        if report.check(times, "Z1", f"{loc} hat keinen gültigen ISO-Zeitraum mit Zeitzone."):
            start, end = times
            dates.append(start)
            report.check((event["date"], event["start_time"], event["end_time"]) ==
                         (start.date().isoformat(), start.strftime("%H:%M"), end.strftime("%H:%M")),
                         "Z1", f"{loc} hat abweichende Datums- oder Uhrzeitfelder.")
        report.check(event["category"] in CATEGORIES, "Z1", f"{loc} hat eine unbekannte Terminart.")
        report.check(event["church_slug"] in CHURCH_SLUGS | {""}, "Z1", f"{loc} hat einen unbekannten Kirchenschlüssel.")
        report.check(all(event[key].strip() for key in ("id", "title", "venue", "url")), "Z1",
                     f"{loc} enthält leere Pflichtangaben.")
        valid_events.append(event)
    report.check(dates == sorted(dates), "Z1", "events.json ist zeitlich nicht aufsteigend sortiert.")
    ids = {event["id"] for event in valid_events}
    report.check(len(ids) == len(valid_events), "Z1", "events.json enthält doppelte Termin-IDs.")
    return valid_events


def read_data(report):
    data = {}
    for name, shape in DATA_TYPES.items():
        path = ROOT / "data" / f"{name}.json"
        try:
            value = parse_json(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            report.check(False, "Z1", f"data/{path.name}: {error}")
            continue
        if report.check(isinstance(value, shape), "Z1", f"data/{path.name} hat ein ungültiges Hauptformat."):
            data[name] = value
    if "posts" in data:
        for index, post in enumerate(records(data["posts"].get("posts"), report, "posts.json → posts")):
            location = f"posts.json → posts[{index}]"
            for path, value in text_fields(post):
                report.check(not (DATA_MARKUP.search(value) or LEAKED_MARKUP.search(value)), "Z1",
                             f"{location}{path} enthält HTML, eine HTML-Entität oder einen Redaktionstext.")
            check_excerpt(post, 220, report, location)
    if "credits" in data:
        for key in ("photos", "fonts"):
            records(data["credits"].get(key), report, f"credits.json → {key}")
    return data


def check_ics_button(button, report, location):
    attrs = button.attrs
    required = {key: attrs.get(f"data-ics-{key}") for key in ICS_FIELDS}
    complete = all(value is not None for value in required.values())
    valid = complete and required["title"].strip() and iso_range(required["start"], required["end"])
    report.check(valid, "Z2", f"{location} hat unvollständige oder ungültige .ics-Daten.")


def check_ics(documents, events, report):
    home = documents.get(DIST / "index.html")
    if not home:
        return
    spot = home.ids.get("next-service")
    report.check(spot is not None and "data-next-service" in spot.attrs, "Z2", "index.html fehlt der Gottesdienst-Hinweis.")
    for suffix in ("date", "time", "title", "venue", "link", "ics"):
        target = home.ids.get(f"next-service-{suffix}")
        report.check(spot is not None and target is not None and target.inside(spot), "Z2",
                     f"index.html fehlt #next-service-{suffix} im Gottesdienst-Hinweis.")
    script = home.ids.get("next-services-data")
    payload = []
    if report.check(script and script.tag == "script" and script.attrs.get("type") == "application/json",
                    "Z2", "index.html fehlt #next-services-data mit Typ application/json."):
        try:
            payload = parse_json(script.text())
        except ValueError as error:
            report.check(False, "Z2", f"#next-services-data enthält ungültiges JSON: {error}")
        services = {event["id"]: event for event in events if event["category"] == "Gottesdienst"}
        valid_payload = isinstance(payload, list) and bool(payload) and all(
            isinstance(item, dict)
            and all(isinstance(item.get(key), str) for key in EVENT_FIELDS)
            and {key: item[key] for key in EVENT_FIELDS} == services.get(item["id"])
            and all(isinstance(item.get(key), str) and item[key].strip()
                    for key in ("date_label", "time_label", "church_url"))
            for item in payload
        )
        report.check(valid_payload, "Z2", "#next-services-data muss Gottesdienste aus events.json enthalten.")

    for doc in documents.values():
        for button in doc.elements:
            if button.has_class("ics-button") and "hidden" not in button.attrs:
                location = f"{doc.path.name}:{button.line}"
                report.check(button.tag == "button" and button.attrs.get("type") == "button", "Z2",
                             f"{location} hat kein Kalender-Button-Element mit type=button.")
                check_ics_button(button, report, location)

    featured = home.ids.get("next-service-ics")
    if report.check(featured and featured.has_class("ics-button") and "hidden" not in featured.attrs,
                    "Z2", "index.html braucht einen sichtbaren Kalender-Button für den nächsten Gottesdienst."):
        if isinstance(payload, list) and payload and isinstance(payload[0], dict):
            first = payload[0]
            report.check(all(featured.attrs.get(f"data-ics-{field}") == first.get(key)
                             for field, key in ICS_FIELDS.items()), "Z2",
                         "Der Kalender-Button im Gottesdienst-Hinweis weicht vom ersten JSON-Termin ab.")


def expect_text(doc, value, report):
    body = next((item for item in doc.elements if item.tag == "body"), None)
    if not isinstance(value, str) or not normalized(value):
        report.check(False, "Z4", f"{doc.path.name}: Eine erwartete Bezeichnung fehlt im Datensatz.")
    elif body:
        report.check(normalized(value) in normalized(body.text()), "Z4",
                     f"{doc.path.name} enthält „{value}“ nicht.")


def check_completeness(documents, data, report):
    by_name = {path.name: doc for path, doc in documents.items()}
    for name in PAGES:
        report.check(name in by_name, "Z4", f"dist/{name} fehlt oder ist nicht lesbar.")
    churches = records(data.get("churches", []), report, "churches.json")
    slugs = [church.get("slug") for church in churches]
    report.check(Counter(slug for slug in slugs if isinstance(slug, str)) == Counter(CHURCH_SLUGS),
                 "Z4", "churches.json braucht die vier vereinbarten Kirchen.")
    home = by_name.get("index.html")
    contact = by_name.get("kontakt.html")
    life_page = by_name.get("lebensstationen.html")
    community = by_name.get("gemeindeleben.html")
    for church in churches:
        slug = church.get("slug")
        if not isinstance(slug, str) or slug not in CHURCH_SLUGS:
            continue
        filename = f"{slug}.html"
        report.check(church.get("filename") == filename, "Z4", f"Falscher Dateiname für {slug} in churches.json.")
        if home:
            expect_text(home, church.get("name"), report)
            section = home.ids.get("kirchen")
            report.check(section and any(item.tag == "a" and item.attrs.get("href") == filename
                                         and item.inside(section) for item in home.elements), "Z4",
                         f"index.html verlinkt unter #kirchen nicht auf {filename}.")
        if filename in by_name:
            expect_text(by_name[filename], church.get("name"), report)

    contacts = data.get("contacts", {})
    offices = records(contacts.get("pfarraemter", []), report, "contacts.json → pfarraemter")
    office_ids = {f"pfarramt-{num}" for num in range(1, 5)}
    report.check(Counter(office["id"] for office in offices if isinstance(office.get("id"), str))
                 == Counter(office_ids), "Z4", "contacts.json braucht die vier vereinbarten Pfarrämter.")
    if contact:
        for location in ("pfarraemter", "standorte", "kirchenvorstand", *sorted(office_ids)):
            report.check(location in contact.ids, "Z4", f"kontakt.html fehlt #{location}.")
        for office in offices:
            expect_text(contact, office.get("label"), report)
            expect_text(contact, office.get("pastor"), report)
    for doc in (home, contact):
        if doc:
            for label in ("Gemeindebüro", "Kirchenbüro Ost"):
                expect_text(doc, label, report)
    if home:
        expect_text(home, "Geliebt – befreit – engagiert", report)

    life_events = records(data.get("life_events", []), report, "life_events.json")
    report.check(Counter(item["id"] for item in life_events if isinstance(item.get("id"), str))
                 == Counter(LIFE_IDS), "Z4", "life_events.json braucht die sieben vereinbarten Anliegen.")
    if life_page:
        for item in life_events:
            expect_text(life_page, item.get("title"), report)
        for key in sorted(LIFE_IDS):
            report.check(key in life_page.ids, "Z4", f"lebensstationen.html fehlt #{key}.")

    kitas = data.get("ministries", {}).get("kitas")
    kitas = records(kitas.get("items") if isinstance(kitas, dict) else None, report, "ministries.json → kitas.items")
    names = {item["name"] for item in kitas if isinstance(item.get("name"), str) and item["name"].strip()}
    report.check(len(kitas) == len(names) == 4, "Z4", "ministries.json braucht vier verschiedene Kindertagesstätten.")
    if community:
        for name in sorted(names):
            expect_text(community, name, report)
        for key in COMMUNITY_IDS:
            report.check(key in community.ids, "Z4", f"gemeindeleben.html fehlt #{key}.")


def is_action_button(button):
    return button.tag == "button" and button.attrs.get("type") == "button"


def has_share_button(doc, container):
    return any(is_action_button(button) and "hidden" not in button.attrs
               and all(button.attrs.get(f"data-share-{key}", "").strip() for key in ("title", "text", "url"))
               for button in doc.descendants(container, "share-button"))


def is_copy_button(doc, button):
    address = button.attrs.get("data-copy-text", "")
    return (button.has_class("copy-button") and is_action_button(button) and "@" in address
            and bool(doc.name(button)))


def check_home_upgrades(home, data, report):
    community = home.ids.get("gemeindeleben")
    for key in COMMUNITY_IDS:
        href = f"gemeindeleben.html#{key}"
        report.check(
            any(item.tag == "a" and item.attrs.get("href") == href and item.inside(community)
                and {child.tag for child in item.content
                     if isinstance(child, Element) and child.text().strip()} >= {"strong", "span"}
                for item in home.elements),
            "Z4", f"index.html fehlt der Gemeindeleben-Link mit Kurzbeschreibung zu {href}.",
        )

    life_grid = next((item for item in home.elements if item.has_class("life-grid")), None)
    life_links = [item for item in home.elements if item.tag == "a" and item.inside(life_grid)]
    report.check(Counter(item.attrs.get("href") for item in life_links)
                 == Counter(f"lebensstationen.html#{key}" for key in LIFE_IDS),
                 "Z4", "index.html braucht sieben verschiedene Links zu den Lebensstationen.")
    wide_cards = [item for item in home.elements if item.has_class("life-preview-wide")]
    report.check(len(wide_cards) == 1 and wide_cards[0].inside(life_grid)
                 and wide_cards[0].attrs.get("href") == "lebensstationen.html#vermietung",
                 "Z4", "index.html braucht genau eine breite Karte für Vermietung im Lebensstationen-Raster.")

    news_grid = next((item for item in home.elements if item.has_class("news-grid")), None)
    cards = [item for item in home.elements if item.has_class("news-card")]
    report.check(len(cards) == 3 and all(card.inside(news_grid) for card in cards),
                 "Z4", "index.html braucht genau drei .news-card-Elemente in .news-grid.")
    posts = data.get("posts", {}).get("posts")
    if isinstance(posts, list):
        latest = sorted(
            (post for post in posts if isinstance(post, dict) and isinstance(post.get("date"), str)),
            key=lambda post: post["date"], reverse=True,
        )[:3]
        for card, post in zip(cards, latest):
            report.check(any(item.tag == "a" and item.attrs.get("href") == post.get("url") and item.inside(card)
                             for item in home.elements), "Z4",
                         "index.html muss die drei neuesten Beiträge aus posts.json in Reihenfolge zeigen.")
    report.check(any(item.tag == "a" and item.attrs.get("href") == "https://ekeschwege.de/aktuelles/"
                     and item.parent and item.parent.has_class("section-more") for item in home.elements),
                 "Z4", "index.html fehlt der Link zu allen Beiträgen.")

    spotlight = home.ids.get("next-service")
    if spotlight and any(item.tag == "button" and "hidden" not in item.attrs
                         for item in home.descendants(spotlight, "ics-button")):
        report.check(has_share_button(home, spotlight), "Z4", "index.html fehlt Teilen im Gottesdienst-Hinweis.")
    church_cards = home.descendants(home.ids.get("kirchen"), "church")
    report.check(len(church_cards) == 4 and all(home.descendants(card, "church-cta") for card in church_cards),
                 "Z4", "index.html braucht vier Kirchenkarten mit „Kirche entdecken“.")
    parish = next((item.parent for item in home.elements if item.tag == "a"
                   and item.attrs.get("href") == "kontakt.html#pfarraemter"
                   and item.inside(home.ids.get("kontakt"))), None)
    report.check(parish and all(name in parish.text() for name in
                                ("Marktkirche", "Neustädter Kirche", "Auferstehungskirche", "Kreuzkirche")),
                 "Z4", "index.html muss alle vier Seelsorgebezirke in der Pfarrämter-Karte nennen.")


def check_contact_upgrades(doc, report):
    script = doc.ids.get("map-spots-data")
    spots = []
    if report.check(script and script.tag == "script" and script.attrs.get("type") == "application/json",
                    "Z4", "kontakt.html fehlt #map-spots-data mit Typ application/json."):
        try:
            spots = parse_json(script.text())
        except ValueError as error:
            report.check(False, "Z4", f"#map-spots-data enthält ungültiges JSON: {error}")
    valid_spots = isinstance(spots, list) and len(spots) == 5 and all(
        isinstance(spot, dict) and type(spot.get("number")) is int
        and all(isinstance(spot.get(key), str) for key in MAP_TEXT_FIELDS)
        and all(spot[key].strip() for key in ("title", "address", "detail_url", "detail_label", "map_url"))
        for spot in spots
    )
    report.check(valid_spots and {spot["id"] for spot in spots} == MAP_IDS
                 and [spot["number"] for spot in spots] == list(range(1, 6))
                 and spots[0]["id"] == "marktkirche",
                 "Z4", "kontakt.html braucht fünf vollständige, eindeutig nummerierte Kartenstandorte.")

    markers = [item for item in doc.elements if "data-map-spot" in item.attrs]
    report.check(Counter(item.attrs["data-map-spot"] for item in markers) == Counter(MAP_IDS)
                 and all(item.tag == "g" and item.has_class("map-spot") and item.attrs.get("role") == "button"
                         and item.attrs.get("tabindex") == "0" and doc.name(item)
                         and (item.attrs.get("aria-pressed") == "false" or
                              (item.attrs.get("aria-pressed") == "true"
                               and item.attrs["data-map-spot"] == "marktkirche"))
                         for item in markers),
                 "Z4", "kontakt.html braucht fünf eindeutige, per Tastatur erreichbare Kartenmarker.")

    detail = doc.ids.get("map-detail")
    report.check(detail and detail.has_class("map-detail") and detail.attrs.get("aria-live") == "polite"
                 and (not valid_spots or all(spots[0][key] in detail.text() for key in ("title", "address"))),
                 "Z4", "kontakt.html fehlt #map-detail mit zugänglicher Anzeige des ersten Kartenstandorts.")
    copies = [item for item in doc.elements if is_copy_button(doc, item)]
    report.check(len(copies) >= 4, "Z4", "kontakt.html braucht mindestens vier E-Mail-Kopierbuttons.")


def check_church_upgrades(doc, report):
    breadcrumb = next((item for item in doc.elements if item.tag == "nav" and item.has_class("breadcrumb")), None)
    report.check(breadcrumb and doc.name(breadcrumb)
                 and {"index.html", "index.html#kirchen"} <= {
                     item.attrs.get("href") for item in doc.elements if item.tag == "a" and item.inside(breadcrumb)
                 }
                 and any(item.attrs.get("aria-current") == "page" and item.inside(breadcrumb) for item in doc.elements),
                 "Z4", f"{doc.path.name} fehlt die .breadcrumb-Navigation mit aktueller Seite.")
    report.check(any(item.tag == "a" and item.attrs.get("href", "").startswith("tel:")
                     and item.attrs["href"][4:].strip() for item in doc.elements)
                 and any(is_copy_button(doc, item) for item in doc.elements),
                 "Z4", f"{doc.path.name} braucht Telefon-Link und E-Mail-Kopierbutton fürs Pfarramt.")


def check_event_rows(doc, container, expected, report):
    if not report.check(container is not None, "Z4", f"{doc.path.name} fehlt die Terminliste."):
        return
    rows = doc.descendants(container, "event")
    report.check(len(rows) == len(expected), "Z4",
                 f"{doc.path.name} hat {len(rows)} statt {len(expected)} Termine in der Liste.")
    for row, event in zip(rows, expected):
        attrs = row.attrs
        location = f"{doc.path.name}:{row.line}"
        expected_attrs = {
            "data-category": event["category"], "data-venue": event["venue"],
            "data-church": event["church_slug"], "data-date": event["date"],
        }
        report.check(row.tag == "li" and all(attrs.get(key) == value for key, value in expected_attrs.items()),
                     "Z4", f"{location} hat fehlende oder falsche Terminfilterdaten.")
        search = attrs.get("data-search", "")
        report.check(search and search == search.lower() and event["title"].lower() in search, "Z4",
                     f"{location} hat fehlende oder falsche Suchdaten.")
        buttons = doc.descendants(row, "ics-button")
        if report.check(len(buttons) == 1, "Z2", f"{location} benötigt einen Kalender-Button pro Termin."):
            report.check(all(buttons[0].attrs.get(f"data-ics-{field}") == event[key]
                             for field, key in ICS_FIELDS.items()), "Z2",
                         f"{location} hat Kalenderdaten, die von events.json abweichen.")
        excerpts = [normalized(item.text()) for item in doc.descendants(row, "event-excerpt")]
        report.check(excerpts == ([event["excerpt"]] if event["excerpt"] else []), "Z4",
                     f"{location} zeigt den Terminauszug aus events.json nicht korrekt an.")
        report.check(any(has_share_button(doc, actions)
                         for actions in doc.descendants(row, "event-actions")), "Z4",
                     f"{location} fehlt ein Teilen-Button mit Termindaten in .event-actions.")


def check_calendar_upgrades(doc, events, report):
    results = doc.ids.get("event-results")
    groups = doc.descendants(results, "month-group")
    months = Counter(event["date"][:7] for event in events)
    report.check(bool(groups) and Counter(group.attrs.get("data-month") for group in groups) == Counter(months.keys()),
                 "Z4", "termine.html braucht eine .month-group pro Terminmonat in #event-results.")
    for group in groups:
        month = group.attrs.get("data-month")
        rows = doc.descendants(group, "event")
        lists = doc.descendants(group, "events")
        report.check(group.tag == "section" and
                     any(item.tag == "h3" and item.text().strip() for item in doc.descendants(group, "month-heading"))
                     and len(lists) == 1 and lists[0].tag == "ol"
                     and len(rows) == months[month]
                     and all(row.parent is lists[0] and row.attrs.get("data-date", "")[:7] == month for row in rows),
                     "Z4", f"termine.html: Monatsgruppe {month} hat eine ungültige Überschrift oder Terminliste.")

    counts = Counter(event["category"] for event in events)
    counts[""] = len(events)
    chips = doc.descendants(doc.ids.get("category-chips"), "chip")
    report.check(Counter(chip.attrs.get("data-filter-category") for chip in chips) == Counter(CATEGORIES | {""}),
                 "Z4", "termine.html braucht einen Kategorie-Chip für jede Terminart und für „Alle“.")
    for chip in chips:
        category = chip.attrs.get("data-filter-category")
        badges = doc.descendants(chip, "chip-count")
        report.check(len(badges) == 1 and badges[0].tag == "span"
                     and badges[0].text().strip() == str(counts[category]),
                     "Z4", f"termine.html fehlt der korrekte .chip-count für {category or 'Alle'}.")
    if events:
        report.check(has_share_button(doc, results), "Z4", "termine.html fehlt ein Teilen-Button im Kalender.")


def check_calendar(documents, events, report):
    calendar = documents.get(DIST / "termine.html")
    if calendar:
        for key in ("event-filters", "category-chips", "timeframe-chips", "ort", "suche",
                    "filter-reset", "event-status", "event-empty"):
            report.check(key in calendar.ids, "Z4", f"termine.html fehlt #{key}.")
        check_event_rows(calendar, calendar.ids.get("event-results"), events, report)
        check_calendar_upgrades(calendar, events, report)
    for slug in sorted(CHURCH_SLUGS):
        doc = documents.get(DIST / f"{slug}.html")
        if doc:
            expected = [event for event in events if event["church_slug"] == slug]
            check_event_rows(doc, doc.ids.get("kirchentermine"), expected, report)
            check_church_upgrades(doc, report)


def check_semantics(doc, report):
    file = doc.path.name
    elements = doc.elements
    report.check(sum(item.tag == "h1" for item in elements) == 1, "Z7", f"{file} braucht genau ein h1.")
    report.check(any(item.tag == "html" and item.attrs.get("lang") == "de" for item in elements),
                 "Z7", f'{file} fehlt <html lang="de">.')
    for meta in ("viewport", "description"):
        report.check(any(item.tag == "meta" and item.attrs.get("name") == meta and item.attrs.get("content")
                         for item in elements), "Z7", f"{file} fehlt die Meta-Angabe {meta}.")
    main = doc.ids.get("inhalt")
    report.check(main and main.tag == "main" and
                 any(item.tag == "a" and item.has_class("skip") and item.attrs.get("href") == "#inhalt"
                     for item in elements), "Z7", f"{file} braucht einen Skip-Link zu <main id=inhalt>.")
    for key in ("font-size-toggle", "nav-toggle"):
        control = doc.ids.get(key)
        report.check(control and control.tag == "button", "Z7", f"{file} fehlt der Button #{key}.")
    report.check(any(item.tag == "link" and item.attrs.get("rel") == "stylesheet"
                     and item.attrs.get("href") == "style.css" for item in elements),
                 "Z5", f"{file} fehlt style.css.")
    report.check(any(item.tag == "script" and item.attrs.get("src") == "site.js"
                     and "defer" in item.attrs for item in elements), "Z5", f"{file} fehlt site.js mit defer.")
    report.check(any(item.tag == "link" and "icon" in item.attrs.get("rel", "").lower().split()
                     and item.attrs.get("href") == "favicon.svg" and item.attrs.get("type") == "image/svg+xml"
                     for item in elements), "Z5", f"{file} fehlt der SVG-Favicon-Link.")
    report.check(any(item.tag == "meta" and item.attrs.get("name") == "theme-color"
                     and item.attrs.get("content") == "#17271f" for item in elements),
                 "Z5", f"{file} fehlt die Theme-Farbe #17271f.")
    back = doc.ids.get("back-to-top")
    report.check(back and is_action_button(back) and back.has_class("back-to-top")
                 and "hidden" in back.attrs and back.attrs.get("aria-label", "").strip()
                 and any(item.tag == "footer" and back.inside(item) for item in elements),
                 "Z7", f"{file} fehlt der initial ausgeblendete Button #back-to-top im Footer.")
    for key in sorted(doc.duplicate_ids):
        report.check(False, "Z5", f"{file} enthält die ID #{key} mehrfach.")
    for element in elements:
        attrs = element.attrs
        location = f"{file}:{element.line}"
        if element.tag in {"a", "button"} and attrs.get("aria-hidden") != "true":
            report.check(doc.name(element), "Z7", f"{location} hat ein <{element.tag}> ohne zugänglichen Namen.")
        if element.tag == "a" and attrs.get("aria-hidden") == "true" and "href" in attrs:
            report.check(attrs.get("tabindex") == "-1", "Z7", f"{location} hat einen fokussierbaren dekorativen Link.")
        if element.tag == "img":
            alt = normalized(attrs.get("alt", ""))
            meaningful = alt and alt.casefold() not in {"bild", "image", "foto", "photo", "platzhalter"}
            report.check(attrs.get("aria-hidden") == "true" or meaningful, "Z5",
                         f"{location} hat ein Inhaltsbild ohne beschreibenden Alternativtext.")
    match = LEAKED_MARKUP.search(unescape(doc.markup))
    report.check(not match, "Z5", f"{file} enthält einen geleakten Kommentarabschluss oder „View / Edit“.")


def local_target(raw, source):
    parts = urlsplit(raw)
    if parts.scheme or parts.netloc:
        return None, ""
    relative = unquote(parts.path)
    if not relative:
        return source, unquote(parts.fragment)
    target = DIST / relative.lstrip("/") if relative.startswith("/") else source.parent / relative
    if target.is_dir():
        target = target / "index.html"
    return target.resolve(), unquote(parts.fragment)


class Resources:
    def __init__(self, documents, report):
        self.documents = documents
        self.report = report
        self.css_files = {}

    def reference(self, raw, source, location, *, asset=False):
        raw = raw.strip()
        if not self.report.check(raw, "Z5", f"{location} enthält eine leere URL."):
            return None
        try:
            # Browser behandeln Rückstriche bei HTTP(S) als Schrägstriche.
            target, fragment = local_target(raw.replace("\\", "/"), source)
        except (OSError, ValueError) as error:
            self.report.check(False, "Z5", f"{location} hat eine ungültige URL ({raw}): {error}")
            return None
        if target is None:
            if asset and not raw.lower().startswith("data:"):
                self.report.check(False, "Z8", f"{location} lädt eine externe Ressource: {raw}")
            return None
        if not self.report.check(target.is_relative_to(DIST) and target.is_file(), "Z5",
                                 f"{location} verweist auf eine fehlende Datei: {raw}"):
            return None
        if fragment and target.suffix.lower() in {".html", ".svg"}:
            doc = self.documents.get(target)
            if doc is None:
                try:
                    doc = Document(target, target.read_text(encoding="utf-8"))
                except (OSError, ValueError) as error:
                    self.report.check(False, "Z5", f"{location} kann {raw} nicht lesen: {error}")
                    return target
                self.documents[target] = doc
            self.report.check(fragment in doc.ids, "Z5", f"{location} verweist auf eine fehlende ID: {raw}")
        return target

    def css(self, css, source, location):
        css = CSS_COMMENT.sub("", css)
        assets = set()
        for match in [*CSS_URL.finditer(css), *CSS_IMPORT.finditer(css)]:
            url = next(group for group in match.groups() if group is not None).strip()
            if url.startswith("#"):
                continue
            target = self.reference(url, source, location, asset=True)
            if target:
                assets.add(target)
                if target.suffix.lower() == ".css":
                    assets.update(self.stylesheet(target))
        return assets

    def stylesheet(self, path):
        if path not in self.css_files:
            self.css_files[path] = set()
            try:
                self.css_files[path].update(self.css(path.read_text(encoding="utf-8"), path, str(path.relative_to(DIST))))
            except (OSError, UnicodeError) as error:
                self.report.check(False, "Z5", f"{path.name} ist nicht lesbar: {error}")
        return self.css_files[path]

    def document(self, doc):
        assets = set()
        for item in doc.elements:
            attrs = item.attrs
            location = f"{doc.path.name}:{item.line}"
            rel = set(attrs.get("rel", "").lower().split())
            for key, url in attrs.items():
                href_asset = item.tag in {"image", "use", "script"} or bool(rel & LINK_ASSET_RELS)
                if key in {"href", "xlink:href"}:
                    target = self.reference(url, doc.path, location, asset=href_asset)
                    if target and href_asset:
                        assets.add(target)
                elif key in {"src", "poster", "background"} or (item.tag == "object" and key == "data"):
                    target = self.reference(url, doc.path, location, asset=True)
                    if target:
                        assets.add(target)
                elif key in {"srcset", "imagesrcset"}:
                    # An URL is followed by optional descriptors up to the next comma.
                    for candidate in re.finditer(r"(?:^|,)\s*((?:data:[^\s]+|[^\s,]+))[^,]*", url):
                        target = self.reference(candidate[1].rstrip(","), doc.path, location, asset=True)
                        if target:
                            assets.add(target)
            if item.tag == "style":
                assets.update(self.css(item.text(), doc.path, location))
            if "style" in attrs:
                assets.update(self.css(attrs["style"], doc.path, location))
        for stylesheet in {path for path in assets if path.suffix.lower() == ".css"}:
            assets.update(self.stylesheet(stylesheet))
        return assets


def main():
    report = Report()
    data = read_data(report)
    events = check_events(data["events"], report) if "events" in data else []
    documents = {}
    for path in sorted(DIST.glob("*.html")):
        try:
            documents[path] = Document(path, path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            report.check(False, "Z5", f"dist/{path.name} ist nicht lesbar: {error}")
    check_completeness(documents, data, report)
    home = documents.get(DIST / "index.html")
    if home:
        check_home_upgrades(home, data, report)
    contact = documents.get(DIST / "kontakt.html")
    if contact:
        check_contact_upgrades(contact, report)
    check_ics(documents, events, report)
    check_calendar(documents, events, report)

    favicon = DIST / "favicon.svg"
    report.check(favicon.is_file(), "Z5", "dist/favicon.svg fehlt.")
    try:
        css = (DIST / "style.css").read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        report.check(False, "Z5", f"dist/style.css ist nicht lesbar: {error}")
    else:
        report.check(PRINT_MEDIA.search(CSS_COMMENT.sub("", css)), "Z7",
                     "dist/style.css fehlt eine @media print-Regel.")

    resources = Resources(documents, report)
    total_bytes = None
    asset_count = 0
    favicon_bytes = None
    for doc in list(documents.values()):
        check_semantics(doc, report)
        assets = resources.document(doc)
        if doc.path.name == "index.html":
            site_files = assets | {doc.path}
            total_bytes = sum(path.stat().st_size for path in site_files)
            asset_count = len(site_files)
            if report.check(favicon.resolve() in assets, "Z8", "Das Favicon fehlt im Startseitengewicht."):
                favicon_bytes = favicon.stat().st_size
    for path in sorted(DIST.rglob("*.css")):
        resources.stylesheet(path)
    if total_bytes is None:
        report.check(False, "Z8", "Startseitengewicht konnte nicht gemessen werden.")
    else:
        report.check(total_bytes <= 800 * 1024, "Z8",
                     f"Startseitengewicht {total_bytes / 1024:.1f} KiB überschreitet das Limit von 800 KiB.")

    for goal, errors in report.errors.items():
        print(f"{goal} {'FEHLER' if errors else 'OK'}")
        for error in errors:
            print(f"  - {error}")
    if total_bytes is None:
        print("Startseitengewicht konnte nicht gemessen werden.")
    else:
        icon = f", inkl. Favicon {favicon_bytes} Byte" if favicon_bytes is not None else ""
        print(f"Startseitengewicht {total_bytes:,} Byte ({total_bytes / 1024:.1f} KiB in {asset_count} Dateien{icon}).")
    return int(any(report.errors.values()))


if __name__ == "__main__":
    raise SystemExit(main())
