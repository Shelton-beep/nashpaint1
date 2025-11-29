from typing import List, Sequence, Optional

import chromadb
from chromadb.config import Settings as ChromaSettings
from sqlalchemy.orm import Session

try:
    from langchain_openai import OpenAIEmbeddings
except ImportError:
    from langchain_community.embeddings import OpenAIEmbeddings

from ..config import get_settings
from ..models.product import Product


settings = get_settings()


def get_chroma_client():
    client = chromadb.Client(
        ChromaSettings(
            persist_directory=settings.chroma_persist_dir,
        )
    )
    return client


def get_products_collection():
    client = get_chroma_client()
    return client.get_or_create_collection(name="nash_products")


def get_embedder() -> Optional[OpenAIEmbeddings]:
    """
    Get an embedding model. If OPENAI_API_KEY is not configured,
    return None so the app can gracefully fall back to SQL search.
    """
    if not settings.openai_api_key:
        return None
    # In real deployment, configure whichever embedding model you prefer
    return OpenAIEmbeddings(openai_api_key=settings.openai_api_key)


def index_products(db: Session):
    """
    Index all products from the database into ChromaDB.
    Can be called from a seed script or admin task.
    """
    embedder = get_embedder()
    if embedder is None:
        # No embedding provider configured; skip indexing.
        return

    collection = get_products_collection()

    products: Sequence[Product] = db.query(Product).all()
    if not products:
        return

    texts = [
        f"{p.name} - {p.description or ''} Line: {p.line}. Type: {p.type}. "
        f"Finish: {p.finish or ''}. Color: {p.color_name or ''} ({p.color_hex or ''})."
        for p in products
    ]
    ids = [str(p.id) for p in products]

    embeddings = embedder.embed_documents(texts)

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        metadatas=[
            {
                "id": p.id,
                "name": p.name,
                "line": p.line,
                "type": p.type,
                "finish": p.finish,
                "color_hex": p.color_hex,
            }
            for p in products
        ],
        documents=texts,
    )


def search_products_rag(query: str, k: int = 10) -> List[dict]:
    """
    Vector search over product descriptions using ChromaDB.
    Returns list of product metadata dicts sorted by similarity.
    """
    embedder = get_embedder()
    if embedder is None:
        # No embedding model configured; caller should fall back to SQL search.
        return []

    collection = get_products_collection()
    query_embedding = embedder.embed_query(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k,
    )

    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    ranked = []
    for meta, dist in zip(metadatas, distances):
        item = meta.copy() if meta else {}
        item["score"] = float(dist)
        ranked.append(item)

    return ranked


