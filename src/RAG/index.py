
"""
RAG Indexer — create/load ChromaDB vector store.
Only re-indexes when PDFs change (hash-based detection).
"""
import hashlib
import os
import shutil
from pathlib import Path

from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader

from ..utils.llm import get_embeddings
from ..utils.config_loader import get_config

# Resolve paths relative to this file so they work regardless of cwd.
_PROJECT_ROOT = Path(__file__).parents[3]  # src/RAG/index.py → project root


def _hash_file_path(chroma_path: str) -> Path:
    """Hash file lives inside the chroma directory — always an absolute path."""
    return _PROJECT_ROOT / chroma_path / ".docs_hash"


def ensure_index(force: bool = False):
    """
    Entry point: return a ready-to-use Chroma vector store.
    Re-indexes only when docs have changed (or force=True).
    """
    cfg         = get_config()["paths"]
    chroma_path = str(_PROJECT_ROOT / cfg["chroma"])
    docs_path   = str(_PROJECT_ROOT / cfg["docs"])

    # Ensure the chroma directory exists and is writable before handing to ChromaDB.
    Path(chroma_path).mkdir(parents=True, exist_ok=True)

    if force or _needs_reindex(docs_path, chroma_path):
        _reindex(docs_path, chroma_path)

    embeddings = get_embeddings()
    store = Chroma(
        persist_directory=chroma_path,
        embedding_function=embeddings,
        collection_metadata={"hnsw:space": "cosine"},
    )
    return store


def _needs_reindex(docs_path: str, chroma_path: str) -> bool:
    current = _docs_hash(docs_path)
    if not current:
        # No PDFs — nothing to index.
        return False
    if not os.path.exists(chroma_path):
        return True
    hash_file = _hash_file_path(chroma_path)
    if not hash_file.exists():
        return True
    return hash_file.read_text().strip() != current


def _reindex(docs_path: str, chroma_path: str):
    """
    Delete the old index, load PDFs, chunk, embed, and write a fresh store.
    A NEW Chroma object is created after deletion — never reuse the old one.
    """
    from .chunking import chunk_documents
    print("\n📚 Building RAG index...")

    # 1. Wipe old index so ChromaDB starts clean.
    if os.path.exists(chroma_path):
        shutil.rmtree(chroma_path)
    Path(chroma_path).mkdir(parents=True, exist_ok=True)

    # 2. Load source documents.
    docs = _load_pdfs(docs_path)
    if not docs:
        print("⚠️  No PDFs found — RAG will run without documents.")
        return

    # 3. Chunk documents.
    chunks = chunk_documents(docs)

    # 4. Create a FRESH store (old store object is discarded after rmtree).
    embeddings = get_embeddings()
    fresh_store = Chroma(
        persist_directory=chroma_path,
        embedding_function=embeddings,
        collection_metadata={"hnsw:space": "cosine"},
    )

    # 5. Add chunks in batches.
    batch_size   = 100
    total_batches = (len(chunks) - 1) // batch_size + 1
    for i in range(0, len(chunks), batch_size):
        fresh_store.add_documents(chunks[i : i + batch_size])
        print(f"   Indexed batch {i // batch_size + 1}/{total_batches}")

    # 6. Persist hash so subsequent runs skip re-indexing.
    hash_file = _hash_file_path(chroma_path)
    hash_file.write_text(_docs_hash(docs_path))

    print(f"✅ Indexed {len(chunks)} chunks from {len(docs)} pages")


def _load_pdfs(docs_path: str) -> list:
    path = Path(docs_path)
    if not path.exists():
        path.mkdir(parents=True)
        return []
    docs = []
    for pdf in sorted(path.glob("*.pdf")):
        loader = PyPDFLoader(str(pdf))
        docs.extend(loader.load())
    return docs


def _docs_hash(docs_path: str) -> str | None:
    pdfs = sorted(Path(docs_path).glob("*.pdf")) if Path(docs_path).exists() else []
    if not pdfs:
        return None
    raw = "".join(f"{p.name}:{p.stat().st_mtime}" for p in pdfs)
    return hashlib.md5(raw.encode()).hexdigest()
