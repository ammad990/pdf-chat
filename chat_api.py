import os, re, httpx
from fastapi import FastAPI
from pydantic import BaseModel

ES_URL = os.getenv("ES_URL", "http://localhost:9200")
INDEX = os.getenv("ES_INDEX", "pdf_docs")

class Query(BaseModel):
    question: str
    k: int | None = 5

def bm25(query: str, k: int = 5):
    body = {"size": k, "query": {"match": {"content": query}}}
    with httpx.Client(timeout=60.0) as c:
        r = c.post(f"{ES_URL}/{INDEX}/_search", json=body)
        r.raise_for_status()
        data = r.json()
    return [h["_source"] for h in data.get("hits", {}).get("hits", [])]

def answer(question: str, hits: list[dict]) -> str:
    if not hits:
        return "I couldn’t find anything relevant in your PDFs."
    lines = []
    for h in hits:
        excerpt = re.sub(r"\s+", " ", (h.get("content") or "")[:600])
        lines.append(f"- {h.get('filename','?')}: {excerpt}")
    return "Here’s what I found:\n" + "\n".join(lines)

app = FastAPI(title="PDF Chat API", version="0.1.0")

@app.get("/healthz")
def healthz():
    return {"ok": True}

@app.post("/chat")
def chat(q: Query):
    hits = bm25(q.question, k=q.k or 5)
    return {
        "answer": answer(q.question, hits),
        "sources": [{"filename": h.get("filename"), "path": h.get("path")} for h in hits]
    }
