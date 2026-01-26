#!/usr/bin/env python3
from __future__ import annotations
import argparse
import json
from pathlib import Path

import numpy as np
from rich.console import Console

from prab_bot.index.chunk import chunk_text
from prab_bot.index.embeddings import embed_texts
from prab_bot.index.faiss_index import build_faiss, save_index


def load_docs(paths: list[Path]) -> list[dict]:
    docs = []
    for p in paths:
        with p.open("r", encoding="utf-8") as f:
            for ln in f:
                ln = ln.strip()
                if not ln:
                    continue
                docs.append(json.loads(ln))
    return docs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", nargs="+", required=True, help="JSONL raw inputs")
    ap.add_argument("--index-dir", required=True)
    ap.add_argument("--embed-model", default="sentence-transformers/all-MiniLM-L6-v2")
    ap.add_argument("--chunk-chars", type=int, default=1400)
    ap.add_argument("--chunk-overlap", type=int, default=200)
    args = ap.parse_args()

    console = Console()
    in_paths = [Path(x) for x in args.inputs]
    index_dir = Path(args.index_dir)
    index_dir.mkdir(parents=True, exist_ok=True)

    docs = load_docs(in_paths)
    console.print(f"Docs cargados: {len(docs)}")

    chunks = []
    for d in docs:
        parts = chunk_text(d["text"], chunk_chars=args.chunk_chars, overlap=args.chunk_overlap)
        for i, t in enumerate(parts):
            chunks.append({
                "chunk_id": f"{d['id']}:{i:06d}",
                "doc_id": d["id"],
                "chunk_index": i,
                "text": t,
                "url": d.get("url"),
                "title": d.get("title"),
                "source": d.get("source"),
                "language": d.get("language"),
                "meta": d.get("meta", {}),
            })

    console.print(f"Chunks: {len(chunks)}")
    texts = [c["text"] for c in chunks]
    emb = embed_texts(texts, args.embed_model)
    console.print(f"Embeddings: {emb.shape}")

    index = build_faiss(emb)
    save_index(index, index_dir / "index.faiss")

    # Save chunks metadata
    with (index_dir / "chunks.jsonl").open("w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    console.print(f"Índice guardado en: {index_dir}")


if __name__ == "__main__":
    main()
