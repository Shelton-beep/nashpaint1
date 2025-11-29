import { useRef, type ChangeEvent, type FC } from "react";

interface ImageUploaderProps {
  onFileSelected: (file: File) => void;
  label?: string;
}

export const ImageUploader: FC<ImageUploaderProps> = ({ onFileSelected, label }) => {
  const inputRef = useRef<HTMLInputElement | null>(null);

  const handleChange = (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      onFileSelected(file);
    }
  };

  return (
    <div>
      {label && (
        <p className="mb-2 text-xs font-medium uppercase tracking-[0.18em] text-neutral-500">
          {label}
        </p>
      )}
      <button
        type="button"
        onClick={() => inputRef.current?.click()}
        className="w-full rounded-xl border border-dashed border-neutral-400 bg-white/60 px-4 py-6 text-center text-xs text-neutral-600 hover:border-np-red hover:bg-red-50"
      >
        <span className="font-semibold text-np-black">Click to upload</span> or drag
        and drop a photo of your house, room or car.
      </button>
      <input
        ref={inputRef}
        type="file"
        accept="image/*"
        className="hidden"
        onChange={handleChange}
      />
    </div>
  );
};


