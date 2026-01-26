#!/usr/bin/env python3
from __future__ import annotations
import argparse
from pathlib import Path

from prab_bot.config import load_config
from prab_bot.utils.http import HttpClient
from prab_bot.ingest.crawl import crawl
from prab_bot.ingest.vedabase import allowed_vedabase, parse_vedabase_page


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", default="en", help="Idioma en vedabase: en, es, etc.")
    ap.add_argument("--out", required=True, help="Salida JSONL")
    ap.add_argument("--max-pages", type=int, default=None)
    ap.add_argument("--sleep", type=float, default=None)
    ap.add_argument("--config", default="config/default.yaml")
    ap.add_argument("--checkpoint", default=None, help="Archivo checkpoint para reanudar")
    args = ap.parse_args()

    cfg = load_config(args.config)
    max_pages = args.max_pages if args.max_pages is not None else cfg.crawl.max_pages
    sleep = args.sleep if args.sleep is not None else cfg.crawl.sleep_seconds

    seeds = [
        f"https://vedabase.io/{args.lang}/library/",
        f"https://vedabase.io/{args.lang}/library/transcripts/",
        f"https://vedabase.io/{args.lang}/library/letters/",
    ]

    http = HttpClient(cfg.crawl.user_agent, timeout_seconds=cfg.crawl.timeout_seconds, sleep_seconds=sleep)
    out_jsonl = Path(args.out)
    checkpoint = Path(args.checkpoint) if args.checkpoint else out_jsonl.with_suffix(".checkpoint.json")

    crawl(
        seeds=seeds,
        http=http,
        out_jsonl=out_jsonl,
        allowed=lambda u: allowed_vedabase(u, lang=args.lang),
        parse_page=lambda u, h: parse_vedabase_page(u, h, lang=args.lang),
        max_pages=max_pages,
        checkpoint_path=checkpoint,
    )


if __name__ == "__main__":
    main()
