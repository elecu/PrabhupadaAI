from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import json
import numpy as np

from prab_bot.index.faiss_index import load_index
from prab_bot.index.embeddings import embed_texts


@dataclass
class RetrievedChunk:
    score: float
    chunk: dict


class Retriever:
    def __init__(self, index_dir: Path, embed_model: str):
        self.index_dir = Path(index_dir)
        self.embed_model = embed_model
        self.index = load_index(self.index_dir / "index.faiss")
        self.chunks_path = self.index_dir / "chunks.jsonl"
        self.chunks = self._load_chunks(self.chunks_path)

    @staticmethod
    def _load_chunks(path: Path) -> list[dict]:
        items = []
        with path.open("r", encoding="utf-8") as f:
            for ln in f:
                ln = ln.strip()
                if not ln:
                    continue
                items.append(json.loads(ln))
        return items

    def search(self, query: str, top_k: int = 6) -> list[RetrievedChunk]:
        q_emb = embed_texts([query], self.embed_model)  # (1, d), normalized
        scores, idxs = self.index.search(q_emb, top_k)
        out: list[RetrievedChunk] = []
        for s, i in zip(scores[0].tolist(), idxs[0].tolist()):
            if i < 0:
                continue
            out.append(RetrievedChunk(score=float(s), chunk=self.chunks[i]))
        return out
