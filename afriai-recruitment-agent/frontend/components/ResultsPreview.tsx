"use client";
import { Download } from "lucide-react";

interface Props {
  downloadUrl: string | null;
}

export default function ResultsPreview({ downloadUrl }: Props) {
  if (!downloadUrl) return null;
  return (
    <div className="bg-gradient-to-br from-afriai to-afriai-light text-white p-6 rounded-2xl shadow-lg">
      <h3 className="font-bold text-xl mb-2">✅ Analyse terminée</h3>
      <p className="text-indigo-100 mb-4">
        Le fichier Excel des candidats scorés est prêt.
      </p>
      <a
        href={downloadUrl}
        download
        className="inline-flex items-center gap-2 bg-white text-afriai px-5 py-3 rounded-lg font-semibold hover:bg-gray-100 transition"
      >
        <Download className="h-5 w-5" />
        Télécharger le fichier Excel
      </a>
    </div>
  );
}
