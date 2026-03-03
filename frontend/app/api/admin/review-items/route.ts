import { NextResponse } from "next/server";

function backendBaseUrl(): string {
  const configured = process.env.EUMYO_API_BASE_URL?.trim();
  if (configured) {
    return configured.replace(/\/+$/, "");
  }
  return "http://localhost:8000/api/v1";
}

export async function GET(request: Request) {
  const incomingUrl = new URL(request.url);
  const upstreamUrl = new URL(`${backendBaseUrl()}/admin/review-items`);
  const status = incomingUrl.searchParams.get("status");
  if (status && status.length > 0) {
    upstreamUrl.searchParams.set("status", status);
  }

  const authHeader = request.headers.get("authorization");
  if (!authHeader) {
    return NextResponse.json({ error: "Missing Authorization header" }, { status: 401 });
  }

  try {
    const upstreamResponse = await fetch(upstreamUrl.toString(), {
      method: "GET",
      headers: {
        Accept: "application/json",
        Authorization: authHeader,
      },
      cache: "no-store",
    });
    const bodyText = await upstreamResponse.text();
    if (!upstreamResponse.ok) {
      return NextResponse.json(
        { error: "Upstream API request failed", status: upstreamResponse.status, body: bodyText },
        { status: upstreamResponse.status },
      );
    }
    const payload = bodyText ? JSON.parse(bodyText) : [];
    return NextResponse.json(payload, { status: 200 });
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
