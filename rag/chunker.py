"""Split page text into overlapping chunks so each fits the model nicely."""
import re


def split_text(text: str, size: int, overlap: int):
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= size:
        return [text] if text else []
    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        # try to end on a sentence or word boundary
        if end < len(text):
            cut = max(text.rfind(". ", start, end), text.rfind(" ", start, end))
            if cut > start + size // 2:
                end = cut + 1
        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return [c for c in chunks if c]


def chunk_pages(pages, size: int, overlap: int):
    """Turn pages into chunks that remember their source file and page."""
    out = []
    for p in pages:
        for piece in split_text(p["text"], size, overlap):
            out.append({"source": p["source"], "page": p["page"], "text": piece})
    return out
