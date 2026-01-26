# Prabhupada RAG Bot (base) — Español, escalable a múltiples idiomas

Este repo es una **base funcional** para un chatbot “anclado” (grounded) en textos de Śrīla Prabhupāda:

- **Descarga** textos desde VedaBase y Vanipedia (crawling con rate-limit y reanudación).
- **Normaliza** y guarda en un formato **JSONL** (fácil de ampliar a otros idiomas).
- **Indexa** con embeddings + FAISS (búsqueda semántica).
- **Responde en modo estricto**: si no hay evidencia textual suficiente, responde “no encuentro un pasaje…”.  
- Opcional: usar un LLM (Mistral GGUF con llama.cpp, o OpenAI) para redactar, **pero siempre con citas**.

> Importante: revisa permisos/uso del contenido que descargues. Este proyecto incluye rate-limit y un crawler conservador, pero tú eres responsable de cumplir términos/robots/licencias.

## Estructura

- `src/prab_bot/` código del proyecto (ingesta, indexado, chat)
- `scripts/` scripts “listos para correr”
- `data/` (vacío) carpeta sugerida para datos locales (no se sube a GitHub)
- `docs/` formato de datos, roadmap, notas

## 0) Requisitos

- Python 3.10+ (recomendado 3.11)
- Para Colab: basta con ejecutar los comandos en `notebooks/01_colab_quickstart.ipynb`.

## 1) Instalación (local o Colab)

### Core (crawler + index + chat sin LLM)
```bash
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -r requirements.txt
pip install -e .
```

### UI web (Gradio)
```bash
pip install -r requirements-app.txt
```

### LLM opcional (Mistral GGUF via llama.cpp / OpenAI)
```bash
pip install -r requirements-llm.txt
```

## 2) Descargar contenido

### VedaBase (English /en/)
Descarga empezando desde la librería y siguiendo links bajo `/en/library/`:
```bash
python scripts/download_vedabase.py --lang en --out data/raw/vedabase_en.jsonl --max-pages 2000 --sleep 0.8
```

### Vanipedia (MediaWiki)
Descarga páginas bajo `/wiki/`:
```bash
python scripts/download_vanipedia.py --out data/raw/vanipedia.jsonl --max-pages 5000 --sleep 0.8
```

> Tip: para pruebas rápidas, baja pocas páginas con `--max-pages 50`.

## 3) Construir índice

```bash
python scripts/build_index.py       --inputs data/raw/vedabase_en.jsonl data/raw/vanipedia.jsonl       --index-dir data/index       --embed-model sentence-transformers/all-MiniLM-L6-v2       --chunk-chars 1400 --chunk-overlap 200
```

## 4) Chat (CLI)

```bash
python scripts/chat_cli.py --index-dir data/index --strict
```

## 5) Chat (Web local, Gradio)

```bash
python -m prab_bot.app.gradio_app --index-dir data/index --strict
```

## 6) “Modo Prabhupāda” y preguntas modernas (IA, etc.)

El bot está diseñado para:
- **No inventar**: si no hay citas suficientes, devuelve “No encuentro un pasaje…”.
- Si hay material relacionado, puede:
  1) decir explícitamente “no se habló literalmente de X”, y
  2) presentar principios cercanos **citando** textos (fecha/lugar si aplica).

Mira `docs/ROADMAP.md` para el plan de multilanguage y mezcla “cita en idioma + traducción” de clases.
