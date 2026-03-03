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
  const upstreamUrl = new URL(`${backendBaseUrl()}/opportunities`);

  for (const key of ["type", "country", "min_age", "max_age", "limit", "offset"]) {
    const value = incomingUrl.searchParams.get(key);
    if (value && value.length > 0) {
      upstreamUrl.searchParams.set(key, value);
    }
  }

  try {
    const upstreamResponse = await fetch(upstreamUrl.toString(), {
      headers: { Accept: "application/json" },
      cache: "no-store",
    });

    const bodyText = await upstreamResponse.text();
    if (!upstreamResponse.ok) {
      return NextResponse.json(
        { error: "Upstream API request failed", status: upstreamResponse.status, body: bodyText },
        { status: upstreamResponse.status },
      );
    }

    const payload = bodyText ? JSON.parse(bodyText) : { items: [], total: 0, limit: 50, offset: 0 };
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
