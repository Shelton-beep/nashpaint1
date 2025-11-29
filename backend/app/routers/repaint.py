from fastapi import APIRouter
from pydantic import BaseModel

from ..services.virtual_repaint import generate_virtual_repaint


router = APIRouter(prefix="/api", tags=["repaint"])


class RepaintRequest(BaseModel):
    image_url: str  # Accept both URLs and relative paths
    target_hex: str


@router.post("/repaint")
def repaint(req: RepaintRequest):
    """
    Virtual repaint endpoint.
    Currently returns a placeholder; integrate real diffusion pipeline later.
    """
    result = generate_virtual_repaint(req.image_url, req.target_hex)
    return result


