"""Etapa 2 do RAG — EMBEDDINGS: transformar texto em números (vetores).

Textos com significado parecido viram vetores "próximos". É isso que permite
buscar por SENTIDO, e não só por palavra exata ("férias" encontra "descanso remunerado").
"""
from __future__ import annotations

import hashlib
import math
import re
from functools import lru_cache
from typing import Protocol


class Embedder(Protocol):
    def embed_documents(self, texts: list[str]) -> list[list[float]]: ...
    def embed_query(self, text: str) -> list[float]: ...


class FastEmbedEmbedder:
    """Modelo de embeddings que roda no próprio computador (ONNX), sem custo por uso.

    Usamos um modelo multilíngue, porque os documentos e perguntas são em português.
    """

    def __init__(self, model_name: str):
        from fastembed import TextEmbedding  # import aqui: só carrega se for usado
        self.model = TextEmbedding(model_name=model_name)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [vec.tolist() for vec in self.model.embed(texts)]

    def embed_query(self, text: str) -> list[float]:
        return next(iter(self.model.query_embed(text))).tolist()


class HashEmbedder:
    """Embedder simples e determinístico (sem modelo). Serve para testes rápidos.

    Conta palavras em 384 "gavetas" (hashing trick) e normaliza o vetor.
    Não entende sinônimos — é só para os testes não dependerem de baixar modelo.
    """

    dim = 384

    def _vec(self, text: str) -> list[float]:
        v = [0.0] * self.dim
        for word in re.findall(r"\w+", text.lower()):
            h = int(hashlib.md5(word.encode()).hexdigest(), 16)
            v[h % self.dim] += 1.0
        norm = math.sqrt(sum(x * x for x in v)) or 1.0
        return [x / norm for x in v]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._vec(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vec(text)


@lru_cache(maxsize=4)
def get_embedder(model_name: str) -> Embedder:
    if model_name == "hash":
        return HashEmbedder()
    return FastEmbedEmbedder(model_name)
