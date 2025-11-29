import os
import uuid
from pathlib import Path
from typing import Dict
from urllib.parse import urlparse

from PIL import Image, ImageEnhance, ImageFilter
import numpy as np


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Convert hex color to RGB tuple."""
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))


def apply_color_overlay(image_path: str, target_hex: str, output_dir: Path) -> str:
    """
    Apply a color overlay effect to simulate repainting.
    This is a simple visual effect - in production, use real AI image-to-image models.
    """
    # Open and process the image
    img = Image.open(image_path).convert("RGB")
    
    # Get target color RGB
    target_rgb = hex_to_rgb(target_hex)
    
    # Convert to numpy array for processing
    img_array = np.array(img, dtype=np.float32)
    
    # Create a color overlay (blend the target color with the image)
    # This simulates painting over the image with the selected color at 30% opacity
    overlay = np.zeros_like(img_array)
    overlay[:, :] = target_rgb
    overlay_alpha = 0.3  # 30% opacity for the color overlay
    
    # Blend the overlay with the original image
    blended = img_array * (1 - overlay_alpha) + overlay * overlay_alpha
    
    # Convert back to PIL Image
    result_img = Image.fromarray(blended.astype(np.uint8))
    
    # Apply a slight blur to simulate paint texture
    result_img = result_img.filter(ImageFilter.GaussianBlur(radius=0.5))
    
    # Save the processed image
    output_dir.mkdir(parents=True, exist_ok=True)
    output_filename = f"repaint_{uuid.uuid4().hex}.jpg"
    output_path = output_dir / output_filename
    result_img.save(output_path, "JPEG", quality=85)
    
    # Return the public URL path
    return f"/static/repaints/{output_filename}"


def generate_virtual_repaint(image_url: str, target_hex: str) -> Dict:
    """
    Generate a virtual repaint preview by applying a color overlay effect.
    In production, replace this with a real AI image-to-image diffusion pipeline
    (Stability AI, SDXL inpainting, or OpenAI image editing).
    """
    try:
        # Parse the image URL to get the local file path
        parsed = urlparse(image_url)
        if parsed.scheme in ("http", "https"):
            # If it's a full URL, extract the path
            if "/static/uploads/" in parsed.path:
                filename = os.path.basename(parsed.path)
                # Resolve from project root
                project_root = Path(__file__).parent.parent.parent.parent
                image_path = project_root / "backend" / "uploads" / filename
            else:
                raise ValueError(f"Cannot resolve image path from URL: {image_url}")
        else:
            # Assume it's already a local path
            image_path = Path(image_url)
            if not image_path.is_absolute():
                project_root = Path(__file__).parent.parent.parent.parent
                image_path = project_root / image_path
        
        if not image_path.exists():
            raise FileNotFoundError(f"Image not found: {image_path}")
        
        # Create output directory for repainted images
        project_root = Path(__file__).parent.parent.parent.parent
        output_dir = project_root / "backend" / "repaints"
        
        # Apply color overlay effect
        repainted_url = apply_color_overlay(str(image_path), target_hex, output_dir)
        
        return {
            "input_image_url": image_url,
            "target_hex": target_hex,
            "repainted_image_url": repainted_url,
            "note": "This is a color overlay preview. For production, integrate a real AI image-to-image model.",
        }
    except Exception as e:
        # Fallback: return original image if processing fails
        return {
            "input_image_url": image_url,
            "target_hex": target_hex,
            "repainted_image_url": image_url,
            "note": f"Preview generation failed: {str(e)}",
        }


