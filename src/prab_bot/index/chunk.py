from __future__ import annotations
from typing import Iterable


def chunk_text(text: str, chunk_chars: int = 1400, overlap: int = 200) -> list[str]:
    # Simple character-based chunking that respects paragraph boundaries when possible.
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    buf = ""
    for p in paras:
        if not buf:
            buf = p
        elif len(buf) + 2 + len(p) <= chunk_chars:
            buf = buf + "\n\n" + p
        else:
            chunks.append(buf)
            # overlap: take tail
            if overlap > 0 and len(buf) > overlap:
                tail = buf[-overlap:]
                buf = tail + "\n\n" + p
            else:
                buf = p
    if buf:
        chunks.append(buf)
    # Final trim: enforce max length
    out = []
    for c in chunks:
        if len(c) <= chunk_chars:
            out.append(c)
        else:
            # hard split
            for i in range(0, len(c), chunk_chars - overlap):
                out.append(c[i:i+chunk_chars].strip())
    return [c.strip() for c in out if c.strip()]
