/**
 * Route proxy optionnelle pour contourner CORS si necessaire.
 * Non utilisee par defaut (le front appelle directement le backend).
 */
import { NextRequest, NextResponse } from "next/server";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function POST(req: NextRequest) {
  const fd = await req.formData();
  const res = await fetch(`${API_URL}/api/analyze`, {
    method: "POST",
    body: fd,
  });
  const data = await res.json();
  return NextResponse.json(data, { status: res.status });
}
