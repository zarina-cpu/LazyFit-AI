import { NextResponse } from "next/server";
import { requireUser } from "@/lib/session";
import { proxyToFastApi } from "@/lib/fastapi";

export async function GET(request) {
  const { user, error, status } = await requireUser();
  if (!user) return NextResponse.json({ error }, { status });
  const result = await proxyToFastApi(request, "/api/exercises", { userId: user.id, method: "GET" });
  return NextResponse.json(result.data, { status: result.status });
}

export async function POST(request) {
  const { user, error, status } = await requireUser();
  if (!user) return NextResponse.json({ error }, { status });
  const result = await proxyToFastApi(request, "/api/exercises", { userId: user.id });
  return NextResponse.json(result.data, { status: result.status });
}
