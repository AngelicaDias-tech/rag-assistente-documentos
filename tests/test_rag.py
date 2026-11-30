"""Testes automatizados (pytest). Rodam rápido: usam o embedder "hash" e um banco temporário."""
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.config import Settings  # noqa: E402
from app.ingest import chunk_pdf, split_text  # noqa: E402
from app.llm import build_context, cited_numbers  # noqa: E402
from app.store import SearchResult  # noqa: E402

EXEMPLOS = ROOT / "data" / "exemplos"


# ---------- quebra do texto (chunking) ----------
def test_texto_curto_vira_um_trecho():
    assert split_text("Olá mundo.", chunk_size=100, overlap=10) == ["Olá mundo."]


def test_texto_vazio_nao_gera_trecho():
    assert split_text("   ", 100, 10) == []


def test_trechos_respeitam_tamanho_e_cobrem_o_texto():
    frases = " ".join(f"Frase número {i} sobre o assunto." for i in range(200))
    chunks = split_text(frases, chunk_size=300, overlap=50)
    assert len(chunks) > 5
    assert all(len(c) <= 300 for c in chunks)
    # nenhuma frase se perde: a última aparece no último trecho
    assert "Frase número 199" in chunks[-1]


def test_overlap_maior_que_trecho_da_erro():
    with pytest.raises(ValueError):
        split_text("abc", chunk_size=10, overlap=10)


def test_pdf_vira_trechos_com_pagina():
    pdf = (EXEMPLOS / "manual_do_colaborador.pdf").read_bytes()
    chunks = chunk_pdf(pdf, "manual.pdf")
    assert {c.page for c in chunks} == {1, 2, 3, 4, 5, 6}
    assert any("30 dias de férias" in c.text for c in chunks if c.page == 3)
    # ids estáveis: o mesmo PDF gera os mesmos ids
    assert [c.id for c in chunks] == [c.id for c in chunk_pdf(pdf, "manual.pdf")]


# ---------- montagem do prompt e citações ----------
def test_contexto_numera_trechos_com_fonte():
    ctx = build_context([SearchResult("texto A", "a.pdf", 2, 0.9, "x"), SearchResult("texto B", "b.pdf", 5, 0.8, "y")])
    assert 'numero="1" arquivo="a.pdf" pagina="2"' in ctx and 'numero="2" arquivo="b.pdf" pagina="5"' in ctx


def test_citacoes_validas_sem_repetir():
    assert cited_numbers("Sim [2]. Também [1][2] e [9].", total=3) == [2, 1]


# ---------- API de ponta a ponta (sem IA = modo busca) ----------
@pytest.fixture()
def client(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    from app.main import create_app
    settings = Settings(db_dir=tmp_path / "db", collection="teste", embedding_model="hash",
                        anthropic_api_key=None, min_score=0.0)
    return TestClient(create_app(settings))


def test_upload_lista_pergunta_e_remove(client):
    pdf = (EXEMPLOS / "guia_de_ti.pdf").read_bytes()
    r = client.post("/api/documents", files={"file": ("guia_de_ti.pdf", pdf, "application/pdf")})
    assert r.status_code == 201 and r.json()["pages"] == 3

    docs = client.get("/api/documents").json()
    assert docs[0]["source"] == "guia_de_ti.pdf"

    r = client.post("/api/ask", json={"question": "Qual o ramal do suporte de TI?"})
    body = r.json()
    assert r.status_code == 200 and body["mode"] == "busca"
    assert body["sources"][0]["source"] == "guia_de_ti.pdf"
    assert any("4000" in s["text"] for s in body["sources"])

    assert client.delete("/api/documents/guia_de_ti.pdf").status_code == 204
    assert client.get("/api/documents").json() == []


def test_rejeita_arquivo_que_nao_e_pdf(client):
    r = client.post("/api/documents", files={"file": ("nota.txt", b"oi", "text/plain")})
    assert r.status_code == 400


def test_pergunta_sem_documentos(client):
    r = client.post("/api/ask", json={"question": "Tem alguma coisa aí?"})
    assert r.json()["sources"] == []


def test_resposta_da_ia_mostra_so_as_fontes_citadas(client):
    """Simula o Claude (sem gastar API) e confere que só as fontes citadas aparecem."""
    pdf = (EXEMPLOS / "manual_do_colaborador.pdf").read_bytes()
    client.post("/api/documents", files={"file": ("manual.pdf", pdf, "application/pdf")})

    class FakeClaude:
        def answer(self, question, results):
            assert "<documentos>" not in question  # a pergunta vai separada dos trechos
            return "São 30 dias por ano [2]."

    client.app.state.rag.llm = FakeClaude()
    body = client.post("/api/ask", json={"question": "Quantos dias de férias eu tenho?"}).json()
    assert body["mode"] == "ia"
    assert body["answer"] == "São 30 dias por ano [2]."
    assert [s["number"] for s in body["sources"]] == [2]
