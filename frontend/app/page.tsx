"use client";
import { useState } from "react";
import Header from "@/components/Header";
import UploadZone from "@/components/UploadZone";
import ConfigPanel from "@/components/ConfigPanel";
import ProgressBar from "@/components/ProgressBar";
import ResultsPreview from "@/components/ResultsPreview";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function Home() {
  const [excel, setExcel] = useState<File | null>(null);
  const [docx, setDocx] = useState<File | null>(null);
  const [topN, setTopN] = useState(10);
  const [apiKey, setApiKey] = useState("");
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState("");
  const [downloadUrl, setDownloadUrl] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleAnalyze = async () => {
    if (!excel || !docx) {
      setError("Merci de fournir les deux fichiers.");
      return;
    }
    setError(null);
    setLoading(true);
    setStatus("Envoi des fichiers et lancement des agents...");
    try {
      const fd = new FormData();
      fd.append("excel", excel);
      fd.append("docx", docx);
      fd.append("top_n", String(topN));
      if (apiKey) fd.append("api_key", apiKey);

      const res = await fetch(`${API_URL}/api/analyze`, {
        method: "POST",
        body: fd,
      });
      if (!res.ok) throw new Error(`Erreur serveur (${res.status})`);
      const data = await res.json();
      setDownloadUrl(`${API_URL}${data.download_url}`);
      setStatus("");
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-gray-50">
      <Header />
      <div className="max-w-5xl mx-auto p-6 space-y-6 -mt-4">
        <section className="grid md:grid-cols-2 gap-4">
          <UploadZone
            label="Excel des candidatures (.xlsx)"
            accept=".xlsx"
            file={excel}
            onChange={setExcel}
          />
          <UploadZone
            label="Offre d'emploi (.docx)"
            accept=".docx"
            file={docx}
            onChange={setDocx}
          />
        </section>

        <ConfigPanel
          topN={topN}
          apiKey={apiKey}
          onTopNChange={setTopN}
          onApiKeyChange={setApiKey}
        />

        <button
          onClick={handleAnalyze}
          disabled={loading}
          className="w-full bg-afriai hover:bg-afriai-light text-white font-bold py-4 rounded-2xl shadow-md transition disabled:opacity-50"
        >
          {loading ? "Analyse en cours..." : "🚀 Lancer l'analyse"}
        </button>

        {error && (
          <div className="bg-red-50 text-red-700 p-4 rounded-xl">{error}</div>
        )}
        {loading && <ProgressBar status={status} />}
        <ResultsPreview downloadUrl={downloadUrl} />
      </div>

      <footer className="text-center text-gray-500 text-sm py-6">
        © AfriAI Solutions — Dakar, Sénégal
      </footer>
    </main>
  );
}
