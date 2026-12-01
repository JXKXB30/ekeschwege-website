#!/usr/bin/env python3
"""Sync the public calendar and news from ekeschwege.de or the local raw cache."""

import argparse
import html
import json
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "scripts" / "raw_cache"
DATA = ROOT / "data"
WP_API = "https://ekeschwege.de/wp-json"
EVENTS_URL = f"{WP_API}/tribe/events/v1/events"
POSTS_URL = f"{WP_API}/wp/v2/posts"
BERLIN = ZoneInfo("Europe/Berlin")
MONTHS = (
    "Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
    "September", "Oktober", "November", "Dezember",
)

CHURCH_SLUGS = {
    "Marktkirche": "marktkirche",
    "Neustädter Kirche": "neustaedter-kirche",
    "Kreuzkirche": "kreuzkirche",
    "Auferstehungskirche": "auferstehungskirche",
    "Gemeindehaus Kreuzkirche": "kreuzkirche",
    "Gemeinderaum Auferstehungskirche": "auferstehungskirche",
}
VENUE_NAMES = {
    "Marktkirche": ("Marktkirche St. Dionys", "Marktkirche St. Dionys Eschwege"),
    "Neustädter Kirche": ("Neustädter Kirche St. Katharina", "St. Katharina"),
    "Kreuzkirche": ("Kreuzkirche Eschwege",),
    "Auferstehungskirche": ("Auferstehungskirche Eschwege",),
    "Gemeindehaus Kreuzkirche": ("Gemeindehaus der Kreuzkirche", "Kreuzkirche Gemeindehaus"),
    "Gemeinderaum Auferstehungskirche": (
        "Gemeinderaum der Auferstehungskirche", "Auferstehungskirche Gemeinderaum",
    ),
    "Gemeindehaus Rosengasse": ("Neustädter Gemeindehaus", "Gemeindehaus Neustädter Kirche"),
    "Apostelkirche": (),
    "Frau-Holle-Teich": ("Frau-Holle-Teich am Meißner",),
    "Friedhofskapelle Eschwege": ("Kapelle auf dem Friedhof",),
    "Eschwege": (),
}


def name_key(value):
    value = unicodedata.normalize("NFC", value).lower()
    value = value.translate(str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"}))
    value = unicodedata.normalize("NFKD", value)
    return re.sub(r"[^a-z0-9]", "", value)


VENUE_ALIASES = {
    name_key(alias): name
    for name, aliases in VENUE_NAMES.items()
    for alias in (name, *aliases)
}
VENUE_SEPARATOR = re.compile(r"\s+[-–—]\s+|:\s+")
NEUSTAEDTER_TITLE = re.compile(r"\bNeust(?:ä|ae)dter Kirche\b", re.IGNORECASE)
VENUE_MENTION = re.compile(
    r"(?:\b(?:in|an|im)\s+(?:(?:der|die|dem)\s+)?)"
    r"((?:Gemeindehaus|Gemeinderaum) (?:der )?(?:Kreuzkirche|Auferstehungskirche|Rosengasse)"
    r"|Marktkirche|Neust(?:ä|ae)dter Kirche|Kreuzkirche|Auferstehungskirche)\b",
    re.IGNORECASE,
)

SERVICE = re.compile(r"gottesdienst|andacht|\b(?:christ)?mette\b", re.IGNORECASE)
MUSICAL_VESPER = re.compile(r"musikalisch\w*\s+vesper|vesperkonzert", re.IGNORECASE)
MUSIC = re.compile(
    r"chor|kantor|orgel|konzert|flöte|musik|gospel|ensemble|\bsingen\b|\bbläser", re.IGNORECASE
)
DAILY_PROGRAM = re.compile(
    r"\b[A-ZÄÖÜ]+\s*\|\s*(?P<date>\d{2}\.\d{2}\.)\s*\|\s*"
    r"(?P<time>\d{1,2}[.:]\d{2})\s+UHR\s*\|\s*"
    r"(?P<program>.+?)(?=\s+[A-ZÄÖÜ]+\s*\|\s*\d{2}\.\d{2}\.|$)"
)
FAMILY = re.compile(
    r"\b(?:kind|familie|krippenspiel|kita|nikolaus|jugend|konfirmand|konfirmation)", re.IGNORECASE
)

BLOCK_TAGS = {
    "address", "article", "aside", "blockquote", "div", "dl", "dt", "dd", "figcaption",
    "figure", "footer", "h1", "h2", "h3", "h4", "h5", "h6", "header", "hr", "li",
    "main", "nav", "ol", "p", "pre", "section", "table", "ul",
}
HIDDEN_TAGS = {"script", "style", "template"}
HTML_MARKUP = re.compile(r"<!--|<![A-Z]|</?[a-zA-Z][^>]*>")
LINK_ARTIFACT = re.compile(
    r"\s*(?:[|/]\s*|[-–—]\s+)?(?<!\w)(?:View|Edit|Weiterlesen|Read more)"
    r"(?:\s*\[[…\s.]+\])?[.!…\s]*$", re.IGNORECASE
)
SENTENCE_BREAK = re.compile(r'[.!?…][»“”"’\)\]]*\s+(?=[„»‚"0-9A-ZÄÖÜ])')
ABBREVIATION = re.compile(
    r"(?:\b(?:Dr|Prof|Pfr|Pfrin|Präd|Ltg|Nr|ca|u|z|b|bzw|St|[A-Z])|\b\d{1,2})\.$"
)
# The calendar includes text pasted from column layouts with hard breaks inside words.
CALENDAR_WORD_WRAPS = {
    "gelieb- ten": "geliebten",
    "Trauerbegleite- rinnen": "Trauerbegleiterinnen",
    "eines sei ner größten": "eines seiner größten",
    "Lorenz kirche": "Lorenzkirche",
    "Dar stellung": "Darstellung",
    "Darstel lung": "Darstellung",
    "brin gen": "bringen",
    "Engels grüßen": "Engelsgrüßen",
    "Geburtstags kinder": "Geburtstagskinder",
    "Ein ladung": "Einladung",
    "Ge meindehauses": "Gemeindehauses",
    "gemein same": "gemeinsame",
    "Jesus kindes": "Jesuskindes",
    "Werraland-Wohn stätten": "Werraland-Wohnstätten",
    "advent lichen": "adventlichen",
}


class PlainText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.parts = []
        self.hidden = []

    def handle_starttag(self, tag, attrs):
        if tag in HIDDEN_TAGS:
            self.hidden.append(tag)
        if self.hidden:
            return
        if tag == "br":
            self.parts.append(" ")
        elif tag in {"td", "th"}:
            self.parts.append(" ")
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if self.hidden:
            if tag == self.hidden[-1]:
                self.hidden.pop()
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data.replace("\n", " "))

    def handle_entityref(self, name):
        self.handle_data(f"&{name};")

    def handle_charref(self, name):
        self.handle_data(f"&#{name};")


def text_blocks(value):
    value = value or ""
    while True:
        previous = value
        if HTML_MARKUP.search(value):
            parser = PlainText()
            parser.feed(value)
            parser.close()
            value = "".join(parser.parts)
        value = html.unescape(value)
        if value == previous:
            break
    value = value.replace("-->", " ").replace("\u00ad", "").replace("\u200b", "")
    blocks = []
    for line in value.splitlines():
        line = " ".join(line.split())
        while LINK_ARTIFACT.search(line):
            line = LINK_ARTIFACT.sub("", line).rstrip()
        if line:
            blocks.append(line)
    return blocks


def clean_text(value):
    return " ".join(text_blocks(value))


def repair_calendar_wraps(value):
    for broken, whole in CALENDAR_WORD_WRAPS.items():
        value = value.replace(broken, whole)
    return value


def without_title(value, *titles):
    for title in sorted(set(titles), key=len, reverse=True):
        if not title:
            continue
        prefix = re.compile(
            rf"^{re.escape(title.rstrip('.!?…'))}(?:$|[.!?…:|]+\s*|\s+[-–—|]\s+)",
            re.IGNORECASE,
        )
        while match := prefix.match(value):
            value = value[match.end():].lstrip()
    return value


def split_sentences(value):
    start = 0
    for match in SENTENCE_BREAK.finditer(value):
        end = match.start() + len(match[0].rstrip())
        if not ABBREVIATION.search(value[start:end]):
            yield value[start:end]
            start = match.end()
    if start < len(value):
        yield value[start:]


def excerpt(value, limit):
    if len(value) <= limit:
        return value

    budget = limit - 1
    pieces = []
    for sentence in split_sentences(value):
        candidate = " ".join([*pieces, sentence])
        if len(candidate) + len(" …") > limit:
            break
        pieces.append(sentence)
        if len(pieces) == 2:
            break
    if pieces:
        return " ".join(pieces).rstrip(" …") + " …"
    result = value[:budget]
    if not value[budget].isspace() and not result.endswith(" "):
        result = result.rpartition(" ")[0] or result
    return result.rstrip(" ,;:–-…") + "…"


def classify(title, categories=(), *, post=False, music_program=""):
    if any("gottesdienst" in clean_text(category.get("name")).casefold() for category in categories):
        return "Gottesdienst"
    if post and MUSIC.search(title):
        return "Kirchenmusik"
    if SERVICE.search(title):
        return "Gottesdienst"
    if MUSICAL_VESPER.search(title):
        return "Kirchenmusik"
    if "vesper" in title.casefold():
        return "Gottesdienst"
    if MUSIC.search(title) or music_program:
        return "Kirchenmusik"
    if FAMILY.search(title):
        return "Kinder & Familie"
    return "Gemeindeleben"


def exhibition_music(title, description, start):
    if not title.casefold().startswith("krippenausstellung"):
        return ""
    day = start.strftime("%d.%m.")
    for slot in DAILY_PROGRAM.finditer(description):
        if slot["date"] == day and MUSIC.search(slot["program"]):
            return f'{slot["time"]} Uhr: {slot["program"]}'
    return ""


def normalize_location(title, raw_venue):
    if isinstance(raw_venue, list):
        raw_venue = raw_venue[0] if raw_venue else {}
    raw_venue = raw_venue or {}
    venue = clean_text(raw_venue.get("venue"))
    venue = VENUE_ALIASES.get(name_key(venue), venue)
    separators = list(VENUE_SEPARATOR.finditer(title))
    if separators:
        first, last = separators[0], separators[-1]
        edges = (
            (title[:first.start()], title[first.end():]),
            (title[last.end():], title[:last.start()]),
        )
        for candidate, reduced in edges:
            canonical = VENUE_ALIASES.get(name_key(candidate), candidate if venue else "")
            if canonical and (not venue or name_key(canonical) == name_key(venue)):
                return reduced, venue or canonical
    if venue:
        return title, venue
    canonical = VENUE_ALIASES.get(name_key(title))
    if canonical:
        return title, canonical
    match = VENUE_MENTION.search(title)
    if match and (canonical := VENUE_ALIASES.get(name_key(match[1]))):
        return title, canonical
    for name in CHURCH_SLUGS:
        if name_key(title).endswith(name_key(name)):
            return title, name
    return title, ""


def event_time(local_value, utc_value=None):
    local = datetime.fromisoformat(local_value)
    if local.tzinfo is not None:
        return local.astimezone(BERLIN)
    berlin = local.replace(tzinfo=BERLIN).astimezone(timezone.utc).astimezone(BERLIN)
    if utc_value:
        utc = datetime.fromisoformat(utc_value)
        if utc.tzinfo is None:
            utc = utc.replace(tzinfo=timezone.utc)
        published = utc.astimezone(BERLIN)
        if published.replace(tzinfo=None) == local or berlin.replace(tzinfo=None) != local:
            return published
    return berlin


def normalize_event(event):
    raw_title = clean_text(event["title"])
    title, venue = normalize_location(raw_title, event.get("venue"))
    start = event_time(event["start_date"], event.get("utc_start_date"))
    end = event_time(event["end_date"], event.get("utc_end_date")) if event.get("end_date") else None
    if end is None or end.timestamp() == start.timestamp():
        end = (start.astimezone(timezone.utc) + timedelta(hours=1)).astimezone(BERLIN)
    if end.timestamp() < start.timestamp():
        raise ValueError(f"Event {event['id']}: end date precedes start date")
    blocks = [repair_calendar_wraps(block) for block in text_blocks(event.get("description"))]
    description = "\n\n".join(blocks)
    summary = repair_calendar_wraps(without_title(clean_text(event.get("excerpt")), title, raw_title))
    if not summary:
        summary = " ".join(filter(None, (without_title(block, title, raw_title) for block in blocks)))
    music_program = exhibition_music(title, " ".join(blocks), start)
    if music_program:
        summary = f'{music_program.rstrip(".")}. {summary}'
    return {
        "id": str(event["id"]),
        "title": title,
        "raw_title": raw_title,
        "date": start.date().isoformat(),
        "start_time": start.strftime("%H:%M"),
        "end_time": end.strftime("%H:%M"),
        "start_iso": start.isoformat(timespec="seconds"),
        "end_iso": end.isoformat(timespec="seconds"),
        "venue": venue,
        "church_slug": "neustaedter-kirche" if NEUSTAEDTER_TITLE.search(raw_title) else CHURCH_SLUGS.get(venue, ""),
        "category": classify(title, event.get("categories") or (), music_program=music_program),
        "excerpt": excerpt(summary, 260),
        "description": description,
        "url": clean_text(event["url"]),
    }


def normalize_post(post):
    date = event_time(post["date"], post.get("date_gmt")).date()
    title = clean_text(post["title"]["rendered"])
    paragraphs = text_blocks(post.get("content", {}).get("rendered"))
    lead_blocks = (without_title(paragraph, title) for paragraph in paragraphs)
    lead = next(
        (block for block in lead_blocks if block.endswith((".", "!", "?"))),
        without_title(clean_text(post.get("excerpt", {}).get("rendered")), title),
    )
    return {
        "id": post["id"],
        "date": date.isoformat(),
        "date_label": f"{date.day}. {MONTHS[date.month - 1]} {date.year}",
        "title": title,
        "excerpt": excerpt(lead, 220),
        "body": "\n\n".join(paragraphs),
        "category": classify(title, post=True),
        "url": clean_text(post["link"]),
    }


def fetch_json(url, **params):
    request = Request(
        f"{url}?{urlencode(params)}",
        headers={"User-Agent": "EschwegeRelaunchSync/1.0 (+https://ekeschwege.de)", "Accept": "application/json"},
    )
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def fetch_events():
    events = {}
    page = 1
    while True:
        result = fetch_json(EVENTS_URL, per_page=50, page=page)
        batch = result["events"]
        total_pages = int(result["total_pages"])
        if not batch and page < total_pages:
            raise ValueError(f"Event calendar returned an empty page ({page}/{total_pages})")
        events.update((event["id"], event) for event in batch)
        if page >= total_pages:
            return {"total": len(events), "events": list(events.values())}
        page += 1


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = path.stat().st_mode & 0o777 if path.exists() else 0o644
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        staging = Path(handle.name)
        try:
            json.dump(value, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.close()
            staging.chmod(mode)
            staging.replace(path)
        finally:
            staging.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-cache", action="store_true", help="read local raw files without network access")
    args = parser.parse_args()

    events_cache = CACHE / "tribe_events.json"
    posts_cache = CACHE / "wp_posts.json"
    try:
        if args.from_cache:
            raw_events = json.loads(events_cache.read_text(encoding="utf-8"))
            raw_posts = json.loads(posts_cache.read_text(encoding="utf-8"))
        else:
            raw_events = fetch_events()
            raw_posts = fetch_json(POSTS_URL, per_page=10, orderby="date", order="desc")

        events = [
            normalize_event(event) for event in raw_events["events"]
            if event.get("status", "publish") == "publish" and not event.get("hide_from_listings")
        ]
        events.sort(key=lambda event: (datetime.fromisoformat(event["start_iso"]), event["id"]))
        recent_posts = sorted(
            (post for post in raw_posts if post.get("status", "publish") == "publish"),
            key=lambda post: (post["date"], post["id"]),
            reverse=True,
        )[:6]
        posts = [normalize_post(post) for post in recent_posts]
        synced_at = datetime.now(BERLIN).isoformat(timespec="seconds")
        if not args.from_cache:
            write_json(events_cache, raw_events)
            write_json(posts_cache, raw_posts)
        write_json(DATA / "events.json", {
            "synced_at": synced_at, "source": EVENTS_URL, "timezone": BERLIN.key, "events": events,
        })
        write_json(DATA / "posts.json", {"synced_at": synced_at, "posts": posts})
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Sync failed: {error}\n")

    print(f"Synced {len(events)} events and {len(posts)} posts "
          f"from {'cache' if args.from_cache else 'WordPress'}.")


if __name__ == "__main__":
    main()
