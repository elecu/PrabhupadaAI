from __future__ import annotations
from pathlib import Path
import json
import numpy as np


def build_faiss(embeddings: np.ndarray):
    import faiss
    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)  # cosine similarity if embeddings normalized
    index.add(embeddings)
    return index


def save_index(index, index_path: Path):
    import faiss
    index_path.parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(index_path))


def load_index(index_path: Path):
    import faiss
    return faiss.read_index(str(index_path))
