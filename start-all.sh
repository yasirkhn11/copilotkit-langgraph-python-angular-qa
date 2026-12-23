#!/usr/bin/env bash
# HARNESS: starts every LangGraph (Python) + Angular server on its harness ports (QA-RULES §4: never 3000/8000).
#   8381 quickstart agent (backend/main.py, the React LangGraph quickstart's FastAPI main.py; doc: 8123)
#   8382 langgraph dev for backend/c (Sub-agents graph)
#   8380 Copilot Runtime (frontend/server.ts; doc: 8200), /threads mount with CopilotKit Intelligence
#   4410 ng serve (doc: 4200)
#   4411 ng serve for frontend-headless/ (Headless UI page only: its verbatim code fails to compile with
#        today's packages, FINDINGS.md #14, so it runs apart and the other pages still build)
# Keys: backend/.env (OPENAI_API_KEY), frontend/.env.intelligence (CPK_INTELLIGENCE_API_KEY); see .env.example.
cd "$(dirname "$0")"
mkdir -p logs

(cd backend && uv run main.py > ../logs/backend-8381.log 2>&1) &  # quickstart agent (LangGraph, FastAPI)
WITH=; case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) WITH="--with colorama" ;; esac
(cd backend/c && uv run --project .. $WITH langgraph dev --port 8382 --no-browser > ../../logs/backend-8382.log 2>&1) &  # Sub-agents graph
echo "waiting for the agent server on :8381 ..."
for _ in $(seq 1 90); do
  curl -sf http://localhost:8381/health > /dev/null 2>&1 && break
  sleep 2
done

(cd frontend && npx tsx server.ts > ../logs/runtime-8380.log 2>&1) &
(cd frontend && npm start > ../logs/angular-4410.log 2>&1) &
(cd frontend-headless && npm start > ../logs/angular-headless-4411.log 2>&1) &  # HARNESS: isolated Headless UI app
wait
