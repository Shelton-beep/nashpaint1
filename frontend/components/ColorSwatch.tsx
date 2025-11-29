import type { FC } from "react";
import { cn } from "../lib/utils";

interface ColorSwatchProps {
  hex: string;
  label?: string;
  selected?: boolean;
  onClick?: () => void;
}

export const ColorSwatch: FC<ColorSwatchProps> = ({
  hex,
  label,
  selected,
  onClick
}) => {
  return (
    <button
      type="button"
      onClick={onClick}
      className={cn(
        "flex flex-col items-center gap-1 rounded-xl border p-2 text-xs",
        selected ? "border-np-red ring-2 ring-np-red" : "border-neutral-200"
      )}
    >
      <div
        className="h-12 w-full rounded-lg border border-black/10"
        style={{ backgroundColor: hex }}
      />
      <span className="font-mono text-[10px] uppercase tracking-wide text-neutral-700">
        {hex}
      </span>
      {label && (
        <span className="line-clamp-1 text-[11px] text-neutral-500">{label}</span>
      )}
    </button>
  );
};


