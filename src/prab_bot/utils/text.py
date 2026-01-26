from __future__ import annotations
import re


_WS = re.compile(r"[ \t\u00A0]+")
_NL = re.compile(r"\n{3,}")


def clean_text(s: str) -> str:
    # Normalize whitespace but preserve paragraphs
    s = s.replace("\r\n", "\n").replace("\r", "\n")
    lines = [ _WS.sub(" ", ln).strip() for ln in s.split("\n") ]
    # keep empty lines for paragraph breaks
    out = []
    for ln in lines:
        out.append(ln)
    s2 = "\n".join(out)
    s2 = _NL.sub("\n\n", s2)
    return s2.strip()


def sha1_id(s: str) -> str:
    import hashlib
    return hashlib.sha1(s.encode("utf-8")).hexdigest()
