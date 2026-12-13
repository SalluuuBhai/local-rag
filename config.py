"""Settings for the local RAG project. Change values here, not in the code."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Where your study PDFs go, and where the search index is saved
PDF_DIR = BASE_DIR / "data" / "pdfs"
INDEX_FILE = BASE_DIR / "data" / "index.json"

# Ollama (runs on this laptop)
OLLAMA_URL = "http://localhost:11434"
CHAT_MODEL = "qwen3.5:4b"            # answers the question
EMBED_MODEL = "nomic-embed-text"     # turns text into vectors for searching

# Chunking: PDFs are split into overlapping pieces of text
CHUNK_SIZE = 1000      # characters per chunk
CHUNK_OVERLAP = 200    # characters shared between neighbouring chunks

# Retrieval: how many chunks to give the model per question
TOP_K = 4
MIN_SCORE = 0.30      # ignore chunks less similar than this (0..1)

# Model context window used for answers (keep moderate on 16 GB RAM)
NUM_CTX = 8192
