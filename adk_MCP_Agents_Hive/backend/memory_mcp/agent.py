"""
Create a Memory MCP Agent that persists conversation context to a JSONL store.
The agent uses @modelcontextprotocol/server-memory and exposes tools for reading,
searching, and appending long-term memories.
"""
import asyncio
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents.llm_agent import Agent
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from mcp import StdioServerParameters

load_dotenv()

# Configure module logger
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logger = logging.getLogger("adk_mcp.memory")
if not logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(name)s %(levelname)s %(message)s")
    )
    logger.addHandler(handler)
logger.setLevel(getattr(logging, LOG_LEVEL, logging.INFO))
logger.propagate = False

# Fix for Windows: Set event loop policy before any async operations
# This is crucial for stdio-based MCP connections on Windows
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

DEFAULT_MEMORY_PATH = Path(__file__).resolve().parent / "memory/memory_graph.jsonl"
MEMORY_FILE_PATH = os.environ.get("MEMORY_FILE_PATH", str(DEFAULT_MEMORY_PATH))
MEMORY_FILE_PATH = os.path.abspath(MEMORY_FILE_PATH)

# Ensure parent directory exists so the MCP server can write to it
os.makedirs(os.path.dirname(MEMORY_FILE_PATH), exist_ok=True)
# Ensure the memory file itself exists to prevent MCP server startup errors
Path(MEMORY_FILE_PATH).touch(exist_ok=True)


def create_memory_mcp_agent() -> Agent:
    """Creates the Memory MCP Agent for managing long-term context storage."""

    logger.info("Initializing Memory MCP agent with store at %s.", MEMORY_FILE_PATH)
    tools = [
        MCPToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command="npx",
                    args=[
                        "-y",
                        "@modelcontextprotocol/server-memory",
                    ],
                    env={
                        "MEMORY_FILE_PATH": MEMORY_FILE_PATH,
                    },
                ),
            ),
        )
    ]

    instruction = """You are a Memory MCP Agent responsible for storing and retrieving structured memories.

Capabilities:
- Read memories from the configured memory store
- Append new entries to the memory store
- Search the memory store for relevant context

Guidelines:
- Use the memory MCP tool for all persistence operations
- Provide concise summaries when returning stored memories
- Confirm when new memories are successfully saved
- Respect the structure of existing memory entries"""

    return Agent(
        model="gemini-2.5-flash",
        name="memory_mcp_agent",
        instruction=instruction,
        tools=tools,
    )


# Expose the Memory MCP Agent for ADK
root_agent = create_memory_mcp_agent()
logger.info("Memory MCP agent initialized successfully.")
