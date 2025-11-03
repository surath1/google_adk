# ./adk_agent_samples/mcp_client_agent/agent.py
import asyncio
import os
import sys
from pathlib import Path
from google.adk.agents.llm_agent import Agent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters
from dotenv import load_dotenv

# Fix for Windows: Set event loop policy before any async operations
# This is crucial for stdio-based MCP connections on Windows
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

load_dotenv()

# IMPORTANT: Dynamically compute the absolute path to your web_page_server.py script
PATH_TO_YOUR_MCP_SERVER_SCRIPT = str((Path(__file__).parent / "web_page_server.py").resolve())

root_agent = Agent(
    model='gemini-2.5-flash',
    name='my_mcp_server_agent',
    instruction="Use the MCP server to fetch content from a URL provided by the user.",
    tools=[
        MCPToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command=sys.executable,  # Use the same Python interpreter
                    args=["-u", PATH_TO_YOUR_MCP_SERVER_SCRIPT],  # -u for unbuffered output
                    env={
                        "PYTHONIOENCODING": "utf-8",
                        "PYTHONUNBUFFERED": "1",  # Ensure unbuffered I/O
                    },
                ),
            )
            # tool_filter=['load_web_page'] # Optional: ensure only specific tools are loaded
        )
    ],
)