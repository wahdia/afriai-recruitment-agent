"use client";

interface Props {
  topN: number;
  apiKey: string;
  onTopNChange: (n: number) => void;
  onApiKeyChange: (k: string) => void;
}

export default function ConfigPanel({
  topN,
  apiKey,
  onTopNChange,
  onApiKeyChange,
}: Props) {
  return (
    <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 space-y-4">
      <div>
        <label className="block text-sm font-semibold text-afriai mb-2">
          Top N candidats à retenir :{" "}
          <span className="text-afriai-accent">{topN}</span>
        </label>
        <input
          type="range"
          min={1}
          max={50}
          value={topN}
          onChange={(e) => onTopNChange(Number(e.target.value))}
          className="w-full accent-afriai"
        />
      </div>
      <div>
        <label className="block text-sm font-semibold text-afriai mb-2">
          Clé API Mistral (optionnel)
        </label>
        <input
          type="password"
          value={apiKey}
          onChange={(e) => onApiKeyChange(e.target.value)}
          placeholder="Laisser vide pour utiliser celle du serveur"
          className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:ring-2 focus:ring-afriai outline-none"
        />
      </div>
    </div>
  );
}
