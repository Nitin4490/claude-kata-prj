"""
RAG Corpus Ingestion for GitHub Support Kata.

Step 1: Fetches 24 GitHub doc URLs
Step 2: Chunks text into passages
Step 3: Embeds using sentence-transformers
Step 4: Stores in ChromaDB (local, persistent)

Run once:
    python corpus/ingest.py
"""

import os
import sys
import time
import requests
import chromadb
from chromadb.utils import embedding_functions

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# SSL verification bypass for corporate networks with SSL inspection
SSL_VERIFY = os.environ.get("SSL_VERIFY", "false").lower() != "false"

# Configure HuggingFace to skip SSL verification if needed
if not SSL_VERIFY:
    os.environ["CURL_CA_BUNDLE"] = ""
    os.environ["REQUESTS_CA_BUNDLE"] = ""
    os.environ["HF_HUB_DISABLE_SSL"] = "1"
    
    # Patch httpx SSL verification
    import ssl as ssl_module
    _original_create_context = ssl_module.create_default_context
    def _unverified_context(*args, **kwargs):
        ctx = _original_create_context(*args, **kwargs)
        ctx.check_hostname = False
        ctx.verify_mode = ssl_module.CERT_NONE
        return ctx
    ssl_module.create_default_context = _unverified_context
    
    # Patch httpx client's SSL settings
    import httpx
    _original_init = httpx.Client.__init__
    def _patched_init(self, *args, **kwargs):
        kwargs.setdefault("verify", False)
        _original_init(self, *args, **kwargs)
    httpx.Client.__init__ = _patched_init

# ── Config ────────────────────────────────────────────────────────────────────
CHROMA_PATH = os.path.join(os.path.dirname(__file__), '..', 'corpus', 'chroma_db')
COLLECTION_NAME = "github_docs"
CHUNK_SIZE = 800        # characters per chunk
CHUNK_OVERLAP = 150     # overlap between chunks

# ── 24 GitHub Doc URLs from kata brief ───────────────────────────────────────
GITHUB_DOC_URLS = [
    ("plans",          "https://docs.github.com/en/get-started/learning-about-github/githubs-plans"),
    ("versions",       "https://docs.github.com/en/get-started/using-github-docs/about-versions-of-github-docs"),
    ("billing",        "https://docs.github.com/en/billing"),
    ("billing_how",    "https://docs.github.com/en/billing/get-started/how-billing-works"),
    ("manage_plan",    "https://docs.github.com/en/billing/how-tos/manage-plan-and-licenses"),
    ("upgrade",        "https://docs.github.com/billing/managing-the-plan-for-your-github-account/upgrading-your-accounts-plan"),
    ("downgrade",      "https://docs.github.com/en/billing/how-tos/manage-plan-and-licenses/downgrade-plan"),
    ("billing_ts",     "https://docs.github.com/en/billing/how-tos/troubleshooting"),
    ("rest",           "https://docs.github.com/en/rest"),
    ("rest_qs",        "https://docs.github.com/en/rest/quickstart"),
    ("rest_start",     "https://docs.github.com/en/rest/using-the-rest-api/getting-started-with-the-rest-api"),
    ("rest_auth",      "https://docs.github.com/en/rest/authentication/authenticating-to-the-rest-api"),
    ("rate_limits",    "https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api"),
    ("rest_ts",        "https://docs.github.com/en/rest/using-the-rest-api/troubleshooting-the-rest-api"),
    ("pat",            "https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens"),
    ("saml",           "https://docs.github.com/authentication/authenticating-with-saml-single-sign-on"),
    ("saml_pat",       "https://docs.github.com/github/authenticating-to-github/authenticating-with-saml-single-sign-on/authorizing-a-personal-access-token-for-use-with-saml-single-sign-on"),
    ("org_pat_policy", "https://docs.github.com/en/organizations/managing-programmatic-access-to-your-organization/setting-a-personal-access-token-policy-for-your-organization"),
    ("org_pat_mgmt",   "https://docs.github.com/en/enterprise-cloud@latest/organizations/managing-programmatic-access-to-your-organization/managing-requests-for-personal-access-tokens-in-your-organization"),
    ("org_saml",       "https://docs.github.com/en/enterprise-cloud@latest/organizations/managing-saml-single-sign-on-for-your-organization"),
    ("org_saml_ts",    "https://docs.github.com/enterprise-cloud@latest/organizations/managing-saml-single-sign-on-for-your-organization/troubleshooting-identity-and-access-management-for-your-organization"),
    ("ent_saml",       "https://docs.github.com/en/enterprise-cloud@latest/admin/managing-iam/using-saml-for-enterprise-iam/configuring-saml-single-sign-on-for-your-enterprise"),
    ("ent_saml_ts",    "https://docs.github.com/en/enterprise-cloud@latest/admin/managing-iam/using-saml-for-enterprise-iam/troubleshooting-saml-authentication"),
    ("saml_ref",       "https://docs.github.com/enterprise-cloud@latest/admin/identity-and-access-management/using-saml-for-enterprise-iam/saml-configuration-reference"),
]


# ── Fetch one URL ─────────────────────────────────────────────────────────────
def fetch_url(name: str, url: str) -> str | None:
    headers = {"User-Agent": "Mozilla/5.0 (GitHub Support Kata RAG)"}
    try:
        resp = requests.get(url, headers=headers, timeout=15, verify=SSL_VERIFY)
        if resp.status_code == 200:
            # Basic HTML strip — keep text only
            text = resp.text
            # Remove script/style blocks
            import re
            text = re.sub(r'<script[^>]*>.*?</script>', ' ', text, flags=re.DOTALL)
            text = re.sub(r'<style[^>]*>.*?</style>',  ' ', text, flags=re.DOTALL)
            text = re.sub(r'<[^>]+>', ' ', text)
            text = re.sub(r'\s+', ' ', text).strip()
            print(f"  ✓ {name:15s} {len(text):>7,} chars  [{url[:60]}]")
            return text
        else:
            print(f"  ✗ {name:15s} HTTP {resp.status_code}  [{url[:60]}]")
            return None
    except Exception as e:
        print(f"  ✗ {name:15s} ERROR: {e}")
        return None


# ── Chunk text ────────────────────────────────────────────────────────────────
def chunk_text(text: str, source: str, url: str) -> list[dict]:
    chunks = []
    start = 0
    idx = 0
    while start < len(text):
        end = start + CHUNK_SIZE
        chunk = text[start:end]
        if len(chunk.strip()) > 100:   # skip tiny chunks
            chunks.append({
                "text": chunk,
                "source": source,
                "url": url,
                "chunk_index": idx
            })
        start += CHUNK_SIZE - CHUNK_OVERLAP
        idx += 1
    return chunks


# ── Main ingestion ─────────────────────────────────────────────────────────────
def ingest():
    print("=" * 60)
    print("  GitHub Docs RAG Ingestion")
    print("=" * 60)

    # Step 1: Fetch all docs
    print(f"\nFetching {len(GITHUB_DOC_URLS)} URLs...")
    all_chunks = []
    for name, url in GITHUB_DOC_URLS:
        text = fetch_url(name, url)
        if text:
            chunks = chunk_text(text, source=name, url=url)
            all_chunks.extend(chunks)
        time.sleep(0.5)   # be polite to GitHub servers

    print(f"\nTotal chunks created: {len(all_chunks)}")

    # Step 2: Setup ChromaDB with sentence-transformers embeddings
    print(f"\nSetting up ChromaDB at: {CHROMA_PATH}")
    os.makedirs(CHROMA_PATH, exist_ok=True)

    ef = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )
    client = chromadb.PersistentClient(path=CHROMA_PATH)

    # Delete existing collection if re-running
    try:
        client.delete_collection(COLLECTION_NAME)
        print("Deleted existing collection.")
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        embedding_function=ef,
        metadata={"hnsw:space": "cosine"}
    )

    # Step 3: Embed and store in batches
    print(f"Embedding {len(all_chunks)} chunks...")
    BATCH = 50
    for i in range(0, len(all_chunks), BATCH):
        batch = all_chunks[i:i + BATCH]
        collection.add(
            ids=[f"{c['source']}_{c['chunk_index']}" for c in batch],
            documents=[c["text"] for c in batch],
            metadatas=[{"source": c["source"], "url": c["url"]} for c in batch],
        )
        print(f"  Stored batch {i//BATCH + 1}/{(len(all_chunks)-1)//BATCH + 1}")

    print(f"\n✓ Ingestion complete. {collection.count()} chunks in ChromaDB.")
    print("=" * 60)


if __name__ == "__main__":
    ingest()
