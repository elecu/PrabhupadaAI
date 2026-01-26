from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import yaml


@dataclass
class CrawlConfig:
    user_agent: str = "prabhupada-rag-bot/0.1"
    sleep_seconds: float = 0.8
    timeout_seconds: float = 25.0
    max_pages: int = 2000


@dataclass
class IndexConfig:
    embed_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    chunk_chars: int = 1400
    chunk_overlap: int = 200
    top_k: int = 6
    min_score: float = 0.28


@dataclass
class ChatConfig:
    strict: bool = True
    answer_language: str = "es"
    max_citations: int = 6


@dataclass
class AppConfig:
    raw_dir: Path = Path("data/raw")
    index_dir: Path = Path("data/index")
    crawl: CrawlConfig = CrawlConfig()
    index: IndexConfig = IndexConfig()
    chat: ChatConfig = ChatConfig()


def load_config(path: str | Path = "config/default.yaml") -> AppConfig:
    p = Path(path)
    data = yaml.safe_load(p.read_text(encoding="utf-8"))

    c = AppConfig()
    c.raw_dir = Path(data["data"]["raw_dir"])
    c.index_dir = Path(data["data"]["index_dir"])

    crawl = data.get("crawl", {})
    c.crawl = CrawlConfig(
        user_agent=crawl.get("user_agent", c.crawl.user_agent),
        sleep_seconds=float(crawl.get("sleep_seconds", c.crawl.sleep_seconds)),
        timeout_seconds=float(crawl.get("timeout_seconds", c.crawl.timeout_seconds)),
        max_pages=int(crawl.get("max_pages", c.crawl.max_pages)),
    )

    idx = data.get("index", {})
    c.index = IndexConfig(
        embed_model=idx.get("embed_model", c.index.embed_model),
        chunk_chars=int(idx.get("chunk_chars", c.index.chunk_chars)),
        chunk_overlap=int(idx.get("chunk_overlap", c.index.chunk_overlap)),
        top_k=int(idx.get("top_k", c.index.top_k)),
        min_score=float(idx.get("min_score", c.index.min_score)),
    )

    chat = data.get("chat", {})
    c.chat = ChatConfig(
        strict=bool(chat.get("strict", c.chat.strict)),
        answer_language=chat.get("answer_language", c.chat.answer_language),
        max_citations=int(chat.get("max_citations", c.chat.max_citations)),
    )
    return c
