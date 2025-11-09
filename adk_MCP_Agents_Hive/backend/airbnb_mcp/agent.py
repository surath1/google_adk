"""
Create an Airbnb MCP Agent for interacting with Airbnb data and listings.
This agent uses the @openbnb/mcp-server-airbnb MCP server to provide accurate Airbnb information to users.
Always provide helpful and detailed information about listings and properties.
"""
import asyncio
import logging
import os
import sys

from dotenv import load_dotenv
from google.adk.agents.llm_agent import Agent
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from mcp import StdioServerParameters

load_dotenv()

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logger = logging.getLogger("adk_mcp.airbnb")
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
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# Define the Airbnb MCP Agent
def create_airbnb_mcp_agent():
    """Creates the Airbnb MCP Agent for interacting with Airbnb data and listings."""
    logger.info("Initializing Airbnb MCP agent.")
    tools = [
        MCPToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command='npx',
                    args=[
                        "-y",
                        "@openbnb/mcp-server-airbnb",
                        "--ignore-robots-txt"
                    ],
                ),
            ),
        )
    ]
    
    airbnb_agent = Agent(
        model='gemini-2.5-flash',
        name='airbnb_mcp_agent',
        instruction='''You are an Airbnb MCP Agent that helps users interact with Airbnb listings and data.

Your capabilities include:
- Searching for Airbnb listings
- Fetching listing details
- Getting pricing information
- Retrieving property information
- Finding accommodations based on criteria
- Accessing Airbnb data through the MCP server

Use the @openbnb/mcp-server-airbnb MCP server to provide accurate Airbnb information to users.
Always provide helpful and detailed information about listings and properties.''',
        tools=tools,
    )
    logger.info("Airbnb MCP agent initialized successfully.")
    return airbnb_agent

# Expose the Airbnb MCP Agent for ADK
root_agent = create_airbnb_mcp_agent()
