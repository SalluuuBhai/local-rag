"""Read text from PDFs, page by page, keeping file name and page number."""
from pathlib import Path

from pypdf import PdfReader


def load_pdf(path: Path):
    """Return a list of {"source", "page", "text"} for each page with text."""
    pages = []
    reader = PdfReader(str(path))
    for number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append({"source": path.name, "page": number, "text": text})
    return pages


def find_pdfs(folder: Path):
    return sorted(p for p in folder.rglob("*.pdf") if p.is_file())
