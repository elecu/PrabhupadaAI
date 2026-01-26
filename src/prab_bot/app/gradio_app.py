from __future__ import annotations
import argparse
from pathlib import Path
import gradio as gr

from prab_bot.config import load_config
from prab_bot.chat.retriever import Retriever
from prab_bot.chat.grounded_answer import answer_strict


def run(index_dir: str, config_path: str, strict_flag: bool):
    cfg = load_config(config_path)
    strict = strict_flag or cfg.chat.strict
    retr = Retriever(Path(index_dir), cfg.index.embed_model)

    def chat_fn(message: str, history: list[tuple[str, str]]):
        hits = retr.search(message, top_k=cfg.index.top_k)
        retrieved = []
        for h in hits:
            d = dict(h.chunk)
            d["_score"] = h.score
            retrieved.append(d)

        ans = answer_strict(
            query=message,
            retrieved=retrieved,
            min_score=cfg.index.min_score,
            strict=strict,
            max_citations=cfg.chat.max_citations,
            llm=None,  # plug in LLM later
            answer_language=cfg.chat.answer_language,
        )
        return ans.text

    demo = gr.ChatInterface(
        fn=chat_fn,
        title="Prabhupada RAG Bot (base)",
        description="Respuestas ancladas a citas. Si no hay evidencia, no inventa.",
    )
    demo.launch()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--index-dir", default="data/index")
    ap.add_argument("--config", default="config/default.yaml")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()
    run(args.index_dir, args.config, args.strict)


if __name__ == "__main__":
    main()
