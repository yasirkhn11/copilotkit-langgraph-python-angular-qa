/**
 * ADDED: Copilot Runtime for this harness (the Angular quickstart never shows one for LangGraph:
 * its runtime callout links a guide whose only server is a Next.js route; FINDINGS.md #1).
 * Shape: the Node listener from @copilotkit/runtime/v2/node (standalone Angular quickstart), with an
 * HttpAgent pointed at the LangGraph agent server in ../backend (agent_server.py mounts each agent
 * at /<name>, the quickstart's "point Copilot Runtime at http://localhost:8000/<agent name>").
 * Ports: runtime 8380 (doc: 8200), agent 8381 (doc: 8000). Override with PORT / AGENT_URL.
 * `support` resolves to the same agent so doc snippets with agentId="support" run verbatim.
 */
// quickstart : copilot runtime
import { createServer } from "node:http";
import { CopilotKitIntelligence, CopilotRuntime, InMemoryAgentRunner } from "@copilotkit/runtime/v2";
import { createCopilotNodeListener } from "@copilotkit/runtime/v2/node";
import { HttpAgent } from "@ag-ui/client";
import { LangGraphAgent } from "@copilotkit/runtime/langgraph"; // ADDED: Sub-agents graph runs under langgraph dev (backend/c)
import { authApp } from "./auth-runtime"; // CHANGED: Authentication guide hook, served under /auth
import { createTranscriptionService } from "./lib/transcription-service"; // CHANGED: doc path src/lib/transcription-service.ts (generic /voice page); kept outside the Angular src tree

const agentUrl =
  process.env["AGENT_URL"] ?? "http://localhost:8381/"; // CHANGED: LangGraph agent server (backend/main.py, AG-UI at /), port 8381 (doc: 8000)
// HARNESS: the quickstart main.py graph never binds frontend tools, and the Angular pages show no agent of their own;
// the guide pages run on the HITL page's frontend_tools.py graph (CopilotKitMiddleware), langgraph dev on 8382.
const LANGGRAPH_URL = process.env["LANGGRAPH_DEPLOYMENT_URL"] ?? "http://localhost:8382";
const guideAgent = () => new LangGraphAgent({ deploymentUrl: LANGGRAPH_URL, graphId: "frontend_tools_c" });

// quickstart : copilot runtime start
const runtime = new CopilotRuntime({
  agents: {
    // quickstart : connect selected agent backend
    default: guideAgent(), // HARNESS: see guideAgent above (doc: the selected agent backend)
    // chat ui : support agent
    support: guideAgent(), // HARNESS
    // CHANGED: the Headless Interrupts page injects "ticketing", which no page registers or shows; no
    // page gives an agent that interrupts, so it gets the guide agent (FINDINGS.md).
    ticketing: guideAgent(), // HARNESS
    // CHANGED: Sub-agents page graph (backend/c/subagents.py, langgraph dev on 8382).
    subagents: new LangGraphAgent({ deploymentUrl: LANGGRAPH_URL, graphId: "subagents" }),
  },
  // a2ui : enable a2ui middleware start
  a2ui: {},
  // a2ui : enable a2ui middleware end
});
// quickstart : copilot runtime end

const port = Number(process.env["PORT"] ?? 8380); // CHANGED: runtime port 8380 (doc uses 8200; harness port)

// quickstart : create copilot node listener start
const copilotListener = createCopilotNodeListener({
  runtime,
  basePath: "/api/copilotkit",
  cors: true,
});
// CHANGED: threads pages (Threads Drawer, Headless Threads) need CopilotKit Intelligence; neither page
// says where its key goes. Mounted under /threads only when CPK_INTELLIGENCE_API_KEY is set (QA-RULES 9a).
try { process.loadEnvFile(".env.intelligence"); } catch {} // CHANGED: local key file (gitignored); CI passes the env var
const threadsListener = process.env["CPK_INTELLIGENCE_API_KEY"]
  ? createCopilotNodeListener({
      runtime: new CopilotRuntime({
        agents: { default: new HttpAgent({ url: agentUrl }), support: new HttpAgent({ url: agentUrl }) },
        intelligence: new CopilotKitIntelligence({ apiKey: process.env["CPK_INTELLIGENCE_API_KEY"]! }),
        identifyUser: async () => ({ id: "lgp-angular-qa-user", name: "LGP Angular QA" }), // CHANGED: no auth here
      }),
      basePath: "/api/copilotkit",
      cors: true,
    })
  : null;
if (!threadsListener) console.warn("CPK_INTELLIGENCE_API_KEY not set: /threads runtime not mounted");

// CHANGED: Voice page backend, from the generic /voice page's Backend section (its only server is a
// Next.js route `app/api/copilotkit-voice/[[...slug]]/route.ts`; ported to this Node listener under /voice).
// The doc's `createBuiltInAgent()` demo helper is replaced by the quickstart agent ("replace them with your own agent").
try { process.loadEnvFile("../backend/.env"); } catch {} // CHANGED: OpenAI key lives in backend/.env
process.env["OPENAI_TRANSCRIPTION_API_KEY"] ??= process.env["OPENAI_API_KEY"]; // CHANGED: doc's key name, same OpenAI key
const voiceRuntime = new CopilotRuntime({
  agents: { default: new HttpAgent({ url: agentUrl }) },
  runner: new InMemoryAgentRunner(),
  transcriptionService: createTranscriptionService(),
});
const voiceListener = createCopilotNodeListener({
  runtime: voiceRuntime,
  basePath: "/api/copilotkit-voice",
  cors: true,
});

// CHANGED: /auth/* goes to the Authentication guide's hooked runtime (auth-runtime.ts).
createServer((req, res) => {
  if (threadsListener && req.url?.startsWith("/threads/")) {
    req.url = req.url.slice("/threads".length);
    threadsListener(req, res);
    return;
  }
  if (req.url?.startsWith("/voice/")) {
    req.url = req.url.slice("/voice".length);
    voiceListener(req, res);
    return;
  }
  if (req.url?.startsWith("/auth/")) {
    req.url = req.url.slice("/auth".length);
    authApp(req, res);
    return;
  }
  copilotListener(req, res);
}).listen(port, () => {
  console.log(
    `Copilot Runtime listening at http://localhost:${port}/api/copilotkit`,
  );
  console.log(`LangGraph agent: ${agentUrl}`);
});
// quickstart : create copilot node listener end
