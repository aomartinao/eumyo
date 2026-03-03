import { NextResponse } from "next/server";

function backendBaseUrl(): string {
  const configured = process.env.EUMYO_API_BASE_URL?.trim();
  if (configured) {
    return configured.replace(/\/+$/, "");
  }
  return "http://localhost:8000/api/v1";
}

export async function GET() {
  const upstreamUrl = `${backendBaseUrl()}/opportunities/filters`;
  try {
    const upstreamResponse = await fetch(upstreamUrl, {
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

    const payload = bodyText ? JSON.parse(bodyText) : { types: [], countries: [] };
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
