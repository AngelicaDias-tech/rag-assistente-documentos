"""Configurações do projeto, lidas de variáveis de ambiente (ou do arquivo .env)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_dotenv() -> None:
    """Lê o arquivo .env (se existir) sem precisar de biblioteca extra."""
    env_file = ROOT / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_dotenv()


@dataclass(frozen=True)
class Settings:
    # Onde o banco vetorial fica salvo no disco
    db_dir: Path = Path(os.getenv("RAG_DB_DIR", ROOT / "storage" / "chroma"))
    collection: str = os.getenv("RAG_COLLECTION", "documentos")

    # Modelo de embeddings (roda local, sem custo). "hash" = modo leve usado nos testes.
    embedding_model: str = os.getenv(
        "RAG_EMBEDDING_MODEL", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )

    # Quebra do texto em trechos ("chunks")
    chunk_size: int = int(os.getenv("RAG_CHUNK_SIZE", "400"))       # caracteres por trecho
    chunk_overlap: int = int(os.getenv("RAG_CHUNK_OVERLAP", "60"))  # sobreposição entre trechos

    # Busca
    top_k: int = int(os.getenv("RAG_TOP_K", "4"))                    # quantos trechos mandar para a IA
    min_score: float = float(os.getenv("RAG_MIN_SCORE", "0.30"))     # abaixo disso o trecho é ignorado

    # IA (Claude). Sem chave, o sistema funciona em "modo busca" (mostra os trechos).
    anthropic_api_key: str | None = os.getenv("ANTHROPIC_API_KEY") or None
    claude_model: str = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")
    max_upload_mb: int = int(os.getenv("RAG_MAX_UPLOAD_MB", "20"))


def get_settings() -> Settings:
    return Settings()
