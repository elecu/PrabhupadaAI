from __future__ import annotations
from bs4 import BeautifulSoup

from prab_bot.utils.text import clean_text


def soup_to_main_text(soup: BeautifulSoup) -> str:
    # Remove common non-content areas
    for tag in soup.select("nav, header, footer, aside, script, style"):
        tag.decompose()
    # Prefer <main> / <article>
    main = soup.find("main")
    if main is None:
        main = soup.find("article")
    if main is None:
        # MediaWiki content
        main = soup.select_one("#mw-content-text")
    if main is None:
        main = soup.body or soup

    text = main.get_text("\n", strip=True)
    return clean_text(text)
