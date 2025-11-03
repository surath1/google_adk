import asyncio
import json
import logging
import os
import sys
from dotenv import load_dotenv

# Fix for Windows: Set event loop policy before any async operations
# This is crucial for stdio-based MCP connections on Windows
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# Setup logging to file instead of stdout (avoid breaking MCP protocol)
LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), "web_page_server.log")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE_PATH, mode="w"),
    ],
)

# MCP Server Imports
from mcp import types as mcp_types  # Use alias to avoid conflict
from mcp.server.lowlevel import Server, NotificationOptions
from mcp.server.models import InitializationOptions
import mcp.server.stdio  # For running as a stdio server

# ADK Tool Imports
from google.adk.tools.function_tool import FunctionTool
from google.adk.tools.load_web_page import load_web_page  # Example ADK tool
# ADK <-> MCP Conversion Utility
from google.adk.tools.mcp_tool.conversion_utils import adk_to_mcp_tool_type

load_dotenv()

# Initialize ADK tool
adk_tool_to_expose = FunctionTool(load_web_page)

# --- MCP Server Setup ---
# Create a named MCP Server instance using the mcp.server library
app = Server("web-page-server")

# Implement the MCP server's handler to list available tools
@app.list_tools()
async def list_mcp_tools() -> list[mcp_types.Tool]:
    """MCP handler to list tools this server exposes."""
    # Convert the ADK tool's definition to the MCP Tool schema format
    mcp_tool_schema = adk_to_mcp_tool_type(adk_tool_to_expose)
    return [mcp_tool_schema]


# Implement the MCP server's handler to execute a tool call
@app.call_tool()
async def call_mcp_tool(
    name: str, arguments: dict
) -> list[mcp_types.Content]:  # MCP uses mcp_types.Content
    """MCP handler to execute a tool call requested by an MCP client."""

    # Check if the requested tool name matches our wrapped ADK tool
    if name == adk_tool_to_expose.name:
        try:
            adk_tool_response = await adk_tool_to_expose.run_async(
                args=arguments,
                tool_context=None,
            )
            response_text = json.dumps(adk_tool_response, indent=2)
            return [mcp_types.TextContent(type="text", text=response_text)]

        except Exception as e:
            error_text = json.dumps({"error": f"Failed to execute tool '{name}': {str(e)}"})
            return [mcp_types.TextContent(type="text", text=error_text)]
    else:
        # Handle calls to unknown tools
        error_text = json.dumps({"error": f"Tool '{name}' not implemented by this server."})
        return [mcp_types.TextContent(type="text", text=error_text)]


# --- MCP Server Runner ---
async def run_mcp_stdio_server():
    """Runs the MCP server, listening for connections over standard input/output."""
    try:
        logging.info("MCP Stdio Server: Initializing stdio streams...")
        async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
            logging.info("MCP Stdio Server: Starting handshake with client...")
            await app.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name=app.name,
                    server_version="0.1.0",
                    capabilities=app.get_capabilities(
                        notification_options=NotificationOptions(),
                        experimental_capabilities={},
                    ),
                ),
            )
            logging.info("MCP Stdio Server: Run loop finished or client disconnected.")
    except asyncio.CancelledError:
        logging.info("MCP Stdio Server: Cancelled.")
        raise
    except Exception as e:
        logging.error(f"MCP Stdio Server: Error in run loop: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    logging.info("Launching Web Page MCP Server via stdio...")
    try:
        asyncio.run(run_mcp_stdio_server())
    except KeyboardInterrupt:
        logging.info("MCP Server shutdown requested by user")
        pass  # Graceful shutdown
    except Exception as e:
        logging.critical(f"MCP Server encountered an unhandled error: {e}", exc_info=True)
        sys.exit(1)

