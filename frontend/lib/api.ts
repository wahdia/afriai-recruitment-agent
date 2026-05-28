/**
 * Client API simple pour communiquer avec le backend FastAPI.
 */

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface AnalyzeResponse {
  job_id: string;
  output_filename: string;
  download_url: string;
}

export async function analyzeCandidates(
  excel: File,
  docx: File,
  topN: number,
  apiKey?: string
): Promise<AnalyzeResponse> {
  const fd = new FormData();
  fd.append("excel", excel);
  fd.append("docx", docx);
  fd.append("top_n", String(topN));
  if (apiKey) fd.append("api_key", apiKey);

  const res = await fetch(`${API_URL}/api/analyze`, {
    method: "POST",
    body: fd,
  });
  if (!res.ok) {
    const txt = await res.text();
    throw new Error(`API ${res.status} : ${txt}`);
  }
  return res.json();
}

export function downloadUrl(filename: string): string {
  return `${API_URL}/api/download/${filename}`;
}
