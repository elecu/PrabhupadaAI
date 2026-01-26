from __future__ import annotations
from dataclasses import dataclass
from typing import Callable, Iterable, Optional
from urllib.parse import urljoin, urlparse, urldefrag
import json
from pathlib import Path

from bs4 import BeautifulSoup

from prab_bot.utils.http import HttpClient
from prab_bot.utils.text import sha1_id


@dataclass
class CrawlResult:
    url: str
    status: str  # ok|skipped|error
    reason: str = ""


def _normalize_url(u: str) -> str:
    u, _frag = urldefrag(u)
    # strip trailing slash (except root)
    if u.endswith("/") and len(u) > 8:
        u = u[:-1]
    return u


def extract_links(html: str, base_url: str) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    links: list[str] = []
    for a in soup.find_all("a", href=True):
        href = a.get("href")
        if not href:
            continue
        absu = urljoin(base_url, href)
        links.append(_normalize_url(absu))
    return links


def save_checkpoint(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def load_checkpoint(path: Path) -> Optional[dict]:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def crawl(
    seeds: Iterable[str],
    http: HttpClient,
    out_jsonl: Path,
    allowed: Callable[[str], bool],
    parse_page: Callable[[str, str], Optional[dict]],
    max_pages: int = 2000,
    checkpoint_path: Optional[Path] = None,
    log_every: int = 25,
) -> None:
    out_jsonl.parent.mkdir(parents=True, exist_ok=True)

    visited: set[str] = set()
    queue: list[str] = []

    if checkpoint_path:
        ck = load_checkpoint(checkpoint_path)
        if ck:
            visited = set(ck.get("visited", []))
            queue = ck.get("queue", [])
    if not queue:
        queue = [_normalize_url(s) for s in seeds]

    n_fetched = 0
    with out_jsonl.open("a", encoding="utf-8") as f:
        while queue and n_fetched < max_pages:
            url = queue.pop(0)
            if url in visited:
                continue
            visited.add(url)
            if not allowed(url):
                continue

            try:
                resp = http.get(url)
                html = resp.text
            except Exception as e:
                # checkpoint even on errors
                if checkpoint_path:
                    save_checkpoint(checkpoint_path, {"visited": sorted(visited), "queue": queue})
                continue

            # enqueue discovered links
            try:
                for link in extract_links(html, url):
                    if link not in visited and allowed(link):
                        queue.append(link)
            except Exception:
                pass

            record = parse_page(url, html)
            if record:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")

            n_fetched += 1
            if checkpoint_path and (n_fetched % log_every == 0):
                save_checkpoint(checkpoint_path, {"visited": sorted(visited), "queue": queue})

    if checkpoint_path:
        save_checkpoint(checkpoint_path, {"visited": sorted(visited), "queue": queue})
