import os
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..db import get_db
from ..models.product import Product
from ..services.color_extractor import extract_dominant_colors


router = APIRouter(prefix="/api/colors", tags=["colors"])


class ColorInfo(BaseModel):
    hex: str
    weight: float


class ColorRecommendationRequest(BaseModel):
    image_path: str


class RecommendedProduct(BaseModel):
    id: int
    name: str
    color_hex: str | None = None
    line: str
    type: str
    finish: str | None = None


class ColorRecommendationResponse(BaseModel):
    dominant_colors: List[ColorInfo]
    recommended_products: List[RecommendedProduct]


@router.post("/recommend", response_model=ColorRecommendationResponse)
def recommend_colors(
    payload: ColorRecommendationRequest, db: Session = Depends(get_db)
) -> ColorRecommendationResponse:
    """
    Given an uploaded image path, extract dominant colors and recommend
    closest Nash Paint products.
    """
    image_path = payload.image_path
    
    # Resolve the path - handle both relative and absolute paths
    if not os.path.isabs(image_path):
        # If it's just a filename, construct the path to backend/uploads
        # If it's a relative path like "backend/uploads/filename", resolve from project root
        if "/" in image_path:
            # Has path components - resolve from project root
            project_root = Path(__file__).parent.parent.parent.parent
            full_path = project_root / image_path
        else:
            # Just a filename - assume it's in backend/uploads
            project_root = Path(__file__).parent.parent.parent.parent
            full_path = project_root / "backend" / "uploads" / image_path
    else:
        full_path = Path(image_path)
    
    if not full_path.exists():
        raise HTTPException(status_code=400, detail=f"Image not found at {full_path}")
    
    try:
        dominant = extract_dominant_colors(str(full_path))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error extracting colors: {str(e)}")

    if not dominant:
        raise HTTPException(status_code=400, detail="Could not extract colors.")

    # Naive matching: find products with closest hex match
    products = db.query(Product).filter(Product.color_hex.isnot(None)).all()

    def hex_to_rgb(h: str) -> tuple[int, int, int]:
        h = h.lstrip("#")
        return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore

    recommendations: list[RecommendedProduct] = []

    for color in dominant:
        target_rgb = hex_to_rgb(color["hex"])
        best_product = None
        best_distance = 1e9
        for p in products:
            if not p.color_hex:
                continue
            pr, pg, pb = hex_to_rgb(p.color_hex)
            dist = (pr - target_rgb[0]) ** 2 + (pg - target_rgb[1]) ** 2 + (
                pb - target_rgb[2]
            ) ** 2
            if dist < best_distance:
                best_distance = dist
                best_product = p
        if best_product:
            recommendations.append(
                RecommendedProduct(
                    id=best_product.id,
                    name=best_product.name,
                    color_hex=best_product.color_hex,
                    line=best_product.line,
                    type=best_product.type,
                    finish=best_product.finish,
                )
            )

    return ColorRecommendationResponse(
        dominant_colors=[
            ColorInfo(hex=c["hex"], weight=c["weight"]) for c in dominant
        ],
        recommended_products=recommendations,
    )


