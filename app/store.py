"""Etapa 3 do RAG — BANCO VETORIAL: guardar os trechos e buscar os mais parecidos.

Usamos o ChromaDB, um banco de dados feito para vetores. Ele salva tudo em disco
(pasta storage/) e encontra rapidamente os vetores mais próximos da pergunta.
"""
from __future__ import annotations

from dataclasses import dataclass

import chromadb

from .embeddings import Embedder
from .ingest import Chunk


@dataclass
class SearchResult:
    text: str
    source: str
    page: int
    score: float   # 0 a 1: quanto maior, mais parecido com a pergunta
    id: str


class VectorStore:
    def __init__(self, path: str, collection: str, embedder: Embedder):
        self.client = chromadb.PersistentClient(path=str(path))
        # "cosine": a similaridade é medida pelo ângulo entre os vetores
        self.col = self.client.get_or_create_collection(name=collection, metadata={"hnsw:space": "cosine"})
        self.embedder = embedder

    def add(self, chunks: list[Chunk], batch_size: int = 64) -> int:
        """Gera os embeddings e grava. Usa upsert: reenviar o mesmo PDF não duplica."""
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            self.col.upsert(
                ids=[c.id for c in batch],
                documents=[c.text for c in batch],
                metadatas=[c.metadata for c in batch],
                embeddings=self.embedder.embed_documents([c.text for c in batch]),
            )
        return len(chunks)

    def search(self, query: str, k: int = 4, min_score: float = 0.0) -> list[SearchResult]:
        if self.col.count() == 0:
            return []
        res = self.col.query(
            query_embeddings=[self.embedder.embed_query(query)],
            n_results=min(k, self.col.count()),
            include=["documents", "metadatas", "distances"],
        )
        results = []
        for doc, meta, dist, id_ in zip(res["documents"][0], res["metadatas"][0], res["distances"][0], res["ids"][0]):
            score = 1.0 - float(dist)  # distância de cosseno -> similaridade
            if score >= min_score:
                results.append(SearchResult(text=doc, source=meta["source"], page=int(meta["page"]), score=round(score, 3), id=id_))
        return results

    def list_documents(self) -> list[dict]:
        """Lista os PDFs carregados e quantos trechos cada um tem."""
        data = self.col.get(include=["metadatas"])
        docs: dict[str, dict] = {}
        for meta in data["metadatas"]:
            d = docs.setdefault(meta["source"], {"source": meta["source"], "chunks": 0, "pages": set()})
            d["chunks"] += 1
            d["pages"].add(meta["page"])
        return sorted(
            ({"source": d["source"], "chunks": d["chunks"], "pages": len(d["pages"])} for d in docs.values()),
            key=lambda d: d["source"].lower(),
        )

    def delete_document(self, source: str) -> None:
        self.col.delete(where={"source": source})

    def count(self) -> int:
        return self.col.count()
