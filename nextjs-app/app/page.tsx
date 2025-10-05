"use client";
import { useState } from "react";
import { CopilotChat } from "@copilotkit/react-ui";

export default function Page() {
  const [welcome] = useState("Hi! Ask me anything.");
  return (
    <main style={{ maxWidth: 820, margin: "40px auto", padding: 16 }}>
      <h1>CopilotKit × LangGraph</h1>
      <p>Type a message below. This calls the Next.js API which proxies to FastAPI.</p>
      <div style={{ height: 560, border: "1px solid #eee", borderRadius: 12, overflow: "hidden", marginTop: 16 }}>
        <CopilotChat  />
      </div>
    </main>
  );
}
