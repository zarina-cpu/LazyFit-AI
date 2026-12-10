import { NextResponse } from "next/server";
import { proxyToFastApi } from "@/lib/fastapi";

export async function POST(request) {
  const result = await proxyToFastApi(request, "/api/auth/otp");
  return NextResponse.json(result.data, { status: result.status });
}
