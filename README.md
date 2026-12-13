# Local RAG — Ask Your Study PDFs

A private, offline study assistant. It answers your questions **only from your own PDFs**
and shows the file and page each answer came from. Everything runs on this laptop with
Ollama — free, no API key, no data leaves the machine.

## How it works

```
PDFs ─► loader (text per page) ─► chunker (1000-char pieces)
     ─► nomic-embed-text (vectors) ─► data/index.json
Question ─► embed ─► cosine search (top 4 chunks) ─► qwen3.5:4b ─► answer + sources
```

| File | Job |
|---|---|
| `config.py` | All settings (models, chunk size, top-k) |
| `rag/loader.py` | Reads PDF text page by page |
| `rag/chunker.py` | Splits text into overlapping chunks |
| `rag/ollama_client.py` | Calls Ollama's local API (embed + chat) |
| `rag/store.py` | Saves vectors and finds the most similar chunks |
| `ingest.py` | Builds/updates the index from `data/pdfs` |
| `chat.py` | Question-and-answer loop with sources |

## Setup (once)

1. Make sure Ollama is running and `qwen3.5:4b` is installed (`ollama list`).
2. Double-click **`setup.bat`** — creates `.venv`, installs `pypdf`, pulls `nomic-embed-text`.

## Use

1. Copy your PDFs into `data\pdfs`.
2. Double-click **`run.bat`** — indexes new PDFs, then opens the chat.

Or from PowerShell in this folder:

```powershell
.venv\Scripts\activate
python ingest.py          # after adding PDFs
python chat.py            # chat
python chat.py "Explain RAG in simple words"
```

## Tips

- Scanned PDFs (images only) have no text; they need OCR first.
- Answers too short or missing info? Raise `TOP_K` in `config.py` to 6.
- Too slow? Lower `NUM_CTX` to 4096 or use a smaller chat model.
- `python ingest.py --reset` rebuilds the whole index.

## Next steps (to grow your skills)

1. Swap `rag/store.py` for **ChromaDB** or **Qdrant** (Docker).
2. Add a web UI with **Streamlit** or **Gradio**.
3. Wrap it in a **FastAPI** endpoint and call it from **n8n**.
4. Measure answer quality with a small question set (RAG evaluation).
