import { NextRequest } from "next/server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const PY_BACKEND = process.env.PY_BACKEND || "http://127.0.0.1:8000";

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();

    const r = await fetch(`${PY_BACKEND}/copilot`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(body),
    });

    const text = await r.text();
    let payload: any;
    try { payload = JSON.parse(text); } catch { payload = { error: "invalid json from backend", raw: text }; }

    // ---- Normalize message.content to string if it’s an array of parts ----
    const content = payload?.message?.content;
    console.log("route called ===== " , content)
    if (Array.isArray(content)) {
      payload.message.content = content
        .map((p: any) => (typeof p === "string" ? p : (p?.text ?? JSON.stringify(p))))
        .join("\n")
        .trim();
    }

    return new Response(JSON.stringify(payload), {
      status: r.status === 204 ? 502 : r.status,
      headers: { "content-type": "application/json" },
    });
  } catch (e: any) {
    return new Response(JSON.stringify({ error: String(e?.message || e) }), {
      status: 502,
      headers: { "content-type": "application/json" },
    });
  }
}
