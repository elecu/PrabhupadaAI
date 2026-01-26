    from __future__ import annotations
    from dataclasses import dataclass
    from typing import Optional, Sequence


    @dataclass
    class Answer:
        text: str
        citations: list[dict]
        used_llm: bool


    def _format_citation(c: dict) -> str:
        # Compact citation string
        parts = [c.get("title") or ""]
        if c.get("meta", {}).get("date"):
            parts.append(c["meta"]["date"])
        if c.get("meta", {}).get("location"):
            parts.append(c["meta"]["location"])
        u = c.get("url", "")
        return f"- { ' — '.join([p for p in parts if p]) }\n  {u}"


    def answer_strict(
        query: str,
        retrieved: Sequence[dict],
        min_score: float,
        strict: bool = True,
        max_citations: int = 6,
        llm=None,
        answer_language: str = "es",
    ) -> Answer:
        # Filter by score threshold
        kept = [r for r in retrieved if float(r.get("_score", 0.0)) >= min_score]

        if strict and not kept:
            msg_es = (
                "No encuentro un pasaje suficientemente relacionado en el corpus disponible. "
                "Si quieres, puedo intentar con otra formulación de la pregunta o ampliar el corpus descargado."
            )
            msg_en = (
                "I can’t find a sufficiently related passage in the available corpus. "
                "If you want, rephrase the question or expand the downloaded corpus."
            )
            return Answer(text=(msg_es if answer_language == "es" else msg_en), citations=[], used_llm=False)

        # Prepare citations
        citations = []
        for r in kept[:max_citations]:
            c = {
                "title": r.get("title"),
                "url": r.get("url"),
                "source": r.get("source"),
                "language": r.get("language"),
                "meta": r.get("meta", {}),
                "chunk_id": r.get("chunk_id"),
            }
            citations.append(c)

        # If no LLM, return extractive answer (quotes)
        if llm is None:
            blocks = []
            for r in kept[:max_citations]:
                blocks.append(r["text"].strip())
            header = "Evidencia encontrada (fragmentos):\n\n" if answer_language == "es" else "Evidence (snippets):\n\n"
            refs = "\n".join(_format_citation(c) for c in citations)
            body = "\n\n---\n\n".join(blocks)
            return Answer(text=header + body + "\n\nCitas:\n" + refs, citations=citations, used_llm=False)

        # With LLM: force grounded answer
        # NOTE: we still show citations after answer
        system = (
            "Eres un asistente que SOLO puede responder usando la evidencia proporcionada. "
            "No inventes. Si la evidencia no cubre la pregunta, dilo claramente."
            if answer_language == "es"
            else
            "You must answer ONLY using the provided evidence. Do not add outside knowledge. "
            "If evidence doesn't cover the question, say so."
        )

        evidence = "\n\n".join([f"[{i+1}] {r['text']}" for i, r in enumerate(kept[:max_citations])])
        prompt = (
            f"{system}\n\nPregunta: {query}\n\nEVIDENCIA:\n{evidence}\n\n"
            "Instrucciones:
"
            "- Responde en español.
"
            "- Si el tema es moderno (p.ej. IA) y no aparece literalmente, dilo.
"
            "- Cita números [1], [2] cuando uses evidencia.
"
        )

        ans = llm.generate(prompt)
        refs = "\n".join(_format_citation(c) for c in citations)
        return Answer(text=ans.strip() + "\n\nCitas:\n" + refs, citations=citations, used_llm=True)
