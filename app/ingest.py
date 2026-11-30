"""Etapa 1 do RAG — INGESTÃO: ler o PDF e quebrar o texto em trechos (chunks).

Por que quebrar? A IA não precisa (nem deve) ler o documento inteiro a cada pergunta.
Guardamos trechos pequenos e, na hora da pergunta, buscamos só os mais parecidos.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from io import BytesIO

from pypdf import PdfReader


@dataclass
class Chunk:
    id: str          # identificador único e estável (o mesmo PDF gera os mesmos ids)
    text: str
    source: str      # nome do arquivo
    page: int        # página (começa em 1)
    index: int       # posição do trecho dentro da página
    metadata: dict = field(default_factory=dict)


def extract_pages(pdf_bytes: bytes) -> list[str]:
    """Extrai o texto de cada página do PDF."""
    reader = PdfReader(BytesIO(pdf_bytes))
    return [clean_text(page.extract_text() or "") for page in reader.pages]


def clean_text(text: str) -> str:
    """Limpa o texto: junta palavras quebradas com hífen e tira espaços sobrando."""
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)      # "infor-\nmação" -> "informação"
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def split_text(text: str, chunk_size: int = 400, overlap: int = 60) -> list[str]:
    """Quebra o texto em trechos de até `chunk_size` caracteres, com sobreposição.

    Tenta cortar em fim de parágrafo ou de frase, para não partir uma ideia no meio.
    A sobreposição (overlap) repete o final de um trecho no começo do próximo,
    assim uma informação que cai na "emenda" não se perde.
    """
    if overlap >= chunk_size:
        raise ValueError("overlap precisa ser menor que chunk_size")
    text = text.strip()
    if not text:
        return []
    if len(text) <= chunk_size:
        return [text]

    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text):
            window = text[start:end]
            # melhor ponto de corte: parágrafo > fim de frase > espaço
            for sep in ("\n\n", ". ", "\n", " "):
                cut = window.rfind(sep)
                if cut > chunk_size * 0.5:
                    end = start + cut + len(sep)
                    break
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
        # começa o próximo trecho no início de uma palavra
        while start < len(text) and start > 0 and not text[start - 1].isspace():
            start += 1
    return chunks


def chunk_pdf(pdf_bytes: bytes, source: str, chunk_size: int = 400, overlap: int = 60) -> list[Chunk]:
    """PDF -> lista de trechos com metadados (arquivo e página) para citar a fonte depois."""
    doc_hash = hashlib.sha1(pdf_bytes).hexdigest()[:12]
    chunks: list[Chunk] = []
    for page_number, page_text in enumerate(extract_pages(pdf_bytes), start=1):
        for i, piece in enumerate(split_text(page_text, chunk_size, overlap)):
            chunks.append(Chunk(
                id=f"{doc_hash}-p{page_number}-c{i}",
                text=piece,
                source=source,
                page=page_number,
                index=i,
                metadata={"source": source, "page": page_number, "doc_hash": doc_hash},
            ))
    return chunks
