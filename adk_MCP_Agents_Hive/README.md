# ADK MCP Agents Hive

Simple playground that pairs a FastAPI backend with a Streamlit UI to demo Google ADK runners talking to Model Context Protocol (MCP) servers. Six agents ship out of the box: Airbnb, Google Maps, Memory, Time, Sequential Thinking, and Everything. Use it as a one-stop sandbox for validating MCP servers and Google ADK orchestration before wiring them into larger applications.

## What You Get
- Unified REST API in `backend/fastapi_main.py` that routes `/chat` requests to the chosen agent.
- One directory per agent under `backend/*_mcp/` containing the MCP launch logic.
- Streamlit client in `frontend/streamlit_app.py` to pick an agent and chat with it.
- Log folders under each agent directory for MCP stderr output.

## Project File Diagram
```
adk_MCP_Agents_Hive/
├─ backend/
│  ├─ fastapi_main.py          # REST coordinator for all agents
│  ├─ airbnb_mcp/              # Airbnb MCP wrapper
│  ├─ google_maps_mcp/         # Google Maps MCP wrapper
│  ├─ memory_mcp/              # Persistent memory MCP wrapper
│  ├─ time_mcp/                # Time/Timezone MCP wrapper
│  ├─ sequential_thinking_mcp/ # Planning MCP wrapper
│  └─ everything_mcp/          # Demo tool suite MCP wrapper
├─ frontend/
│  └─ streamlit_app.py         # Playground UI
└─ README.md
```

## Requirements
- Python 3.10 or newer.
- Node.js 18+ (provides `npx` for most MCP servers).
- `uv` CLI (`pip install uv`) so the Time agent can run `uvx mcp-server-time`, or override the command.
- Google Cloud account with Vertex AI access and service account credentials for the ADK runner.
- Google Maps API key.

## Setup
```bash
cd adk_MCP_Agents_Hive
python -m venv .venv
.venv\Scripts\activate  # adjust for your shell
pip install --upgrade pip
pip install -r requirements.txt
```

## Environment Variables
Set before launching the backend:

| Name | Purpose |
| --- | --- |
| `GOOGLE_APPLICATION_CREDENTIALS` | Path to service account JSON for Vertex AI |
| `GOOGLE_CLOUD_PROJECT` | GCP project for ADK runner |
| `GOOGLE_CLOUD_LOCATION` | Region (for example `us-central1`) |
| `GOOGLE_MAPS_API_KEY` | Needed by the Google Maps MCP server |

Optional overrides:
- `LOG_LEVEL` – change logging verbosity.
- `MEMORY_FILE_PATH` – custom storage file for the Memory agent.
- `TIME_MCP_COMMAND` / `TIME_MCP_ARGS` – replace the default `uvx mcp-server-time`.
- `EVERYTHING_MCP_COMMAND` / `EVERYTHING_MCP_ARGS` – replace the default `npx @modelcontextprotocol/server-everything`.
- `ADK_MCP_BACKEND_URL` – point the Streamlit UI at a non-default backend URL.

## Run the Backend
```bash
cd backend
uvicorn fastapi_main:app --host 0.0.0.0 --port 8080
```
Health checks:
```bash
curl http://localhost:8080/health
curl http://localhost:8080/agents
```

## Run the Streamlit UI
In another shell (same virtual environment):
```bash
streamlit run frontend/streamlit_app.py
```
Pick an agent in the sidebar, send prompts, and inspect the event trace that comes back from the backend.

## Simple Workflow Diagram
```
User Prompt
   │
   ▼
Streamlit UI (frontend/streamlit_app.py)
   │ HTTP POST /chat
   ▼
FastAPI Backend (backend/fastapi_main.py)
   │ delegates via Google ADK Runner
   ▼
Selected MCP Agent (backend/<agent>_mcp/agent.py)
   │ communicates with MCP server (npx/uvx)
   ▼
MCP Tool Output → Response aggregated by backend → Returned to UI
```

## Troubleshooting
- Install Node.js if the agents that use `npx` fail to start.
- Install `uv` (or override `TIME_MCP_COMMAND`) if the Time agent reports that `uvx` is missing.
- Confirm Google credentials and Maps key when the backend raises authentication errors.
- Free up port 8080 (backend) or 8501 (Streamlit) if something else is listening.
- First launch can take a while: `npx` downloads the MCP packages on demand.

