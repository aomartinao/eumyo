import { NextResponse } from "next/server";

function backendBaseUrl(): string {
  const configured = process.env.EUMYO_API_BASE_URL?.trim();
  if (configured) {
    return configured.replace(/\/+$/, "");
  }
  return "http://localhost:8000/api/v1";
}

export async function POST(
  request: Request,
  context: { params: Promise<{ itemId: string }> },
) {
  const authHeader = request.headers.get("authorization");
  if (!authHeader) {
    return NextResponse.json({ error: "Missing Authorization header" }, { status: 401 });
  }

  const params = await context.params;
  const itemId = params.itemId;
  const notePayload = (await request.json().catch(() => ({}))) as { note?: string };

  try {
    const upstreamResponse = await fetch(`${backendBaseUrl()}/admin/review-items/${itemId}/approve`, {
      method: "POST",
      headers: {
        Accept: "application/json",
        "Content-Type": "application/json",
        Authorization: authHeader,
      },
      body: JSON.stringify({ note: notePayload.note ?? null }),
      cache: "no-store",
    });
    const bodyText = await upstreamResponse.text();
    if (!upstreamResponse.ok) {
      return NextResponse.json(
        { error: "Upstream API request failed", status: upstreamResponse.status, body: bodyText },
        { status: upstreamResponse.status },
      );
    }
    return NextResponse.json(bodyText ? JSON.parse(bodyText) : {}, { status: 200 });
  } catch (error) {
    return NextResponse.json(
      {
        error: "Unable to reach backend API",
        details: error instanceof Error ? error.message : "unknown error",
      },
      { status: 502 },
    );
  }
}
