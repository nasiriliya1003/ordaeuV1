
"""
RAG Chunking — semantic chunking using OpenAI embeddings.
Wraps your existing implementation with consistent metadata.
"""
import hashlib
from pathlib import Path
from langchain_experimental.text_splitter import SemanticChunker
from ..utils.llm import get_embeddings


def chunk_documents(documents: list) -> list:
    """
    Chunk documents semantically and attach stable IDs + clean metadata.
    Returns list of LangChain Document objects ready for vector store.
    """
    embeddings = get_embeddings()
    chunker    = SemanticChunker(embeddings, breakpoint_threshold_type="percentile")
    chunks     = chunker.split_documents(documents)

    for i, chunk in enumerate(chunks):
        source = chunk.metadata.get("source", "unknown")
        cid    = hashlib.md5(f"{source}:{chunk.page_content}:{i}".encode()).hexdigest()
        chunk.metadata.update({
            "chunk_id":    cid,
            "filename":    Path(source).name if source != "unknown" else "unknown",
            "chunk_index": i,
        })
        # Remove None values
        chunk.metadata = {k: v for k, v in chunk.metadata.items() if v is not None}

    print(f"📄 Created {len(chunks)} semantic chunks from {len(documents)} pages")
    return chunks
