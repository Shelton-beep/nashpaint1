"use client";

import { useState } from "react";
import { searchProducts } from "../../lib/api";
import { ColorSwatch } from "../../components/ColorSwatch";

interface Product {
  id: number;
  name: string;
  description?: string | null;
  line: string;
  type: string;
  finish?: string | null;
  color_hex?: string | null;
}

export default function ProductsPage() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<Product[]>([]);
  const [loading, setLoading] = useState(false);
  const [palette, setPalette] = useState<Product[]>([]);

  const handleSearch = async () => {
    if (!query.trim()) return;
    setLoading(true);
    try {
      const data = await searchProducts(query.trim());
      setResults(data.results ?? []);
    } catch (e) {
      setResults([]);
    } finally {
      setLoading(false);
    }
  };

  const togglePalette = (product: Product) => {
    setPalette(prev =>
      prev.some(p => p.id === product.id)
        ? prev.filter(p => p.id !== product.id)
        : [...prev, product]
    );
  };

  return (
    <div className="mx-auto flex max-w-6xl flex-col gap-4 px-4 py-6">
      <div className="np-panel p-4">
        <div className="mb-4 flex flex-col gap-2 md:flex-row md:items-end md:justify-between">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.24em] text-np-red">
              Products
            </p>
            <p className="text-sm text-neutral-200">
              Search Nash Paints products by colour, surface, finish or line.
            </p>
          </div>
          <div className="flex gap-2">
            <input
              value={query}
              onChange={e => setQuery(e.target.value)}
              onKeyDown={e => e.key === "Enter" && handleSearch()}
              placeholder="e.g. matt white interior, automotive red, roof waterproofing…"
              className="w-full rounded-full border border-neutral-600 bg-black/40 px-3 py-2 text-sm text-white placeholder:text-neutral-500 focus:border-np-red focus:outline-none md:w-96"
            />
            <button
              type="button"
              onClick={handleSearch}
              disabled={loading}
              className="np-button-primary text-xs"
            >
              {loading ? "Searching…" : "Search"}
            </button>
          </div>
        </div>
        {palette.length > 0 && (
          <div className="mb-4 rounded-xl bg-white/5 p-3">
            <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-neutral-300">
              Your palette
            </p>
            <div className="flex flex-wrap gap-3">
              {palette.map(p => (
                <ColorSwatch
                  key={p.id}
                  hex={p.color_hex || "#FFFFFF"}
                  label={p.name}
                  selected
                  onClick={() => togglePalette(p)}
                />
              ))}
            </div>
          </div>
        )}
        <div className="grid gap-3 md:grid-cols-2">
          {results.map(p => (
            <div
              key={p.id}
              className="flex gap-3 rounded-xl border border-white/10 bg-black/40 p-3"
            >
              <div className="w-20">
                <ColorSwatch
                  hex={p.color_hex || "#FFFFFF"}
                  label={p.finish || ""}
                />
              </div>
              <div className="flex-1 text-xs text-neutral-100">
                <p className="text-sm font-semibold text-white">{p.name}</p>
                <p className="mb-1 text-[11px] text-neutral-300">
                  {p.line} • {p.type} {p.finish ? `• ${p.finish}` : ""}
                </p>
                <p className="mb-2 line-clamp-2 text-[11px] text-neutral-300">
                  {p.description}
                </p>
                <button
                  type="button"
                  onClick={() => togglePalette(p)}
                  className="rounded-full border border-np-red bg-np-red px-3 py-1 text-[11px] font-semibold text-white hover:bg-red-600"
                >
                  {palette.some(x => x.id === p.id)
                    ? "Remove from palette"
                    : "Add to palette"}
                </button>
              </div>
            </div>
          ))}
          {!loading && results.length === 0 && (
            <p className="text-xs text-neutral-400">
              No products yet. Try searching for “interior matt white”, “steel primer”
              or “automotive red”.
            </p>
          )}
        </div>
      </div>
    </div>
  );
}


