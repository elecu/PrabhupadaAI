# Formato de datos (JSONL)

Todo se guarda en **JSONL** (un JSON por línea), para ser:
- fácil de versionar parcialmente,
- fácil de procesar por streams,
- fácil de mezclar idiomas/sources.

## 1) Documentos crudos: `data/raw/*.jsonl`

Cada línea:

```json
{
  "id": "sha1(url)",
  "url": "https://...",
  "source": "vedabase|vanipedia",
  "language": "en",
  "title": "...",
  "text": "texto limpio...",
  "meta": {
    "type": "book|chapter|text|transcript|letter|wiki",
    "work": "bg|sb|cc|... (si aplica)",
    "date": "1966-02-19 (si aplica)",
    "location": "New York (si aplica)",
    "audio_url": "https://...mp3 (si aplica)"
  },
  "fetched_at": "2026-01-25T12:00:00Z"
}
```

## 2) Chunks: `data/index/chunks.jsonl`

Cada chunk:

```json
{
  "chunk_id": "docid:000123",
  "doc_id": "sha1(url)",
  "chunk_index": 123,
  "text": "fragmento...",
  "url": "...",
  "title": "...",
  "source": "...",
  "language": "en",
  "meta": { ... }
}
```

## 3) Índice FAISS

- `data/index/index.faiss` (FAISS)
- `data/index/embeddings.npy` (opcional, cache)
- `data/index/chunks.jsonl` (metadatos por chunk)

## Multi-idioma (plan)

- `language` separa contenido por idioma.
- En clases/transcripts, si más adelante haces traducciones, se recomienda guardar:
  - `text_original` y `text_translation` (o guardar 2 docs ligados por `meta.translation_of`).
