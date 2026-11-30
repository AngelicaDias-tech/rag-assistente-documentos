"""O pipeline completo: pergunta -> busca os trechos -> IA responde citando as fontes."""
from __future__ import annotations

import logging
import time
from dataclasses import asdict, dataclass

import anthropic

from .config import Settings
from .embeddings import get_embedder
from .ingest import chunk_pdf
from .llm import ClaudeAnswerer, cited_numbers
from .store import SearchResult, VectorStore

log = logging.getLogger("rag")

NOT_FOUND = "Não encontrei essa informação nos documentos carregados."


@dataclass
class Answer:
    answer: str
    sources: list[dict]
    mode: str          # "ia" (Claude respondeu) ou "busca" (sem chave: mostra os trechos)
    elapsed_ms: int


class RagService:
    def __init__(self, settings: Settings):
        self.s = settings
        self.store = VectorStore(settings.db_dir, settings.collection, get_embedder(settings.embedding_model))
        self.llm = ClaudeAnswerer(settings.anthropic_api_key, settings.claude_model) if settings.anthropic_api_key else None

    # ---------- ingestão ----------
    def add_pdf(self, pdf_bytes: bytes, filename: str) -> dict:
        self.store.delete_document(filename)  # substitui a versão antiga do mesmo arquivo
        chunks = chunk_pdf(pdf_bytes, filename, self.s.chunk_size, self.s.chunk_overlap)
        if not chunks:
            raise ValueError("Não consegui ler texto nesse PDF (pode ser um PDF de imagem/escaneado).")
        self.store.add(chunks)
        pages = len({c.page for c in chunks})
        log.info("PDF carregado: %s (%d páginas, %d trechos)", filename, pages, len(chunks))
        return {"source": filename, "pages": pages, "chunks": len(chunks)}

    # ---------- pergunta ----------
    def ask(self, question: str) -> Answer:
        t0 = time.perf_counter()
        results = self.store.search(question, k=self.s.top_k, min_score=self.s.min_score)

        if not results:
            return Answer(NOT_FOUND, [], "ia" if self.llm else "busca", self._ms(t0))

        if self.llm is None:
            return Answer(
                "Modo busca (sem IA configurada): estes são os trechos mais relevantes dos documentos.",
                [self._source(r, i) for i, r in enumerate(results, 1)], "busca", self._ms(t0),
            )

        try:
            text = self.llm.answer(question, results)
        except anthropic.AuthenticationError:
            log.error("Chave da API inválida")
            return Answer("A chave da API do Claude é inválida. Mostrando os trechos encontrados.",
                          [self._source(r, i) for i, r in enumerate(results, 1)], "busca", self._ms(t0))
        except (anthropic.RateLimitError, anthropic.APIConnectionError, anthropic.APIStatusError) as e:
            log.error("Falha ao chamar o Claude: %s", e)
            return Answer("A IA está indisponível agora. Mostrando os trechos encontrados.",
                          [self._source(r, i) for i, r in enumerate(results, 1)], "busca", self._ms(t0))

        # mostra só as fontes que a resposta realmente citou (ou todas, se não citou nenhuma)
        used = cited_numbers(text, len(results)) or list(range(1, len(results) + 1))
        sources = [self._source(results[i - 1], i) for i in used]
        return Answer(text, sources, "ia", self._ms(t0))

    @staticmethod
    def _source(r: SearchResult, number: int) -> dict:
        return {"number": number, **asdict(r)}

    @staticmethod
    def _ms(t0: float) -> int:
        return int((time.perf_counter() - t0) * 1000)
