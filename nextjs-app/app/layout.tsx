
import type { Metadata } from "next";
import { CopilotKit } from "@copilotkit/react-core";
import "@copilotkit/react-ui/styles.css";
import Providers from "./providers";

export const metadata: Metadata = {
  title: "CopilotKit x LangGraph Demo",
  description: "Next.js frontend that talks to Python FastAPI via CopilotKit runtime",
};

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
               <Providers>{children}</Providers>

      </body>
    </html>
  );
}
