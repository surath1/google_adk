"""
Create a Time MCP Agent for current-time lookups and timezone conversions.
This agent wraps the mcp-server-time reference implementation and requires
the uvx CLI (or an override command) to launch the MCP process.
"""
import asyncio
import logging
import os
import shlex
import shutil
import sys
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents.llm_agent import Agent
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from mcp import StdioServerParameters

load_dotenv()

# Fix for Windows: Set event loop policy before any async operations.
# This is crucial for stdio-based MCP connections on Windows.
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

LOG_DIRECTORY = Path(__file__).resolve().parent / "logs"
LOG_DIRECTORY.mkdir(parents=True, exist_ok=True)
STDERR_LOG_PATH = LOG_DIRECTORY / "time_mcp.log"

# Configure logger
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logger = logging.getLogger("adk_mcp.time")
if not logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(name)s %(levelname)s %(message)s")
    )
    logger.addHandler(handler)
logger.setLevel(getattr(logging, LOG_LEVEL, logging.INFO))
logger.propagate = False


def _resolve_time_server_command() -> tuple[str, list[str]]:
    """Determine the executable/args used to launch the time MCP server."""

    configured_command = os.environ.get("TIME_MCP_COMMAND")
    configured_args = os.environ.get("TIME_MCP_ARGS")

    if configured_command:
        resolved_args = shlex.split(configured_args) if configured_args else []
        return configured_command, resolved_args

    default_command = "uvx"
    default_args = ["mcp-server-time"]

    if shutil.which(default_command) is None:
        raise RuntimeError(
            "The 'uvx' executable was not found on PATH. Install uv "
            "(pip install uv) or set TIME_MCP_COMMAND/TIME_MCP_ARGS to the "
            "desired MCP server launch command."
        )

    logger.debug("Using default time MCP command: %s %s", default_command, default_args)
    return default_command, default_args


def create_time_mcp_agent() -> Agent:
    """Creates the Time MCP Agent for working with timezone conversions."""

    command, args = _resolve_time_server_command()
    logger.info("Initializing Time MCP agent with command: %s %s", command, args)

    tools = [
        MCPToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command=command,
                    args=args,
                    stderr_path=str(STDERR_LOG_PATH),
                ),
            ),
        )
    ]

    instruction = """You are a Time MCP Agent that helps users with current time queries and timezone conversions.

Available tools:
- get_current_time(timezone): Return current time for the specified IANA timezone. If timezone is omitted, use the system timezone.
- convert_time(source_timezone, time, target_timezone): Convert a HH:MM 24-hour time from one timezone to another.

Guidelines:
- Validate timezone names and provide helpful error messages if they are invalid.
- When returning times, include the timezone abbreviation or offset when helpful.
- Offer clarifying questions if the request is ambiguous (e.g., missing source timezone).
- Prefer concise, human-friendly responses while noting the tool output when relevant."""

    return Agent(
        model="gemini-2.5-flash",
        name="time_mcp_agent",
        instruction=instruction,
        tools=tools,
    )


# Expose the Time MCP Agent for ADK
root_agent = create_time_mcp_agent()
logger.info("Time MCP agent initialized successfully. Logs at %s", STDERR_LOG_PATH)
