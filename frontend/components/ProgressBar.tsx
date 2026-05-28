export default function ProgressBar({ status }: { status: string }) {
  return (
    <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
      <p className="text-afriai font-semibold mb-3">⏳ Analyse en cours...</p>
      <div className="w-full h-2 bg-gray-100 rounded-full overflow-hidden">
        <div className="h-full bg-gradient-to-r from-afriai to-afriai-accent animate-pulse w-2/3" />
      </div>
      <p className="mt-2 text-sm text-gray-600">{status}</p>
    </div>
  );
}
