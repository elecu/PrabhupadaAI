# Roadmap (alto nivel)

1) ✅ Base RAG estricta (este repo)
2) Descarga masiva (con checkpoints) + limpieza mejorada por tipo (BG/SB/CC vs cartas vs clases)
3) Multi-idioma:
   - libros nativos en otros idiomas
   - clases: traducción automática + “cita” siempre en original con fecha/lugar
4) UI web más “bonita”:
   - login/whitelist para fase privada
   - analytics básico
5) Sustitución fácil del motor LLM:
   - Mistral-7B GGUF (local) -> OpenAI (API) sin tocar RAG
6) Evaluación automática:
   - tests de “no alucinar” (no responder sin evidencia)
