"""Step 1: read every PDF in data/pdfs, chunk it, embed it, save the index.

Run again any time you add or change PDFs; unchanged files are skipped.
Usage:  python ingest.py          (update the index)
        python ingest.py --reset  (rebuild everything from scratch)
"""
import sys

import config
from rag.chunker import chunk_pages
from rag.loader import find_pdfs, load_pdf
from rag.ollama_client import OllamaError, embed
from rag.store import VectorStore

BATCH = 32  # chunks sent to the embedding model per request


def main():
    config.PDF_DIR.mkdir(parents=True, exist_ok=True)
    store = VectorStore(config.INDEX_FILE)
    if "--reset" not in sys.argv:
        store.load()

    pdfs = find_pdfs(config.PDF_DIR)
    if not pdfs:
        print(f"No PDFs found. Put your study PDFs in:\n  {config.PDF_DIR}")
        return

    present = {p.name for p in pdfs}
    for gone in [name for name in store.files if name not in present]:
        store.remove_source(gone)
        print(f"Removed from index (file deleted): {gone}")

    for pdf in pdfs:
        mtime = pdf.stat().st_mtime
        if store.files.get(pdf.name) == mtime:
            print(f"Skip (unchanged): {pdf.name}")
            continue
        print(f"Reading: {pdf.name}")
        try:
            pages = load_pdf(pdf)
        except Exception as e:  # a broken PDF should not stop the others
            print(f"  ! Could not read {pdf.name}: {e}")
            continue
        if not pages:
            print("  ! No text found (scanned PDF? it needs OCR first)")
            continue
        chunks = chunk_pages(pages, config.CHUNK_SIZE, config.CHUNK_OVERLAP)
        print(f"  {len(pages)} pages -> {len(chunks)} chunks, embedding...")

        store.remove_source(pdf.name)
        for i in range(0, len(chunks), BATCH):
            batch = chunks[i:i + BATCH]
            # nomic-embed-text works best with this prefix for documents
            vectors = embed(["search_document: " + c["text"] for c in batch])
            store.add(batch, vectors)
            print(f"  embedded {min(i + BATCH, len(chunks))}/{len(chunks)}", end="\r")
        store.files[pdf.name] = mtime
        store.save()  # save after each PDF so progress is never lost
        print(f"  done: {pdf.name}{' ' * 20}")

    print(f"\nIndex ready: {len(store.items)} chunks from {len(store.files)} PDFs.")


if __name__ == "__main__":
    try:
        main()
    except OllamaError as e:
        print(f"\nOllama problem: {e}")
        print(f"Tip: run  ollama pull {config.EMBED_MODEL}")
        sys.exit(1)
