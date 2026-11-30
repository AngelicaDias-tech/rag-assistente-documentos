"""API (FastAPI) + tela web.

Rotas:
  GET    /api/health              -> status (quantos trechos, se a IA está ligada)
  GET    /api/documents           -> lista os PDFs carregados
  POST   /api/documents           -> envia um PDF (upload)
  DELETE /api/documents/{nome}    -> remove um PDF
  POST   /api/ask                 -> faz uma pergunta
  GET    /                        -> tela do chat
"""
from __future__ import annotations

import logging
from dataclasses import asdict
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .config import ROOT, Settings, get_settings
from .rag import RagService

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


class Question(BaseModel):
    question: str = Field(min_length=2, max_length=1000)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    rag = RagService(settings)
    app = FastAPI(title="Assistente de Documentos (RAG)", version="1.0.0")
    app.state.rag = rag

    @app.get("/api/health")
    def health():
        return {"status": "ok", "chunks": rag.store.count(), "ai": rag.llm is not None, "model": settings.claude_model if rag.llm else None}

    @app.get("/api/documents")
    def list_documents():
        return rag.store.list_documents()

    @app.post("/api/documents", status_code=201)
    async def upload(file: UploadFile = File(...)):
        name = Path(file.filename or "documento.pdf").name
        if not name.lower().endswith(".pdf"):
            raise HTTPException(400, "Envie um arquivo PDF.")
        data = await file.read()
        if len(data) > settings.max_upload_mb * 1024 * 1024:
            raise HTTPException(413, f"PDF maior que {settings.max_upload_mb} MB.")
        if not data.startswith(b"%PDF"):
            raise HTTPException(400, "O arquivo não parece ser um PDF válido.")
        try:
            return rag.add_pdf(data, name)
        except ValueError as e:
            raise HTTPException(422, str(e))

    @app.delete("/api/documents/{source}", status_code=204)
    def delete(source: str):
        rag.store.delete_document(source)

    @app.post("/api/ask")
    def ask(q: Question):
        return asdict(rag.ask(q.question.strip()))

    web = ROOT / "web"
    app.mount("/static", StaticFiles(directory=web), name="static")

    @app.get("/")
    def index():
        return FileResponse(web / "index.html")

    return app

# Para rodar:  uvicorn app.main:create_app --factory --reload
