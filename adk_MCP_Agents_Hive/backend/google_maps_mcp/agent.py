"""
Create a Google Maps MCP Agent for directions, places, and mapping support.
This agent proxies the @modelcontextprotocol/server-google-maps MCP server
and requires a valid GOOGLE_MAPS_API_KEY to function.
"""
import logging
import os

from dotenv import load_dotenv
from google.adk.agents.llm_agent import Agent
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from mcp import StdioServerParameters

load_dotenv()

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logger = logging.getLogger("adk_mcp.google_maps")
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(name)s %(levelname)s %(message)s")
    )
    logger.addHandler(handler)
logger.setLevel(getattr(logging, LOG_LEVEL, logging.INFO))
logger.propagate = False

TARGET_FOLDER_PATH = os.path.abspath(os.path.dirname(__file__))

google_maps_api_key = os.environ.get("GOOGLE_MAPS_API_KEY")

if not google_maps_api_key:
    raise ValueError("GOOGLE_MAPS_API_KEY is not set")

def create_google_maps_mcp_agent() -> Agent:
    logger.info("Initializing Google Maps MCP agent.")
    agent = Agent(
        model='gemini-2.5-flash',
        name='maps_assistant_agent',
        instruction='Help the user with mapping, directions, and finding places using Google Maps tools.',
        tools=[
            MCPToolset(
                connection_params=StdioConnectionParams(
                    server_params=StdioServerParameters(
                        command='npx',
                        args=[
                            "-y",
                            "@modelcontextprotocol/server-google-maps",
                        ],
                        env={
                            "GOOGLE_MAPS_API_KEY": google_maps_api_key
                        }
                    ),
                ),
            )
        ],
    )
    logger.info("Google Maps MCP agent initialized successfully.")
    return agent


root_agent = create_google_maps_mcp_agent()
