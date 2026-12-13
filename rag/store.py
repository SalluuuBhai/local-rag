"""A simple vector store saved as a JSON file, with cosine-similarity search.

Fine for a few thousand chunks. Later you can swap it for ChromaDB or Qdrant
without changing the rest of the project.
"""
import json
import math
from pathlib import Path


def _normalize(vec):
    norm = math.sqrt(sum(x * x for x in vec)) or 1.0
    return [x / norm for x in vec]


class VectorStore:
    def __init__(self, path: Path):
        self.path = path
        self.items = []      # each: {"source", "page", "text", "vector"}
        self.files = {}      # file name -> modified time, to skip unchanged PDFs

    def load(self):
        if self.path.exists():
            data = json.loads(self.path.read_text(encoding="utf-8"))
            self.items = data.get("items", [])
            self.files = data.get("files", {})
        return self

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"files": self.files, "items": self.items}),
                       encoding="utf-8")
        tmp.replace(self.path)

    def remove_source(self, source: str):
        self.items = [i for i in self.items if i["source"] != source]
        self.files.pop(source, None)

    def add(self, chunks, vectors):
        for chunk, vec in zip(chunks, vectors):
            self.items.append({**chunk, "vector": _normalize(vec)})

    def search(self, query_vector, top_k: int, min_score: float):
        q = _normalize(query_vector)
        scored = []
        for item in self.items:
            score = sum(a * b for a, b in zip(q, item["vector"]))
            if score >= min_score:
                scored.append((score, item))
        scored.sort(key=lambda s: s[0], reverse=True)
        return [{**item, "score": round(score, 3)} for score, item in scored[:top_k]]
