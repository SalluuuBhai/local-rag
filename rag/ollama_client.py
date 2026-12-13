"""Tiny Ollama API client using only the Python standard library."""
import json
import urllib.error
import urllib.request

import config


class OllamaError(RuntimeError):
    pass


def _post(path, payload, stream=False, timeout=600):
    req = urllib.request.Request(
        config.OLLAMA_URL + path,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        resp = urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        raise OllamaError(f"Ollama returned {e.code}: {body}") from e
    except urllib.error.URLError as e:
        raise OllamaError(
            "Cannot reach Ollama at " + config.OLLAMA_URL +
            ". Is Ollama running? (look for the llama icon in the system tray)"
        ) from e
    if stream:
        return resp
    with resp:
        return json.loads(resp.read().decode("utf-8"))


def embed(texts):
    """Return one embedding vector per text."""
    data = _post("/api/embed", {"model": config.EMBED_MODEL, "input": texts})
    return data["embeddings"]


def chat_stream(messages):
    """Yield the answer piece by piece as the model writes it."""
    payload = {
        "model": config.CHAT_MODEL,
        "messages": messages,
        "stream": True,
        "options": {"num_ctx": config.NUM_CTX, "temperature": 0.2},
    }
    resp = _post("/api/chat", payload, stream=True)
    with resp:
        for line in resp:
            if not line.strip():
                continue
            chunk = json.loads(line.decode("utf-8"))
            if "error" in chunk:
                raise OllamaError(chunk["error"])
            piece = chunk.get("message", {}).get("content", "")
            if piece:
                yield piece
            if chunk.get("done"):
                break
