"""
RAG Retrieval for GitHub Support System.
Agents call retrieve() to search the embedded GitHub docs corpus.
"""


import os
import warnings
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
warnings.filterwarnings("ignore")

# Suppress transformers/mlx logging
import logging
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import ssl as ssl_module
_original_create_context = ssl_module.create_default_context
def _unverified_context(*args, **kwargs):
    ctx = _original_create_context(*args, **kwargs)
    ctx.check_hostname = False
    ctx.verify_mode = ssl_module.CERT_NONE
    return ctx
ssl_module.create_default_context = _unverified_context

import httpx
_original_init = httpx.Client.__init__
def _patched_init(self, *args, **kwargs):
    kwargs.setdefault("verify", False)
    _original_init(self, *args, **kwargs)
httpx.Client.__init__ = _patched_init

import chromadb
from chromadb.utils import embedding_functions

CHROMA_PATH = os.path.join(os.path.dirname(__file__), '..', 'corpus', 'chroma_db')
COLLECTION_NAME = "github_docs"

_client = None
_collection = None


def _get_collection():
    global _client, _collection
    if _collection is None:
        ef = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        _client = chromadb.PersistentClient(path=CHROMA_PATH)
        _collection = _client.get_collection(
            name=COLLECTION_NAME,
            embedding_function=ef
        )
    return _collection


def retrieve(query: str, n_results: int = 4) -> list[dict]:
    """
    Search GitHub docs for passages relevant to the query.

    Args:
        query     : natural language question e.g. 'why is PAT failing with SSO'
        n_results : number of passages to return (default 4)

    Returns:
        List of dicts with keys: text, source, url, relevance_score
    """
    collection = _get_collection()
    results = collection.query(
        query_texts=[query],
        n_results=n_results,
        include=["documents", "metadatas", "distances"]
    )

    passages = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        passages.append({
            "text": doc,
            "source": meta["source"],
            "url": meta["url"],
            "relevance_score": round(1 - dist, 3)   # cosine → similarity
        })

    return passages


def retrieve_formatted(query: str, n_results: int = 4) -> str:
    """
    Same as retrieve() but returns a formatted string for LLM context.
    Use this when building agent prompts.
    """
    passages = retrieve(query, n_results)
    if not passages:
        return "No relevant documentation found."

    lines = [f"Relevant GitHub documentation for: '{query}'\n"]
    for i, p in enumerate(passages, 1):
        lines.append(f"[Doc {i}] Source: {p['source']} | Score: {p['relevance_score']}")
        lines.append(f"URL: {p['url']}")
        lines.append(p['text'][:600])   # first 600 chars of chunk
        lines.append("")

    return "\n".join(lines)


if __name__ == "__main__":
    # Quick test
    queries = [
        "why is PAT failing with SAML SSO organization",
        "rate limit exceeded REST API authenticated requests",
        "paid features locked billing overdue",
    ]
    for q in queries:
        print(f"\nQuery: {q}")
        results = retrieve(q, n_results=2)
        for r in results:
            print(f"  [{r['source']}] score={r['relevance_score']} → {r['text'][:120]}...")
