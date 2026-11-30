"""Carrega todos os PDFs de uma pasta no banco vetorial (sem precisar abrir a tela).

Uso:  python scripts/carregar_pasta.py data/exemplos
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")  # acentos e ✓ no terminal do Windows

from app.config import get_settings  # noqa: E402
from app.rag import RagService  # noqa: E402

if __name__ == "__main__":
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else "data/exemplos")
    rag = RagService(get_settings())
    pdfs = sorted(folder.glob("*.pdf"))
    if not pdfs:
        sys.exit(f"Nenhum PDF em {folder}")
    for pdf in pdfs:
        info = rag.add_pdf(pdf.read_bytes(), pdf.name)
        print(f"✓ {info['source']}: {info['pages']} páginas, {info['chunks']} trechos")
    print(f"Total no banco: {rag.store.count()} trechos")
