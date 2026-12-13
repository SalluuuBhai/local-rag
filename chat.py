"""Step 2: ask questions; answers come only from your PDFs, with sources.

Usage:  python chat.py
        python chat.py "What is a vector database?"   (one question, then exit)
"""
import sys

import config
from rag.ollama_client import OllamaError, chat_stream, embed
from rag.store import VectorStore

SYSTEM_PROMPT = """You are a study assistant. Answer the question using ONLY the
context excerpts from the student's study material below.
- If the answer is not in the context, say: "I couldn't find this in your study material."
- Explain clearly and simply, step by step when useful, with a short example if it helps.
- After each fact, cite its source like [file.pdf p.12].
- If the student writes in Tamil, answer in Tamil with English technical terms."""


def build_context(hits):
    return "\n\n".join(
        f"[{h['source']} p.{h['page']}]\n{h['text']}" for h in hits
    )


def answer(store, question):
    qvec = embed(["search_query: " + question])[0]
    hits = store.search(qvec, config.TOP_K, config.MIN_SCORE)
    if not hits:
        print("I couldn't find anything related in your study material.\n")
        return
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content":
            f"Context:\n{build_context(hits)}\n\nQuestion: {question}"},
    ]
    print("\nAnswer: ", end="", flush=True)
    for piece in chat_stream(messages):
        print(piece, end="", flush=True)
    print("\n\nSources:")
    for h in hits:
        print(f"  - {h['source']} (page {h['page']}, match {h['score']})")
    print()


def main():
    store = VectorStore(config.INDEX_FILE).load()
    if not store.items:
        print("The index is empty. Add PDFs to data/pdfs and run:  python ingest.py")
        return

    if len(sys.argv) > 1:
        answer(store, " ".join(sys.argv[1:]))
        return

    print(f"Study assistant ready ({len(store.items)} chunks from "
          f"{len(store.files)} PDFs). Type 'exit' to quit.\n")
    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if question.lower() in {"exit", "quit", "bye"}:
            break
        if question:
            answer(store, question)


if __name__ == "__main__":
    try:
        main()
    except OllamaError as e:
        print(f"\nOllama problem: {e}")
        sys.exit(1)
