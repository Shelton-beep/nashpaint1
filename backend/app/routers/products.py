from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..db import get_db
from ..models.product import Product
from ..services.rag_service import search_products_rag


router = APIRouter(prefix="/api/products", tags=["products"])


class ProductOut(BaseModel):
    id: int
    name: str
    description: str | None = None
    line: str
    type: str
    finish: str | None = None
    base: str | None = None
    color_name: str | None = None
    color_hex: str | None = None
    image_url: str | None = None
    coverage_m2_per_litre: float | None = None
    price: float | None = None
    purchase_link: str | None = None

    class Config:
        orm_mode = True


class ProductSearchRequest(BaseModel):
    query: str
    limit: int = 10


class ProductSearchResponse(BaseModel):
    results: List[ProductOut]


@router.post("/search", response_model=ProductSearchResponse)
def search_products(
    payload: ProductSearchRequest, db: Session = Depends(get_db)
) -> ProductSearchResponse:
    """
    Hybrid RAG + SQL keyword search for products.
    """
    query = payload.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty.")

    # First try vector search via ChromaDB
    rag_results = search_products_rag(query, k=payload.limit)
    rag_ids = [int(r["id"]) for r in rag_results if "id" in r]

    products: List[Product] = []
    if rag_ids:
        products = (
            db.query(Product)
            .filter(Product.id.in_(rag_ids))
            .order_by(Product.id.in_(rag_ids).desc())
            .all()
        )

    # Fallback / supplement: SQL keyword search
    if len(products) < payload.limit:
        remaining = payload.limit - len(products)
        keyword_matches = (
            db.query(Product)
            .filter(
                or_(
                    Product.name.ilike(f"%{query}%"),
                    Product.description.ilike(f"%{query}%"),
                    Product.line.ilike(f"%{query}%"),
                    Product.type.ilike(f"%{query}%"),
                )
            )
            .limit(remaining)
            .all()
        )
        # Avoid duplicates
        seen_ids = {p.id for p in products}
        products.extend([p for p in keyword_matches if p.id not in seen_ids])

    return ProductSearchResponse(results=products)


