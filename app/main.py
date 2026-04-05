from __future__ import annotations

from pathlib import Path
from typing import List, Dict

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


ROOT = Path(__file__).resolve().parents[1]
KB_DIR = ROOT / "knowledge_base"
STATIC_DIR = ROOT / "frontend"
app = FastAPI(title="Thai Engineering RAG Assistant", version="0.1.0")


def load_chunks() -> List[Dict[str, str]]:
    chunks = []
    for file in KB_DIR.glob("*.md"):
        text = file.read_text(encoding="utf-8").strip()
        parts = [p.strip() for p in text.split(". ") if p.strip()]
        for idx, part in enumerate(parts, start=1):
            chunks.append({"source": file.name, "chunk_id": idx, "text": part})
    return chunks


CHUNKS = load_chunks()
VECTORIZER = TfidfVectorizer()
MATRIX = VECTORIZER.fit_transform([c["text"] for c in CHUNKS])


class AskRequest(BaseModel):
    question: str
    top_k: int = 3


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok", "chunks": len(CHUNKS)}


@app.post("/ask")
def ask(payload: AskRequest):
    q = VECTORIZER.transform([payload.question])
    scores = cosine_similarity(q, MATRIX).flatten()
    ranked_idx = scores.argsort()[::-1][:payload.top_k]
    results = []
    for idx in ranked_idx:
        chunk = CHUNKS[int(idx)]
        results.append({
            "source": chunk["source"],
            "chunk_id": chunk["chunk_id"],
            "score": round(float(scores[idx]), 4),
            "text": chunk["text"]
        })

    answer = " ".join([r["text"] for r in results if r["score"] > 0])
    return {
        "answer": answer if answer else "No strong match found in the current engineering knowledge base.",
        "citations": [
            {"source": r["source"], "chunk_id": r["chunk_id"], "score": r["score"]}
            for r in results
        ]
    }
