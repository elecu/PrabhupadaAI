from __future__ import annotations
from datetime import datetime, timezone
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from prab_bot.ingest.normalize import soup_to_main_text
from prab_bot.utils.text import sha1_id


def allowed_vanipedia(url: str) -> bool:
    p = urlparse(url)
    if p.netloc != "vanipedia.org":
        return False
    # Keep it conservative: only wiki pages
    return p.path.startswith("/wiki/")


def parse_vanipedia_page(url: str, html: str) -> dict | None:
    soup = BeautifulSoup(html, "lxml")
    title = None
    h1 = soup.find("h1")
    if h1:
        title = h1.get_text(strip=True)
    if not title:
        title = soup.title.get_text(strip=True) if soup.title else url

    text = soup_to_main_text(soup)
    if len(text) < 300:
        return None

    rec = {
        "id": sha1_id(url),
        "url": url,
        "source": "vanipedia",
        "language": "en",  # wiki is multi, but this repo starts with en; you can change later.
        "title": title,
        "text": text,
        "meta": {"type": "wiki"},
        "fetched_at": datetime.now(timezone.utc).isoformat(),
    }
    return rec
