"""
Windows-specific startup script for the SQLight MCP Agent.
This script sets the correct event loop policy BEFORE starting the ADK web server.
"""
import asyncio
import sys

# CRITICAL: Set Windows event loop policy BEFORE any other imports or async operations
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    print("✓ Windows SelectorEventLoop policy set")

# Now import and run the ADK CLI
from google.adk.cli import adk_cli

if __name__ == "__main__":
    # Pass all command line arguments to the ADK CLI
    sys.argv = ["adk", "web", "serve", "sqlight_local_mcp.agent:root_agent"]
    adk_cli.main()

