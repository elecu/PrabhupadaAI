from __future__ import annotations
from typing import List
import numpy as np


def embed_texts(texts: list[str], model_name: str) -> np.ndarray:
    # Lazy import (keeps import time small)
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(model_name)
    emb = model.encode(texts, show_progress_bar=True, convert_to_numpy=True, normalize_embeddings=True)
    return emb.astype("float32")
