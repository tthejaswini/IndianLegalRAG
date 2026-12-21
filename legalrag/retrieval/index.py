import json
from pathlib import Path

from legalrag.retrieval.bm25 import BM25
from legalrag.retrieval.tokenizer import tokenize

METADATA_PATH = Path("data/embeddings/metadata.json")


def load_chunks() -> list[dict]:
    """Load chunks from the embedding metadata file."""

    if not METADATA_PATH.exists():
        raise FileNotFoundError(
            "metadata.json not found. Run "
            "'python -m legalrag.retrieval.embeddings' first."
        )

    with METADATA_PATH.open("r", encoding="utf-8") as f:
        metadata = json.load(f)

    return [
        chunk for chunk in metadata.get("chunks", [])
        if chunk.get("chunk_text", "").strip()
    ]


def build_index(chunks: list[dict]) -> BM25:
    """Build an in-memory BM25 index from stored chunks."""

    tokenized_corpus = [
        tokenize(chunk["chunk_text"])
        for chunk in chunks
    ]

    return BM25(tokenized_corpus)