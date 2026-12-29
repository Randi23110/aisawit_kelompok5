"""Automation 3: REST API agar n8n / aplikasi lain bisa memanggil AI lokal.
Jalankan: uvicorn api:app --port 8000  (dokumentasi otomatis: http://localhost:8000/docs)"""
import sys
from pathlib import Path

_CODE_DIR = str(Path(__file__).resolve().parent)
if _CODE_DIR not in sys.path:
    sys.path.insert(0, _CODE_DIR)

from fastapi import FastAPI
from pydantic import BaseModel
from rag import ask
import indexer
import weekly_report

app = FastAPI(title="AI Sawit Mandiri API")


class Question(BaseModel):
    question: str


@app.post("/ask")
def ask_endpoint(body: Question):
    answer, sources = ask(body.question)
    return {
        "answer": answer,
        "sources": [{"file": s["source"], "score": round(s["score"], 3)} for s in sources],
    }


@app.post("/reindex")
def reindex():
    idx = indexer.build_index(verbose=False)
    return {"chunks": len(idx["chunks"])}


@app.post("/report")
def report():
    return {"file": str(weekly_report.main())}
