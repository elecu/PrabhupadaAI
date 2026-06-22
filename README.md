# Prabhupada RAG Bot

A retrieval-augmented generation (RAG) pipeline that builds a grounded question-answering bot over Śrīla Prabhupāda's texts. The project demonstrates an end-to-end data workflow: web crawling, text normalisation, semantic indexing, and strict citation-based retrieval.

## What it does

- **Collects** source texts from VedaBase and Vanipedia via a rate-limited, resumable crawler.
- **Normalises** raw content into a consistent JSONL schema, extensible to multiple languages.
- **Indexes** the corpus using sentence-transformer embeddings and FAISS for semantic search.
- **Answers strictly from evidence**: if no sufficient passage is retrieved, the bot reports that no answer was found rather than guessing.
- **Optionally drafts answers with an LLM** (local Mistral GGUF via llama.cpp, or OpenAI), always with citations to source passages.

> The crawler is conservative and rate-limited, but users are responsible for complying with the terms, robots.txt, and licensing of any content they download.

## How it is built

- `src/prab_bot/ingest/` — crawling and data collection (VedaBase, Vanipedia)
- `src/prab_bot/index/` — chunking, embedding, and FAISS index construction
- `src/prab_bot/chat/` — retrieval and strict-mode answer generation
- `src/prab_bot/llm/` — optional LLM backends (llama.cpp / OpenAI) for response drafting
- `src/prab_bot/app/` — Gradio web interface
- `scripts/` — runnable entry points for each pipeline stage
- `data/` — local data directory (not version-controlled); see [`data/README.md`](data/README.md)
- `docs/` — data format reference and project roadmap

**Stack**: Python, FAISS, sentence-transformers, llama.cpp / OpenAI API, Gradio.

## Requirements

- Python 3.10+ (3.11 recommended)
- For a quick start in Google Colab, use `notebooks/01_colab_quickstart.ipynb`

## Installation

### Core (crawler, index, chat without LLM)
```bash
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -r requirements.txt
pip install -e .
```

### Web UI (Gradio)
```bash
pip install -r requirements-app.txt
```

### Optional LLM support (Mistral GGUF via llama.cpp / OpenAI)
```bash
pip install -r requirements-llm.txt
```

## Usage

### 1. Download source content

VedaBase (English):
```bash
python scripts/download_vedabase.py --lang en --out data/raw/vedabase_en.jsonl --max-pages 2000 --sleep 0.8
```

Vanipedia:
```bash
python scripts/download_vanipedia.py --out data/raw/vanipedia.jsonl --max-pages 5000 --sleep 0.8
```

Use a lower `--max-pages` for quick test runs.

### 2. Build the index
```bash
python scripts/build_index.py \
    --inputs data/raw/vedabase_en.jsonl data/raw/vanipedia.jsonl \
    --index-dir data/index \
    --embed-model sentence-transformers/all-MiniLM-L6-v2 \
    --chunk-chars 1400 --chunk-overlap 200
```

### 3. Chat via CLI
```bash
python scripts/chat_cli.py --index-dir data/index --strict
```

### 4. Chat via web interface (Gradio)
```bash
python -m prab_bot.app.gradio_app --index-dir data/index --strict
```

## Design principle: grounded answers

The bot is designed not to fabricate information:

- If retrieved evidence is insufficient, it states that no relevant passage was found.
- If related material exists but does not address the question directly, it can note this explicitly and present the closest relevant principles, citing the source passages.

See [`docs/ROADMAP.md`](docs/ROADMAP.md) for plans on multi-language support and combined citation/translation output.

## License

See [LICENSE](LICENSE).
