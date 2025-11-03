import asyncio
import sys
from pathlib import Path
from google.adk.agents.llm_agent import Agent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioServerParameters

from sqlight_local_mcp.prompt import DB_MCP_PROMPT

# Fix for Windows: Set event loop policy before any async operations
# This is crucial for stdio-based MCP connections on Windows
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# IMPORTANT: Dynamically compute the absolute path to your server.py script
PATH_TO_YOUR_MCP_SERVER_SCRIPT = str((Path(__file__).parent / "server.py").resolve())


root_agent = Agent(
    model="gemini-2.5-flash",
    name="root_agent",
    instruction=DB_MCP_PROMPT,
    tools=[
        MCPToolset(
            connection_params=StdioServerParameters(
                command=sys.executable,  # Use the same Python interpreter
                args=["-u", PATH_TO_YOUR_MCP_SERVER_SCRIPT],  # -u for unbuffered output
                env={
                    "PYTHONIOENCODING": "utf-8",
                    "PYTHONUNBUFFERED": "1",  # Ensure unbuffered I/O
                },
            )
            # tool_filter=['list_tables'] # Optional: ensure only specific tools are loaded
        )
    ],
)
