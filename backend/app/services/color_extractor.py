from collections import Counter
from typing import List, Dict

from PIL import Image
import numpy as np


def extract_dominant_colors(image_path: str, num_colors: int = 5) -> List[Dict]:
    """
    Extract dominant colors from an image using quantization and frequency analysis.
    Works well with photos that have many unique colors.
    """
    try:
        image = Image.open(image_path).convert("RGB")
        # Resize for faster processing while maintaining color information
        image = image.resize((300, 300))
        
        # Convert to numpy array
        pixels = np.array(image)
        
        # Quantize colors to reduce the number of unique colors
        # This groups similar colors together
        quantized = (pixels // 32) * 32  # Quantize to 8 levels per channel (256/32 = 8)
        
        # Reshape to list of RGB tuples
        pixels_list = quantized.reshape(-1, 3)
        
        # Count color frequencies
        color_counts = Counter(map(tuple, pixels_list))
        
        # Get most common colors
        most_common = color_counts.most_common(num_colors)
        
        if not most_common:
            return []
        
        total_pixels = len(pixels_list)
        colors = []
        
        for (r, g, b), count in most_common:
            # Convert quantized color back to a representative color
            # Use the center of the quantization bin for better representation
            r_center = min(255, r + 16)
            g_center = min(255, g + 16)
            b_center = min(255, b + 16)
            
            colors.append(
                {
                    "hex": "#{:02X}{:02X}{:02X}".format(r_center, g_center, b_center),
                    "rgb": {"r": r_center, "g": g_center, "b": b_center},
                    "weight": count / float(total_pixels),
                }
            )
        
        return colors
        
    except Exception as e:
        # Fallback to simpler method if numpy is not available or fails
        try:
            image = Image.open(image_path).convert("RGB")
            image = image.resize((150, 150))
            
            # Use quantize to reduce colors
            quantized = image.quantize(colors=num_colors)
            palette = quantized.getpalette()
            
            if not palette:
                return []
            
            colors = []
            pixel_counts = Counter(quantized.getdata())
            total_pixels = sum(pixel_counts.values())
            
            for color_index, count in pixel_counts.most_common(num_colors):
                r = palette[color_index * 3]
                g = palette[color_index * 3 + 1]
                b = palette[color_index * 3 + 2]
                
                colors.append(
                    {
                        "hex": "#{:02X}{:02X}{:02X}".format(r, g, b),
                        "rgb": {"r": r, "g": g, "b": b},
                        "weight": count / float(total_pixels),
                    }
                )
            
            return colors
        except Exception as fallback_error:
            return []


