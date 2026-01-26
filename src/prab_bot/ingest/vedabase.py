from __future__ import annotations
import re
from datetime import datetime, timezone
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from prab_bot.ingest.normalize import soup_to_main_text
from prab_bot.utils.text import sha1_id


_TYPE_PATTERNS = [
    ("transcript", re.compile(r"/en/library/transcripts/")),
    ("letter", re.compile(r"/en/library/letters/")),
]


def allowed_vedabase(url: str, lang: str = "en") -> bool:
    p = urlparse(url)
    if p.netloc != "vedabase.io":
        return False
    return p.path.startswith(f"/{lang}/library")


def _infer_type(url: str) -> str:
    for t, pat in _TYPE_PATTERNS:
        if pat.search(url):
            return t
    return "book"


def parse_vedabase_page(url: str, html: str, lang: str = "en") -> dict | None:
    soup = BeautifulSoup(html, "lxml")
    title = None
    h1 = soup.find("h1")
    if h1:
        title = h1.get_text(strip=True)
    if not title:
        title = soup.title.get_text(strip=True) if soup.title else url

    text = soup_to_main_text(soup)

    # Skip navigation/list pages with too little text
    if len(text) < 400:
        return None

    meta = {"type": _infer_type(url)}

    # Pull metadata from visible labels (works even if layout changes)
    # We'll look for patterns in the cleaned text
    # Examples: "Type: Bhagavad-gita" / "Dated: February 19th 1966" / "Location: New York"
    def find_line(prefix: str) -> str | None:
        for ln in text.split("\n"):
            if ln.startswith(prefix):
                return ln[len(prefix):].strip()
        return None

    t = find_line("Type:")
    d = find_line("Dated:")
    loc = find_line("Location:")
    if t:
        meta["type_detail"] = t
    if d:
        meta["dated_raw"] = d
    if loc:
        meta["location"] = loc

    rec = {
        "id": sha1_id(url),
        "url": url,
        "source": "vedabase",
        "language": lang,
        "title": title,
        "text": text,
        "meta": meta,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
    }
    return rec
