#!/usr/bin/env python3
"""Fetch official WordPress API data from ekeschwege.de and self-hosted OFL webfonts."""

import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "scripts" / "raw_cache"
FONTS = ROOT / "dist" / "fonts"
CACHE.mkdir(parents=True, exist_ok=True)
FONTS.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "EschwegeRelaunchSync/1.0 (+https://ekeschwege.de)"}


def fetch_bytes(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def fetch_json(url: str):
    return json.loads(fetch_bytes(url).decode("utf-8"))


def main():
    # 1. Fetch all pages of Tribe Events
    all_events = []
    page = 1
    while True:
        url = f"https://ekeschwege.de/wp-json/tribe/events/v1/events?per_page=50&page={page}"
        data = fetch_json(url)
        events = data.get("events", [])
        all_events.extend(events)
        total_pages = int(data.get("total_pages", 1))
        print(f"Events page {page}/{total_pages}: {len(events)} items")
        if page >= total_pages or not events:
            break
        page += 1
    (CACHE / "tribe_events.json").write_text(
        json.dumps({"total": len(all_events), "events": all_events}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # 2. Fetch WP Pages (all official pages: churches, pfarrerinnen, kitas, musik, klinikseelsorge, ev-forum, kirchenvorstand, mediathek...)
    pages = fetch_json("https://ekeschwege.de/wp-json/wp/v2/pages?per_page=100")
    print(f"WP pages fetched: {len(pages)}")
    (CACHE / "wp_pages.json").write_text(json.dumps(pages, ensure_ascii=False, indent=2), encoding="utf-8")

    # 3. Fetch latest WP Posts
    posts = fetch_json("https://ekeschwege.de/wp-json/wp/v2/posts?per_page=10")
    print(f"WP posts fetched: {len(posts)}")
    (CACHE / "wp_posts.json").write_text(json.dumps(posts, ensure_ascii=False, indent=2), encoding="utf-8")

    # 4. Fetch self-hosted SIL OFL fonts (Newsreader + Plus Jakarta Sans, latin + latin-ext)
    font_files = {
        "newsreader-latin-wght-normal.woff2": "https://cdn.jsdelivr.net/npm/@fontsource-variable/newsreader/files/newsreader-latin-wght-normal.woff2",
        "newsreader-latin-ext-wght-normal.woff2": "https://cdn.jsdelivr.net/npm/@fontsource-variable/newsreader/files/newsreader-latin-ext-wght-normal.woff2",
        "newsreader-latin-wght-italic.woff2": "https://cdn.jsdelivr.net/npm/@fontsource-variable/newsreader/files/newsreader-latin-wght-italic.woff2",
        "newsreader-latin-ext-wght-italic.woff2": "https://cdn.jsdelivr.net/npm/@fontsource-variable/newsreader/files/newsreader-latin-ext-wght-italic.woff2",
        "plus-jakarta-sans-latin-wght-normal.woff2": "https://cdn.jsdelivr.net/npm/@fontsource-variable/plus-jakarta-sans/files/plus-jakarta-sans-latin-wght-normal.woff2",
        "plus-jakarta-sans-latin-ext-wght-normal.woff2": "https://cdn.jsdelivr.net/npm/@fontsource-variable/plus-jakarta-sans/files/plus-jakarta-sans-latin-ext-wght-normal.woff2",
    }
    for filename, url in font_files.items():
        try:
            content = fetch_bytes(url, timeout=20)
            (FONTS / filename).write_bytes(content)
            print(f"Font saved: {filename} ({len(content)} bytes)")
        except Exception as exc:
            print(f"Font skipped ({filename}): {exc}")


if __name__ == "__main__":
    main()
