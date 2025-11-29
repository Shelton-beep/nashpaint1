"use client";

import { useState, useEffect } from "react";
import { ImageUploader } from "../../components/ImageUploader";
import { ColorSwatch } from "../../components/ColorSwatch";
import { RepaintPreview } from "../../components/RepaintPreview";
import { recommendColors, requestRepaint, uploadImage } from "../../lib/api";

interface DominantColor {
  hex: string;
  weight: number;
}

export default function RepaintPage() {
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [imageUrl, setImageUrl] = useState<string | null>(null);
  const [dominant, setDominant] = useState<DominantColor[]>([]);
  const [selectedHex, setSelectedHex] = useState<string | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [localPreviewUrl, setLocalPreviewUrl] = useState<string | null>(null);

  // Cleanup object URLs on unmount
  useEffect(() => {
    return () => {
      if (localPreviewUrl) {
        URL.revokeObjectURL(localPreviewUrl);
      }
    };
  }, [localPreviewUrl]);

  const handleUpload = async (file: File) => {
    setImageFile(file);
    setDominant([]);
    setSelectedHex(null);
    setPreviewUrl(null);
    
    // Show immediate preview using local object URL
    const preview = URL.createObjectURL(file);
    setLocalPreviewUrl(preview);
    setImageUrl(preview);
    
    try {
      const uploaded = await uploadImage(file);
      // For colour analysis we just need the filename - backend will resolve the path
      const filename = uploaded.filename as string;
      
      // Replace local preview with uploaded URL
      URL.revokeObjectURL(preview); // Clean up local URL
      setLocalPreviewUrl(null);
      setImageUrl(uploaded.url as string);
      
      const colorsRes = await recommendColors(filename);
      setDominant(colorsRes.dominant_colors ?? []);
      if (colorsRes.dominant_colors?.length) {
        setSelectedHex(colorsRes.dominant_colors[0].hex);
      }
    } catch (e) {
      // If upload fails, keep the local preview but show error
      console.error("Upload failed:", e);
      // Optionally: show a toast/alert to user
    }
  };

  const handleGenerate = async () => {
    if (!imageUrl || !selectedHex) return;
    setLoading(true);
    try {
      const res = await requestRepaint(imageUrl, selectedHex);
      setPreviewUrl(res.repainted_image_url as string);
    } catch (e) {
      setPreviewUrl(imageUrl);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto flex max-w-6xl flex-col gap-4 px-4 py-6 md:flex-row">
      <div className="np-panel flex-1 p-4">
        <p className="text-xs font-semibold uppercase tracking-[0.24em] text-np-red">
          Virtual Repaint
        </p>
        <p className="mb-4 text-sm text-neutral-200">
          Upload a photo of a house, interior or vehicle and explore Nash Paints colour
          options.
        </p>
        <div className="space-y-4">
          <ImageUploader label="Upload reference image" onFileSelected={handleUpload} />
          {dominant.length > 0 && (
            <div>
              <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-neutral-300">
                Detected palette
              </p>
              <div className="flex flex-wrap gap-3">
                {dominant.map(c => (
                  <ColorSwatch
                    key={c.hex}
                    hex={c.hex}
                    selected={selectedHex === c.hex}
                    onClick={() => setSelectedHex(c.hex)}
                  />
                ))}
              </div>
            </div>
          )}
          <button
            type="button"
            disabled={!imageUrl || !selectedHex || loading}
            onClick={handleGenerate}
            className="np-button-primary text-xs disabled:cursor-not-allowed disabled:opacity-60"
          >
            {loading ? "Generating preview…" : "Generate Preview"}
          </button>
        </div>
      </div>
      <div className="flex-1 space-y-4">
        {imageUrl && (
          <div className="rounded-xl border border-neutral-200 bg-white p-3 text-xs">
            <p className="mb-2 font-semibold text-neutral-800">Original image</p>
            <div className="aspect-video overflow-hidden rounded-lg bg-neutral-100">
              <img
                src={imageUrl}
                alt="Original"
                className="h-full w-full object-cover"
              />
            </div>
          </div>
        )}
        {previewUrl && selectedHex && (
          <RepaintPreview imageUrl={previewUrl} targetHex={selectedHex} />
        )}
      </div>
    </div>
  );
}


