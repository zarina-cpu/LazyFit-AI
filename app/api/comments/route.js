import { NextResponse } from "next/server";
import { requireUser } from "@/lib/session";
import { proxyToFastApi } from "@/lib/fastapi";

export async function POST(request) {
  const { user, error, status } = await requireUser();
  if (!user) return NextResponse.json({ error }, { status });
  const result = await proxyToFastApi(request, "/api/comments", { userId: user.id });
  return NextResponse.json(result.data, { status: result.status });
}
