const PY_BACKEND = process.env.PY_BACKEND || "http://127.0.0.1:8000";

export async function GET() {
  const r = await fetch(`${PY_BACKEND}/copilot/info`);
  const text = await r.text();
  return new Response(text, { status: r.status, headers: { "content-type": "application/json" } });
}
