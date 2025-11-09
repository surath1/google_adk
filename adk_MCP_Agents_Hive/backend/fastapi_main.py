
"""FastAPI entry point for the ADK MCP 101 sample project.

This service exposes a minimal REST API that coordinates multiple Model
Context Protocol (MCP) agents through the Google ADK Runner.  The backend
acts as a thin orchestration layer so that future MCP agents can be plugged
in without changing the HTTP surface.
"""

from __future__ import annotations

import asyncio
import logging
import sys
import uuid
from pathlib import Path
from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

try:
    # Ensure local package imports resolve when running as a script
    BASE_DIR = Path(__file__).resolve().parent
    if str(BASE_DIR) not in sys.path:
        sys.path.append(str(BASE_DIR))
except Exception:  # pragma: no cover - defensive safeguard
    pass

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from airbnb_mcp.agent import root_agent as airbnb_agent
from google_maps_mcp.agent import root_agent as maps_agent
from memory_mcp.agent import root_agent as memory_agent
from time_mcp.agent import root_agent as time_agent
from sequential_thinking_mcp.agent import root_agent as seq_thinking_agent
from everything_mcp.agent import root_agent as everything_agent


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("adk-mcp-101-backend")


class ChatRequest(BaseModel):
    """Incoming payload for chat interactions."""

    agent_id: str = Field(..., description="Identifier of the MCP agent to target.")
    message: str = Field(..., description="User message to send to the agent.")
    session_id: Optional[str] = Field(
        default=None,
        description="Optional session identifier for preserving context.",
    )
    user_id: Optional[str] = Field(
        default="web-user",
        description="Logical user identifier associated with the session.",
    )


class ChatResponse(BaseModel):
    """Structured response returned to clients."""

    agent_id: str
    session_id: str
    user_id: str
    response: str
    event_trace: List[Dict[str, Optional[str]]]


class AgentCoordinator:
    """Coordinates multiple MCP agents behind a single API surface."""

    def __init__(self) -> None:
        self._session_service = InMemorySessionService()
        self._agents: Dict[str, Dict[str, object]] = {
            "airbnb": {
                "agent": airbnb_agent,
                "runner": Runner(
                    agent=airbnb_agent,
                    session_service=self._session_service,
                    app_name="adk_mcp_101_airbnb",
                ),
            },
            "google_maps": {
                "agent": maps_agent,
                "runner": Runner(
                    agent=maps_agent,
                    session_service=self._session_service,
                    app_name="adk_mcp_101_maps",
                ),
            },
            "memory": {
                "agent": memory_agent,
                "runner": Runner(
                    agent=memory_agent,
                    session_service=self._session_service,
                    app_name="adk_mcp_101_memory",
                ),
            },
            "time": {
                "agent": time_agent,
                "runner": Runner(
                    agent=time_agent,
                    session_service=self._session_service,
                    app_name="adk_mcp_101_time",
                ),
            },
            "sequential_thinking": {
                "agent": seq_thinking_agent,
                "runner": Runner(
                    agent=seq_thinking_agent,
                    session_service=self._session_service,
                    app_name="adk_mcp_101_sequential_thinking",
                ),
            },
            "everything": {
                "agent": everything_agent,
                "runner": Runner(
                    agent=everything_agent,
                    session_service=self._session_service,
                    app_name="adk_mcp_101_everything",
                ),
            },
        }
        self._lock = asyncio.Lock()

    async def list_agents(self) -> List[Dict[str, str]]:
        """Return metadata for registered agents."""
        results: List[Dict[str, str]] = []
        for agent_id, data in self._agents.items():
            agent = data["agent"]
            results.append(
                {
                    "id": agent_id,
                    "name": getattr(agent, "name", agent_id),
                    "description": getattr(agent, "description", ""),
                    "instruction": getattr(agent, "instruction", ""),
                }
            )
        return results

    async def _ensure_session(
        self, *, agent_id: str, app_name: str, user_id: str, session_id: Optional[str]
    ) -> str:
        """Create or fetch a session for the given agent."""
        requested_session_id = session_id

        if requested_session_id:
            try:
                existing = await self._session_service.get_session(
                    app_name=app_name,
                    user_id=user_id,
                    session_id=requested_session_id,
                )
                existing_id = self._extract_session_id(existing)
                return existing_id or requested_session_id
            except Exception:
                logger.debug(
                    "Requested session %s not found for agent %s. A new session will be created.",
                    requested_session_id,
                    agent_id,
                )

        created = await self._session_service.create_session(
            app_name=app_name,
            user_id=user_id,
            session_id=requested_session_id,
            state={"message_history": []},
        )
        created_id = self._extract_session_id(created)
        if created_id:
            return created_id
        if requested_session_id:
            return requested_session_id
        raise HTTPException(
            status_code=500,
            detail="Session service did not return a session identifier.",
        )

    @staticmethod
    def _extract_session_id(session_obj: object) -> Optional[str]:
        """Best-effort extraction of session identifier from ADK session objects."""
        for attr in ("id", "session_id"):
            value = getattr(session_obj, attr, None)
            if value:
                return str(value)
        return None

    async def process_message(self, payload: ChatRequest) -> ChatResponse:
        """Route the message to the requested agent and capture the response."""
        agent_entry = self._agents.get(payload.agent_id)
        if not agent_entry:
            raise HTTPException(status_code=404, detail="Unknown agent_id supplied.")

        runner: Runner = agent_entry["runner"]  # type: ignore[assignment]
        app_name = getattr(runner, "app_name", f"adk_mcp_101_{payload.agent_id}")

        async with self._lock:
            session_id = await self._ensure_session(
                agent_id=payload.agent_id,
                app_name=app_name,
                user_id=payload.user_id or "web-user",
                session_id=payload.session_id,
            )

        message_content = types.Content(
            role="user",
            parts=[types.Part(text=payload.message)],
        )

        final_response: str = ""
        event_trace: List[Dict[str, Optional[str]]] = []

        try:
            for event in runner.run(
                user_id=payload.user_id or "web-user",
                session_id=session_id,
                new_message=message_content,
            ):
                event_summary = {
                    "author": getattr(event, "author", None),
                    "type": "final_response" if event.is_final_response() else getattr(
                        event, "event_type", "event"
                    ),
                }
                event_trace.append(event_summary)

                if event.is_final_response():
                    content = getattr(event, "content", None)
                    if content and getattr(content, "parts", None):
                        text_parts = [
                            getattr(part, "text", "")
                            for part in content.parts
                            if getattr(part, "text", None)
                        ]
                        final_response = "".join(text_parts).strip()
        except Exception as exc:  # pragma: no cover - runtime safeguard
            logger.exception("Failed to execute agent %s", payload.agent_id)
            raise HTTPException(
                status_code=500,
                detail=f"Agent execution failed: {exc}",
            ) from exc

        if not final_response:
            final_response = (
                "The agent did not return a final response. "
                "Check the backend logs for additional details."
            )

        return ChatResponse(
            agent_id=payload.agent_id,
            session_id=session_id,
            user_id=payload.user_id or "web-user",
            response=final_response,
            event_trace=event_trace,
        )


coordinator = AgentCoordinator()

app = FastAPI(
    title="ADK MCP 101 Backend",
    description="FastAPI service that coordinates multiple MCP agents.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
async def health_check() -> Dict[str, str]:
    """Return a simple health status."""
    return {"status": "ok"}


@app.get("/agents")
async def list_agents() -> Dict[str, List[Dict[str, str]]]:
    """List registered agents and basic metadata."""
    agents = await coordinator.list_agents()
    return {"agents": agents}


@app.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest) -> ChatResponse:
    """Send a message to an MCP agent and return the response."""
    if not payload.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message must not be empty.",
        )
    return await coordinator.process_message(payload)


@app.on_event("startup")
async def on_startup() -> None:
    logger.info("ADK MCP 101 backend is starting up with %d agent(s).", len(await coordinator.list_agents()))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "fastapi_main:app",
        host="0.0.0.0",
        port=8080,
        reload=False,
    )

