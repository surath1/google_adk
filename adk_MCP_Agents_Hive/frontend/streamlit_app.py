
"""Streamlit UI for the ADK MCP 101 sample project.

The app acts as a lightweight client for the FastAPI backend.  It allows
developers to pick an MCP agent, send test prompts, and inspect responses
without having to wire up a full frontend framework.
"""

from __future__ import annotations

import os
from typing import Dict, List

import requests
import streamlit as st


DEFAULT_BACKEND_URL = "http://localhost:8080"


def get_backend_url() -> str:
    """Return the configured backend URL."""
    return os.environ.get("ADK_MCP_BACKEND_URL", DEFAULT_BACKEND_URL).rstrip("/")


@st.cache_data(show_spinner=False)
def fetch_agents(base_url: str) -> List[Dict[str, str]]:
    """Fetch the list of registered agents from the backend."""
    response = requests.get(f"{base_url}/agents", timeout=10)
    response.raise_for_status()
    data = response.json()
    return data.get("agents", [])


def init_session_state() -> None:
    """Initialise Streamlit session state containers."""
    if "sessions" not in st.session_state:
        st.session_state.sessions = {}
    if "history" not in st.session_state:
        st.session_state.history = []
    if "backend_url" not in st.session_state:
        st.session_state.backend_url = get_backend_url()


def record_exchange(agent_id: str, user_message: str, response_payload: Dict[str, object]) -> None:
    """Persist the latest exchange in session state."""
    st.session_state.sessions[agent_id] = response_payload.get("session_id")
    st.session_state.history.append(
        {
            "agent_id": agent_id,
            "user_message": user_message,
            "agent_response": response_payload.get("response", ""),
            "event_trace": response_payload.get("event_trace", []),
        }
    )


def render_history(agent_id: str) -> None:
    """Display the conversation history for the selected agent."""
    st.subheader("Conversation")
    agent_history = [
        entry for entry in st.session_state.history if entry["agent_id"] == agent_id
    ]

    if not agent_history:
        st.info("No messages yet. Start the conversation above.")
        return

    for idx, entry in enumerate(agent_history, start=1):
        with st.container():
            st.markdown(f"**You:** {entry['user_message']}")
            st.markdown(f"**Agent:** {entry['agent_response']}")
            event_trace = entry.get("event_trace") or []
            if event_trace:
                with st.expander("Event trace", expanded=False):
                    for event in event_trace:
                        st.write(event)
            if idx < len(agent_history):
                st.markdown("---")


def main() -> None:
    """Streamlit entry point."""
    st.set_page_config(
        page_title="ADK MCP 101 Playground",
        page_icon="🤖",
        layout="wide",
    )

    init_session_state()

    st.title("ADK MCP 101 Playground")
    st.caption(
        "Interact with sample MCP agents orchestrated by the FastAPI backend. "
        "Use this UI for quick manual testing while building new integrations."
    )

    with st.sidebar:
        st.header("Configuration")
        backend_url = st.text_input(
            "Backend URL",
            value=st.session_state.backend_url,
            help="Location of the FastAPI coordinator. Defaults to http://localhost:8080",
        )
        st.session_state.backend_url = backend_url.rstrip("/") or DEFAULT_BACKEND_URL
        st.markdown("---")
        st.markdown(
            "Agents are backed by Model Context Protocol servers and executed via Google ADK Runner."
        )

    try:
        agents = fetch_agents(st.session_state.backend_url)
    except requests.RequestException as exc:
        st.error(
            f"Unable to reach the backend at {st.session_state.backend_url}. "
            f"Detail: {exc}"
        )
        return

    if not agents:
        st.warning(
            "No agents were reported by the backend. Verify the FastAPI service is running "
            "and that at least one MCP agent is registered."
        )
        return

    agent_labels = {
        agent["id"]: f"{agent.get('name', agent['id'])} ({agent['id']})"
        for agent in agents
    }

    with st.sidebar:
        st.subheader("Choose an MCP agent")
        agent_id = st.selectbox(
            "Agent",
            options=list(agent_labels.keys()),
            format_func=lambda agent_key: agent_labels.get(agent_key, agent_key),
        )

        agent_details = next((agent for agent in agents if agent["id"] == agent_id), None)
        if agent_details:
            st.markdown("**Instructions**")
            st.caption(agent_details.get("instruction") or "No instructions provided.")

    st.write(
        f"**Selected agent:** {agent_labels.get(agent_id, agent_id)}"
    )

    with st.form("chat-form", clear_on_submit=True):
        user_message = st.text_area(
            "Message",
            placeholder="Describe the kind of Airbnb you are looking for, or ask for directions.",
            height=120,
        )
        submitted = st.form_submit_button("Send")

    if submitted:
        if not user_message.strip():
            st.warning("Please enter a message before sending.")
        else:
            payload = {
                "agent_id": agent_id,
                "message": user_message,
                "session_id": st.session_state.sessions.get(agent_id),
                "user_id": "streamlit-client",
            }
            with st.spinner("Contacting the backend..."):
                try:
                    response = requests.post(
                        f"{st.session_state.backend_url}/chat",
                        json=payload,
                        timeout=60,
                    )
                    response.raise_for_status()
                except requests.RequestException as exc:
                    st.error(f"Request failed: {exc}")
                else:
                    record_exchange(agent_id, user_message, response.json())

    render_history(agent_id)


if __name__ == "__main__":
    main()

