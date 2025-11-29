import type { FC } from "react";

interface RepaintPreviewProps {
  imageUrl: string;
  targetHex: string;
}

export const RepaintPreview: FC<RepaintPreviewProps> = ({ imageUrl, targetHex }) => {
  return (
    <div className="overflow-hidden rounded-xl border border-neutral-200 bg-white">
      <div className="flex items-center justify-between border-b border-neutral-200 px-3 py-2 text-xs">
        <span className="font-semibold text-neutral-700">Virtual repaint preview</span>
        <span className="font-mono text-[10px] uppercase tracking-wide text-neutral-500">
          {targetHex}
        </span>
      </div>
      <div className="relative aspect-video bg-neutral-100">
        {/* In a real deployment this will be the AI-modified image URL */}
        <img
          src={imageUrl}
          alt="Repaint preview"
          className="h-full w-full object-cover"
        />
      </div>
    </div>
  );
};


