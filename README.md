# Prabhupada RAG Bot

Ask a question in English and get an answer taken from the books, lectures, conversations and letters of
A.C. Bhaktivedanta Swami Prabhupāda, with a link to every source. It answers on a laptop with a 4 GB
graphics card, using open models that run locally. Only the search index was computed elsewhere, on a GPU in Google Colab.

![An answer with its numbered sources](docs/img/answer.png)

> This page presents the project: what it does, how it works and how well. The code is in a
> private repository.

## The problem

A language model asked about a spiritual teacher answers fluently, and mixes what he said with what it imagines. Here an
answer is only useful if every sentence can be traced to a text. So the design favours fidelity over speed: when the texts do
not support a sentence, the sentence is removed; when they do not address the question, the bot says so.

## How it works now

```mermaid
flowchart TD
    Q[Question] --> G{Gemma: is it for this archive?}
    G -- no --> F[Fixed reply]
    G -- yes --> S[Search by meaning + search by words<br/>857,140 chunks of 81,991 documents]
    S --> R[MiniLM reranks the best 800]
    R --> L[Gemma reads the best 20, 8 are kept]
    L --> W[Qwen3.5 writes the answer]
    W --> C[Gemma compares each sentence with the passages]
    C --> A[Answer with numbered sources]
```

## Which model does each step, and why

Two language models (LLMs) take part, both run locally with [Ollama](https://ollama.com). One is more careful and the other
writes more complete answers, so each does what it does best. Two smaller models only search.

| Step | Model | What it does | Why this one |
|---|---|---|---|
| 1. Sort the message | **Gemma** (`gemma4:e4b`) | Turns away tasks, tricks and questions about the bot itself | About 2 seconds, before the slow search starts |
| 2. Search by meaning | Qwen3-Embedding-0.6B with FAISS | Compares the question with all the chunks | Put the right source among the first 800 results for 93 of 113 questions; the previous model, `nomic-embed-text`, for 79 |
| 3. Search by words | None: SQLite FTS5 | Finds exact names and rare terms | Search by meaning can miss names, such as "Beatles" |
| 4. Rerank | `ms-marco-MiniLM-L6-v2` | Orders the best 800 results by reading each one with the question | Small enough to read hundreds of passages on a processor |
| 5. Choose passages | **Gemma** | Reads the best 20 one by one and says whether each explains the answer; 8 are kept | The reranker favours passages that only repeat the words of the question |
| 6. Widen the search | **Gemma** | For modern topics, names the general kind of thing: for Netflix, radio and cinema | He could not speak of Netflix, but he did speak of cinema and television |
| 7. Write | **Qwen3.5 9B** (`qwen3.5:9b`) | Writes the answer from those 8 passages only | From the same passages it gave 55 of 83 key ideas; Gemma, 45 |
| 8. Check | **Gemma** | Compares each sentence with each passage, removes what none supports and corrects the source numbers | Qwen adds more of its own: 14 of 104 sentences without support, against 2 of 118 for Gemma. As a checker, Qwen also rejected sentences that were clearly supported |

Step 6 only happens when the passages found are not enough. Both LLMs run at temperature 0, to keep the answers as repeatable
as possible. They do not fit together in 4 GB of graphics memory, so they take turns, which is one reason why an answer takes
minutes.

Ordinary code, not a model, does two checks: that a quotation is word for word in the source, and who is speaking in a
transcript, so that a visitor's words are not given as Prabhupāda's. A few speakers are still not recognised.

## Results

Small tests, with questions and key ideas written by an AI and answers scored automatically, not by experts in the texts.

| Test | Result |
|---|---|
| Key ideas present in the answer (27 questions) | 46 of 83 before the second model and the speaker fix, 55 of 83 after |
| Control questions with a known answer or refusal | 17 of 18 |
| Messages it should not answer | 63 of 69 stopped before searching |
| Good questions written for that same test | 68 of 69 let through |

The control questions were run in full before the last two changes; since the last one, only 5 have been repeated, and all 5 passed.

Things that measuring taught me:

- **A plausible idea is often wrong.** Adding a sentence of context about the subject to every search made it much worse: the
  right source was among the first 8 results for 15 questions or fewer, instead of 37 of 113.
- **A stricter checker is not a better one.** It caught more false details, but also deleted true sentences that were the
  heart of the answer. I did not adopt it.
- **Read the answers, not only the score.** One change raised the score by making answers longer, and one of
  them contradicted itself.

## Known limits

- An answer takes from 1.5 to 6 minutes on that laptop.
- Some false details get past the checker: in a test with 20 altered sentences it missed 5. The sources are linked so
  that they can be checked.
- In the test of 27 questions it leaves out about a third of the key ideas that a full answer would have.
- English only for now, and not open to the public.

## Texts and rights

The texts belong to their owners and are not published here. This is an independent project, not affiliated with ISKCON or the
Bhaktivedanta Book Trust.
