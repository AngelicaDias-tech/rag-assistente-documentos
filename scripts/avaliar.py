"""Avalia a BUSCA (a parte "R" do RAG): para cada pergunta de teste, o trecho certo apareceu?

Métricas:
  - Hit@k: em quantas perguntas a página correta apareceu entre os k trechos buscados.
  - MRR (Mean Reciprocal Rank): premia quando a página certa vem em 1º lugar (1), 2º (1/2), 3º (1/3)...

Não usa a IA (não gasta nada). Uso:
  python scripts/carregar_pasta.py data/exemplos
  python scripts/avaliar.py              # avalia o banco atual
  python scripts/avaliar.py --comparar   # compara tamanhos de trecho (400, 500, 600, 900, 1400)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding="utf-8")  # acentos e ✓ no terminal do Windows

from app.config import get_settings  # noqa: E402
from app.embeddings import get_embedder  # noqa: E402
from app.store import VectorStore  # noqa: E402


def evaluate(store: VectorStore, questions: list[dict], k: int) -> dict:
    hits, rr, rows = 0, 0.0, []
    for q in questions:
        results = store.search(q["pergunta"], k=k)
        rank = next((i for i, r in enumerate(results, 1) if r.source == q["arquivo"] and r.page == q["pagina"]), None)
        hits += rank is not None
        rr += 1 / rank if rank else 0
        rows.append((q["pergunta"], rank))
    n = len(questions)
    return {"n": n, "hit_at_k": hits / n, "mrr": rr / n, "rows": rows}


def compare_chunk_sizes(questions: list[dict], sizes=(400, 500, 600, 900, 1400)) -> None:
    """Experimento: monta um banco temporário para cada tamanho de trecho e compara as métricas."""
    import tempfile

    from app.ingest import chunk_pdf

    s = get_settings()
    pdfs = sorted((ROOT / "data" / "exemplos").glob("*.pdf"))
    print(f"{'trecho':>7} {'overlap':>8} {'trechos':>8} {'Hit@' + str(s.top_k):>7} {'MRR':>6}")
    for size in sizes:
        overlap = size // 6
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:  # Windows trava o arquivo do banco
            store = VectorStore(tmp, "experimento", get_embedder(s.embedding_model))
            total = 0
            for pdf in pdfs:
                chunks = chunk_pdf(pdf.read_bytes(), pdf.name, size, overlap)
                store.add(chunks)
                total += len(chunks)
            r = evaluate(store, questions, s.top_k)
            print(f"{size:>7} {overlap:>8} {total:>8} {r['hit_at_k']:>7.0%} {r['mrr']:>6.2f}")
            del store


if __name__ == "__main__":
    questions = json.loads((ROOT / "eval" / "perguntas.json").read_text(encoding="utf-8"))
    if "--comparar" in sys.argv:
        compare_chunk_sizes(questions)
        sys.exit()
    s = get_settings()
    store = VectorStore(s.db_dir, s.collection, get_embedder(s.embedding_model))
    res = evaluate(store, questions, s.top_k)
    for pergunta, rank in res["rows"]:
        print(f"{'✓' if rank else '✗'} [{rank or '-'}] {pergunta}")
    print(f"\nPerguntas: {res['n']}  |  Hit@{s.top_k}: {res['hit_at_k']:.0%}  |  MRR: {res['mrr']:.2f}")
