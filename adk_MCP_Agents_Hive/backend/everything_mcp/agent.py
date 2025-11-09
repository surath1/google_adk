"""
Create an Everything MCP Agent that surfaces the full demo tool suite.
It launches @modelcontextprotocol/server-everything via npx (or overrides)
to expose calculators, Lorem Ipsum generators, sample datasets, and more.
"""
import asyncio
import logging
import shlex
import shutil
import sys
import os
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents.llm_agent import Agent
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from mcp import StdioServerParameters

load_dotenv()

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

LOG_DIRECTORY = Path(__file__).resolve().parent / "logs"
LOG_DIRECTORY.mkdir(parents=True, exist_ok=True)
STDERR_LOG_PATH = LOG_DIRECTORY / "everything_mcp.log"

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logger = logging.getLogger("adk_mcp.everything")
if not logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(name)s %(levelname)s %(message)s")
    )
    logger.addHandler(handler)
logger.setLevel(getattr(logging, LOG_LEVEL, logging.INFO))
logger.propagate = False


def _resolve_everything_server_command() -> tuple[str, list[str]]:
    """Determine the command used to start the everything MCP server."""
    configured_command = os.environ.get("EVERYTHING_MCP_COMMAND")
    configured_args = os.environ.get("EVERYTHING_MCP_ARGS")

    if configured_command:
        resolved_args = shlex.split(configured_args) if configured_args else []
        logger.debug(
            "Using overridden everything MCP command: %s %s",
            configured_command,
            resolved_args,
        )
        return configured_command, resolved_args

    default_command = "npx"
    default_args = ["-y", "@modelcontextprotocol/server-everything"]

    if shutil.which(default_command) is None:
        raise RuntimeError(
            "The 'npx' executable was not found on PATH. "
            "Install Node.js or set EVERYTHING_MCP_COMMAND/EVERYTHING_MCP_ARGS "
            "to the desired MCP server launch command."
        )

    logger.debug("Using default everything MCP command: %s %s", default_command, default_args)
    return default_command, default_args


def create_everything_mcp_agent() -> Agent:
    """Creates the Everything MCP Agent."""

    command, args = _resolve_everything_server_command()
    logger.info("Initializing Everything MCP agent with command: %s %s", command, args)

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

    instruction = """You are an Everything MCP Agent with access to the full suite of demo tools from the everything MCP server.

Capabilities (depend on the MCP tool list):
- Generate example data such as todos, contacts, and bookmarks.
- Perform list operations, filtering, and transformations.
- Access calculator, lorem ipsum, and mock content utilities.
- Explore nested tool namespaces exposed by the server.

Guidelines:
- Inspect the available tools before acting; describe which tool you are invoking.
- Provide clear, organized responses summarizing tool outputs.
- State when returning mock/demo data versus real information.
- When multiple tools could help, suggest options and pick the best fit."""

    return Agent(
        model="gemini-2.5-flash",
        name="everything_mcp_agent",
        instruction=instruction,
        tools=tools,
    )


root_agent = create_everything_mcp_agent()
logger.info("Everything MCP agent initialized successfully. Logs at %s", STDERR_LOG_PATH)
