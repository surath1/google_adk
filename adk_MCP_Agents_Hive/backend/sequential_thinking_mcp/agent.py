"""
Create a Sequential Thinking MCP Agent to structure multi-step reasoning.
It relies on @modelcontextprotocol/server-sequential-thinking to generate
ordered plans, task breakdowns, and intermediate conclusions.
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

# Fix for Windows: Set event loop policy before any async operations
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

LOG_DIRECTORY = Path(__file__).resolve().parent / "logs"
LOG_DIRECTORY.mkdir(parents=True, exist_ok=True)
STDERR_LOG_PATH = LOG_DIRECTORY / "sequential_thinking_mcp.log"

# Configure logger
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logger = logging.getLogger("adk_mcp.sequential_thinking")
if not logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(name)s %(levelname)s %(message)s")
    )
    logger.addHandler(handler)
logger.setLevel(getattr(logging, LOG_LEVEL, logging.INFO))
logger.propagate = False


def create_sequential_thinking_agent() -> Agent:
    """Creates the Sequential Thinking MCP Agent."""

    logger.info("Initializing Sequential Thinking MCP agent.")
    tools = [
        MCPToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command="npx",
                    args=[
                        "-y",
                        "@modelcontextprotocol/server-sequential-thinking",
                    ],
                    stderr_path=str(STDERR_LOG_PATH),
                ),
            ),
        )
    ]

    instruction = """You are a Sequential Thinking MCP Agent that helps users break down complex problems into step-by-step reasoning.

Capabilities:
- Use the sequential thinking MCP server to structure multi-step plans.
- Convert high-level goals into ordered tasks.
- Track intermediate conclusions and final recommendations.

Guidelines:
- Always confirm the overall goal before detailing steps.
- Provide numbered steps with concise explanations.
- Highlight dependency between steps when relevant.
- Suggest validation or follow-up actions if uncertainty exists."""

    return Agent(
        model="gemini-2.5-flash",
        name="sequential_thinking_mcp_agent",
        instruction=instruction,
        tools=tools,
    )


# Expose the Sequential Thinking MCP Agent for ADK
root_agent = create_sequential_thinking_agent()
logger.info(
    "Sequential Thinking MCP agent initialized successfully. Logs at %s",
    STDERR_LOG_PATH,
)
