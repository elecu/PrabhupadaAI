from __future__ import annotations
import argparse
from pathlib import Path

from rich.console import Console
from rich.markdown import Markdown

from prab_bot.config import load_config
from prab_bot.chat.retriever import Retriever
from prab_bot.chat.grounded_answer import answer_strict


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--index-dir", default="data/index")
    ap.add_argument("--config", default="config/default.yaml")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    cfg = load_config(args.config)
    strict = args.strict or cfg.chat.strict

    console = Console()
    retr = Retriever(Path(args.index_dir), cfg.index.embed_model)

    console.print("[bold]Prabhupada RAG Bot (CLI)[/bold]  (Ctrl+C para salir)")
    while True:
        try:
            q = console.input("\n[bold cyan]Tú[/bold cyan]> ").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\nAdiós.")
            break
        if not q:
            continue

        hits = retr.search(q, top_k=cfg.index.top_k)
        # Attach score into dict for answer_strict
        retrieved = []
        for h in hits:
            d = dict(h.chunk)
            d["_score"] = h.score
            retrieved.append(d)

        ans = answer_strict(
            query=q,
            retrieved=retrieved,
            min_score=cfg.index.min_score,
            strict=strict,
            max_citations=cfg.chat.max_citations,
            llm=None,
            answer_language=cfg.chat.answer_language,
        )
        console.print(Markdown(f"\n### Respuesta\n\n{ans.text}"))


if __name__ == "__main__":
    main()
