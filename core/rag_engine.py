"""
core/rag_engine.py
───────────────────
Retrieval-Augmented Generation (RAG) pipeline using ChromaDB.

Responsibilities
────────────────
1. Ingest PDF files → chunk text → embed → store in ChromaDB.
2. Retrieve semantically relevant chunks for a given query.
3. Build an augmented prompt that prepends retrieved context
   to the user query before sending to IBM Granite.

Embedding model
───────────────
Uses sentence-transformers (all-MiniLM-L6-v2) running locally so
no extra API calls are needed for embeddings.
"""

from __future__ import annotations

import hashlib
import logging
import os
import time
from pathlib import Path
from typing import List, Optional

logger = logging.getLogger(__name__)

# ── Optional heavy imports ───────────────────────────────────────────────────
try:
    import chromadb
    from chromadb.config import Settings as ChromaSettings

    _CHROMA_AVAILABLE = True
except ImportError:
    _CHROMA_AVAILABLE = False
    logger.warning("chromadb not installed. RAG features disabled.")

try:
    from sentence_transformers import SentenceTransformer

    _ST_AVAILABLE = True
except ImportError:
    _ST_AVAILABLE = False
    logger.warning(
        "sentence-transformers not installed. "
        "Install via: pip install sentence-transformers"
    )

try:
    import pdfplumber

    _PDF_AVAILABLE = True
except ImportError:
    _PDF_AVAILABLE = False
    logger.warning("pdfplumber not installed. PDF ingestion disabled.")

from config.settings import (
    CHROMA_PERSIST_DIR,
    CHROMA_COLLECTION_NAME,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    RAG_TOP_K,
)


# ────────────────────────────────────────────────────────────────────────────
# Text Utilities
# ────────────────────────────────────────────────────────────────────────────
def _chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    """
    Split *text* into overlapping character-level chunks.

    Parameters
    ──────────
    text        : Full document text.
    chunk_size  : Maximum characters per chunk.
    overlap     : Characters shared between consecutive chunks.

    Returns
    ───────
    List of text chunk strings.
    """
    chunks: List[str] = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = min(start + chunk_size, text_length)
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += chunk_size - overlap  # slide forward with overlap

    return chunks


def _extract_pdf_text(pdf_path: str) -> str:
    """Extract all text from a PDF file using pdfplumber."""
    if not _PDF_AVAILABLE:
        raise ImportError("pdfplumber is required for PDF extraction.")

    full_text = []
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, 1):
            text = page.extract_text()
            if text:
                full_text.append(f"[Page {page_num}]\n{text}")

    return "\n\n".join(full_text)


def _doc_id(source: str, chunk_index: int) -> str:
    """Generate a deterministic document ID from source path and chunk index."""
    raw = f"{source}::{chunk_index}"
    return hashlib.md5(raw.encode()).hexdigest()


# ────────────────────────────────────────────────────────────────────────────
# RAGEngine
# ────────────────────────────────────────────────────────────────────────────
class RAGEngine:
    """
    ChromaDB-backed RAG engine for VenturePilot AI.

    Usage
    ─────
        engine = RAGEngine()
        engine.ingest_pdf("startup_guide.pdf")
        context = engine.retrieve("What are MSME registration steps?")
    """

    def __init__(self) -> None:
        self._client: Optional[object] = None
        self._collection: Optional[object] = None
        self._embedder: Optional[object] = None
        self._ready = False

    # ── Setup ─────────────────────────────────────────────────────────────────
    def _setup(self) -> None:
        """Lazily initialise ChromaDB client, collection, and embedder."""
        if self._ready:
            return

        if not _CHROMA_AVAILABLE:
            raise ImportError(
                "chromadb is not installed. Run: pip install chromadb"
            )
        if not _ST_AVAILABLE:
            raise ImportError(
                "sentence-transformers is not installed. "
                "Run: pip install sentence-transformers"
            )

        logger.info("[RAGEngine] Initialising ChromaDB at %s", CHROMA_PERSIST_DIR)

        self._client = chromadb.PersistentClient(
            path=CHROMA_PERSIST_DIR,
        )

        self._collection = self._client.get_or_create_collection(
            name=CHROMA_COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

        logger.info("[RAGEngine] Loading sentence-transformer embedder …")
        self._embedder = SentenceTransformer("all-MiniLM-L6-v2")
        self._ready = True
        logger.info("[RAGEngine] Ready. Collection has %d docs.", self._collection.count())

    def _embed(self, texts: List[str]) -> List[List[float]]:
        """Convert a list of strings to embedding vectors."""
        return self._embedder.encode(texts, show_progress_bar=False).tolist()

    # ── Ingestion ─────────────────────────────────────────────────────────────
    def ingest_pdf(self, pdf_path: str) -> dict:
        """
        Ingest a PDF file into ChromaDB.

        Parameters
        ──────────
        pdf_path : Absolute or relative path to the PDF file.

        Returns
        ───────
        dict with keys: filename, chunks_added, total_chars
        """
        self._setup()
        pdf_path = str(Path(pdf_path).resolve())
        filename = Path(pdf_path).name

        logger.info("[RAGEngine] Ingesting: %s", filename)
        start = time.perf_counter()

        # Extract text
        text = _extract_pdf_text(pdf_path)
        if not text.strip():
            return {"filename": filename, "chunks_added": 0, "total_chars": 0, "warning": "No text extracted"}

        # Chunk text
        chunks = _chunk_text(text)
        if not chunks:
            return {"filename": filename, "chunks_added": 0, "total_chars": len(text)}

        # Build IDs, embeddings, metadata
        ids = [_doc_id(filename, i) for i in range(len(chunks))]
        embeddings = self._embed(chunks)
        metadatas = [
            {"source": filename, "chunk_index": i, "total_chunks": len(chunks)}
            for i in range(len(chunks))
        ]

        # Upsert to ChromaDB (handles re-ingestion gracefully)
        self._collection.upsert(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas,
        )

        elapsed = time.perf_counter() - start
        logger.info(
            "[RAGEngine] Ingested %d chunks (%d chars) in %.2fs",
            len(chunks),
            len(text),
            elapsed,
        )
        return {
            "filename": filename,
            "chunks_added": len(chunks),
            "total_chars": len(text),
            "elapsed_sec": round(elapsed, 2),
        }

    def ingest_text(self, text: str, source_name: str = "manual_input") -> dict:
        """Ingest raw text (non-PDF) into ChromaDB."""
        self._setup()
        chunks = _chunk_text(text)
        if not chunks:
            return {"source": source_name, "chunks_added": 0}

        ids = [_doc_id(source_name, i) for i in range(len(chunks))]
        embeddings = self._embed(chunks)
        metadatas = [{"source": source_name, "chunk_index": i} for i in range(len(chunks))]

        self._collection.upsert(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas,
        )
        return {"source": source_name, "chunks_added": len(chunks)}

    # ── Retrieval ─────────────────────────────────────────────────────────────
    def retrieve(self, query: str, top_k: int = RAG_TOP_K) -> List[str]:
        """
        Retrieve the most relevant text chunks for a given query.

        Parameters
        ──────────
        query   : Natural-language search query.
        top_k   : Number of chunks to return.

        Returns
        ───────
        List of relevant text chunk strings (may be empty if no docs ingested).
        """
        self._setup()

        if self._collection.count() == 0:
            logger.debug("[RAGEngine] Collection is empty – skipping retrieval.")
            return []

        query_embedding = self._embed([query])[0]

        results = self._collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, self._collection.count()),
            include=["documents", "metadatas", "distances"],
        )

        docs = results.get("documents", [[]])[0]
        distances = results.get("distances", [[]])[0]

        # Filter out very low-relevance results (cosine distance > 0.85)
        filtered = [
            doc for doc, dist in zip(docs, distances) if dist < 0.85
        ]

        logger.debug("[RAGEngine] Retrieved %d/%d chunks for query.", len(filtered), top_k)
        return filtered

    # ── Prompt Augmentation ───────────────────────────────────────────────────
    def build_rag_prompt(self, query: str, base_prompt: str) -> str:
        """
        Retrieve relevant context and prepend it to *base_prompt*.

        Parameters
        ──────────
        query       : Query string used for semantic retrieval.
        base_prompt : The main prompt template to augment.

        Returns
        ───────
        Augmented prompt string.
        """
        chunks = self.retrieve(query)

        if not chunks:
            return base_prompt

        context_block = "\n\n---\n\n".join(chunks)
        augmented = (
            "## Relevant Context from Knowledge Base\n\n"
            f"{context_block}\n\n"
            "---\n\n"
            "## Task\n\n"
            f"{base_prompt}"
        )
        return augmented

    # ── Status ────────────────────────────────────────────────────────────────
    def get_stats(self) -> dict:
        """Return collection statistics."""
        self._setup()
        return {
            "collection": CHROMA_COLLECTION_NAME,
            "total_chunks": self._collection.count(),
            "persist_dir": CHROMA_PERSIST_DIR,
        }

    def clear_collection(self) -> None:
        """Delete all documents from the collection (for reset/testing)."""
        self._setup()
        self._client.delete_collection(CHROMA_COLLECTION_NAME)
        self._collection = self._client.get_or_create_collection(
            name=CHROMA_COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
        logger.info("[RAGEngine] Collection cleared.")


# ── Module-level singleton helper ────────────────────────────────────────────
_rag_engine: Optional[RAGEngine] = None


def get_rag_engine() -> RAGEngine:
    """Return (and lazily create) the shared RAGEngine singleton."""
    global _rag_engine
    if _rag_engine is None:
        _rag_engine = RAGEngine()
    return _rag_engine
