"use client";
import { Upload } from "lucide-react";

interface Props {
  label: string;
  accept: string;
  file: File | null;
  onChange: (file: File | null) => void;
}

export default function UploadZone({ label, accept, file, onChange }: Props) {
  return (
    <label className="block border-2 border-dashed border-afriai/30 rounded-2xl p-6 text-center cursor-pointer hover:border-afriai hover:bg-afriai/5 transition">
      <Upload className="mx-auto h-8 w-8 text-afriai mb-2" />
      <span className="font-semibold text-afriai">{label}</span>
      <input
        type="file"
        accept={accept}
        className="hidden"
        onChange={(e) => onChange(e.target.files?.[0] || null)}
      />
      {file && <p className="mt-2 text-sm text-gray-600 truncate">📄 {file.name}</p>}
    </label>
  );
}
