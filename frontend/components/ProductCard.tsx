import type { FC } from "react";
import { ColorSwatch } from "./ColorSwatch";

interface Product {
  id: number;
  name: string;
  description?: string | null;
  line: string;
  type: string;
  finish?: string | null;
  color_hex?: string | null;
  image_url?: string | null;
  price?: number | null;
  purchase_link?: string | null;
}

interface ProductCardProps {
  product: Product;
}

export const ProductCard: FC<ProductCardProps> = ({ product }) => {
  return (
    <div className="border border-neutral-200 rounded-lg overflow-hidden bg-white">
      {product.image_url ? (
        <div className="aspect-video bg-neutral-100 overflow-hidden">
          <img
            src={product.image_url}
            alt={product.name}
            className="w-full h-full object-cover"
          />
        </div>
      ) : product.color_hex ? (
        <div className="aspect-video flex items-center justify-center p-4">
          <ColorSwatch hex={product.color_hex} label={product.finish || ""} />
        </div>
      ) : null}
      
      <div className="p-3 space-y-2">
        <h4 className="font-semibold text-sm text-neutral-900">{product.name}</h4>
        <p className="text-xs text-neutral-600">
          {product.line} • {product.type} {product.finish ? `• ${product.finish}` : ""}
        </p>
        {product.description && (
          <p className="text-xs text-neutral-500 line-clamp-2">{product.description}</p>
        )}
        
        <div className="flex items-center justify-between pt-2 border-t border-neutral-100">
          {product.price ? (
            <span className="font-bold text-sm text-np-black">
              ${product.price.toFixed(2)}
            </span>
          ) : (
            <span className="text-xs text-neutral-500">Price on request</span>
          )}
          
          {product.purchase_link ? (
            <a
              href={product.purchase_link}
              target="_blank"
              rel="noopener noreferrer"
              className="text-xs font-semibold text-np-red hover:text-red-600 bg-np-black px-3 py-1 rounded-full"
            >
              Buy Now
            </a>
          ) : (
            <button
              type="button"
              className="text-xs font-semibold text-np-red hover:text-red-600 bg-np-black px-3 py-1 rounded-full"
            >
              View Details
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

